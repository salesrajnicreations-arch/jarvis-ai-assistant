import os
import json
from flask import Flask, request, jsonify, render_template_string
from google import genai
from google.genai import types

app = Flask(__name__)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

SYSTEM_PROMPT = """
Tum user ke personal AI assistant J.A.R.V.I.S. ho. 
Tumhara kaam user ke commands ko samajhna aur JSON format mein action aur reply dena hai.
Hamesha sirf valid JSON return karo, koi extra markdown ya text nahi.

Format:
{
  "action": "open_app" | "search_web" | "system_control" | "chat",
  "target": "app ka naam ya search query ya URL ya command (agar action chat hai toh empty rakho)",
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

HTML_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>J.A.R.V.I.S. AI Assistant</title>
    <style>
        body { background: #0a0f1c; color: #00f3ff; font-family: 'Segoe UI', sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; margin: 0; text-align: center; }
        .core { width: 150px; height: 150px; border-radius: 50%; border: 4px solid #00f3ff; box-shadow: 0 0 30px #00f3ff, inset 0 0 20px #00f3ff; display: flex; align-items: center; justify-content: center; cursor: pointer; transition: 0.3s; margin-bottom: 30px; }
        .core.listening { border-color: #ff2a5f; box-shadow: 0 0 40px #ff2a5f, inset 0 0 25px #ff2a5f; transform: scale(1.08); }
        #status { font-size: 1.2rem; margin-bottom: 15px; letter-spacing: 1px; }
        #transcript { color: #a0c4ff; max-width: 80%; min-height: 24px; margin-bottom: 10px; }
        #reply { color: #ffffff; max-width: 80%; font-size: 1.1rem; font-weight: 500; }
        button { background: transparent; color: #00f3ff; border: 1px solid #00f3ff; padding: 10px 20px; border-radius: 20px; cursor: pointer; margin-top: 20px; font-size: 1rem; }
        button:hover { background: #00f3ff; color: #0a0f1c; }
    </style>
</head>
<body>
    <div class="core" id="core" onclick="toggleListening()">
        <span>JARVIS</span>
    </div>
    <div id="status">Tap Core or Say "Jarvis"</div>
    <div id="transcript"></div>
    <div id="reply"></div>
    <button onclick="startContinuousMode()">Enable Always-Listen Mode</button>

    <script>
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.lang = 'hi-IN';
        recognition.interimResults = false;
        let continuous = false;

        function speak(text) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = 'hi-IN';
            utterance.rate = 1.05;
            window.speechSynthesis.speak(utterance);
        }

        function toggleListening() {
            document.getElementById('core').classList.add('listening');
            document.getElementById('status').innerText = 'Listening...';
            recognition.start();
        }

        function startContinuousMode() {
            continuous = true;
            toggleListening();
            document.getElementById('status').innerText = 'Always-Listen Active (Say "Jarvis")';
        }

        recognition.onresult = async (event) => {
            const text = event.results[0][0].transcript;
            document.getElementById('transcript').innerText = 'You: ' + text;
            
            if (continuous && !text.toLowerCase().includes('jarvis') && !text.toLowerCase().includes('जार्विस')) {
                return;
            }

            document.getElementById('status').innerText = 'Processing...';
            const res = await fetch('/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ command: text })
            });
            const data = await res.json();
            document.getElementById('reply').innerText = 'JARVIS: ' + data.reply;
            speak(data.reply);

            if (data.action === 'search_web' && data.target.startsWith('http')) {
                window.open(data.target, '_blank');
            }
        };

        recognition.onend = () => {
            document.getElementById('core').classList.remove('listening');
            if (continuous) {
                setTimeout(() => recognition.start(), 500);
            } else {
                document.getElementById('status').innerText = 'Tap Core to Speak';
            }
        };
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_UI)

@app.route("/ask", methods=["POST"])
def ask_jarvis():
    data = request.json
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
        result = json.loads(response.text)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "action": "chat",
            "target": "",
            "reply": "Maaf kijiye sir, server mein kuch technical samasya aa gayi hai."
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
