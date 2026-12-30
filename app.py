import os
import json
from flask import Flask, request, jsonify, render_template_string
from google import genai
from google.genai import types

app = Flask(__name__)

# Load Gemini API key safely
api_key = os.environ.get("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=api_key) if api_key else None

SYSTEM_PROMPT = """
Tum user ke personal AI assistant J.A.R.V.I.S. ho.
Tumhara kaam user ke commands ko samajhna aur JSON format mein action aur reply dena hai.
Hamesha sirf valid JSON return karo, koi extra markdown ya text nahi.

Format:
{
  "action": "open_app" | "search_web" | "system_control" | "chat",
  "target": "app ka naam ya search query ya command (agar action chat hai toh empty rakho)",
  "reply": "Jarvis ke style mein chota aur natural Hinglish jawaab"
}

Examples:
User: "Chrome kholo"
Output: {"action": "open_app", "target": "chrome", "reply": "Ji sir, Chrome open kar raha hoon."}

User: "YouTube par Arijit Singh ke gaane chalao"
Output: {"action": "search_web", "target": "https://www.youtube.com/results?search_query=Arijit+Singh+songs", "reply": "YouTube par Arijit Singh ke gaane laga raha hoon sir."}

User: "Mausam kaisa hai aaj?"
Output: {"action": "chat", "target": "", "reply": "Aaj mausam saaf hai sir, aap apna kaam aaram se kar sakte hain."}
"""

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>J.A.R.V.I.S. AI</title>
    <style>
        body {
            background-color: #050a14;
            color: #00f0ff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100vh;
            margin: 0;
            text-align: center;
        }
        .arc-reactor {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            border: 4px solid #00f0ff;
            box-shadow: 0 0 30px #00f0ff, inset 0 0 20px #00f0ff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-bottom: 20px;
        }
        .arc-reactor.listening {
            animation: pulse 1.2s infinite;
            border-color: #ff3b3b;
            box-shadow: 0 0 40px #ff3b3b, inset 0 0 25px #ff3b3b;
            color: #ff3b3b;
        }
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.08); }
            100% { transform: scale(1); }
        }
        #status { font-size: 1.1rem; margin-bottom: 10px; }
        #transcript { color: #a0d8ef; font-style: italic; margin-bottom: 15px; min-height: 24px; }
        #reply { color: #ffffff; font-size: 1.2rem; max-width: 80%; min-height: 30px; }
        button {
            background: transparent;
            border: 1px solid #00f0ff;
            color: #00f0ff;
            padding: 10px 20px;
            border-radius: 20px;
            cursor: pointer;
            margin-top: 20px;
            font-size: 1rem;
        }
        button:hover { background: #00f0ff; color: #050a14; }
    </style>
</head>
<body>
    <div class="arc-reactor" id="reactor" onclick="startListening()">JARVIS</div>
    <div id="status">Tap circle or click Enable Always-Listen</div>
    <div id="transcript"></div>
    <div id="reply"></div>
    <button onclick="toggleAlwaysListen()" id="toggleBtn">Enable Always-Listen Mode</button>

    <script>
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.lang = 'en-IN';
        recognition.interimResults = false;
        recognition.continuous = false;

        let alwaysListen = false;
        const reactor = document.getElementById('reactor');
        const statusEl = document.getElementById('status');
        const transcriptEl = document.getElementById('transcript');
        const replyEl = document.getElementById('reply');

        function speak(text) {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = 'hi-IN';
            utterance.rate = 1.05;
            utterance.onend = () => {
                if (alwaysListen) startListening();
            };
            window.speechSynthesis.speak(utterance);
        }

        function startListening() {
            try {
                recognition.start();
                reactor.classList.add('listening');
                statusEl.innerText = "Listening...";
            } catch (e) {}
        }

        function toggleAlwaysListen() {
            alwaysListen = !alwaysListen;
            document.getElementById('toggleBtn').innerText = alwaysListen ? "Disable Always-Listen" : "Enable Always-Listen Mode";
            if (alwaysListen) startListening();
            else recognition.stop();
        }

        recognition.onresult = async (event) => {
            const text = event.results[0][0].transcript;
            transcriptEl.innerText = "You: " + text;
            reactor.classList.remove('listening');
            statusEl.innerText = "Processing...";

            // Wake word check if in alwaysListen mode
            const lowerText = text.toLowerCase();
            if (alwaysListen && !lowerText.includes("jarvis") && !lowerText.includes("service") && !lowerText.includes("जार्विस")) {
                statusEl.innerText = "Waiting for 'Jarvis'...";
                startListening();
                return;
            }

            const cleanCommand = text.replace(/jarvis|service|जार्विस/gi, "").trim() || "Hello";

            try {
                const res = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ command: cleanCommand })
                });
                const data = await res.json();
                replyEl.innerText = "JARVIS: " + data.reply;
                statusEl.innerText = "Ready";
                speak(data.reply);

                if (data.action === "search_web" && data.target) {
                    window.open(data.target, "_blank");
                }
            } catch (err) {
                replyEl.innerText = "JARVIS: Connection error sir.";
                statusEl.innerText = "Error";
            }
        };

        recognition.onerror = (event) => {
            reactor.classList.remove('listening');
            statusEl.innerText = "Mic ready (" + event.error + ")";
            if (alwaysListen && event.error !== 'not-allowed') {
                setTimeout(startListening, 1000);
            }
        };

        recognition.onend = () => {
            reactor.classList.remove('listening');
            if (alwaysListen && statusEl.innerText === "Listening...") {
                startListening();
            }
        };
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_PAGE)

@app.route("/ask", methods=["POST"])
def ask_jarvis():
    if not client:
        return jsonify({
            "action": "chat",
            "target": "",
            "reply": "Sir, Render par GEMINI_API_KEY missing hai."
        }), 500

    data = request.json or {}
    user_command = data.get("command", "")
    
    if not user_command:
        return jsonify({"error": "No command provided"}), 400

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_command,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json"
            )
        )
        
        raw_text = response.text.strip()
        if raw_text.startswith("```"):
            raw_text = raw_text.replace("```json", "").replace("```", "").strip()
            
        result = json.loads(raw_text)
        return jsonify(result)
        
    except Exception as e:
        error_msg = str(e)
        print("GEMINI ERROR:", error_msg, flush=True)
        return jsonify({
            "action": "chat",
            "target": "",
            "reply": f"Server error sir: {error_msg[:120]}"
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
