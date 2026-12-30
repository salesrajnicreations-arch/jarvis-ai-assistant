import os
import json
import urllib.parse
from flask import Flask, request, jsonify, render_template_string
from google import genai
from google.genai import types

app = Flask(__name__)

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=api_key) if api_key else None

SYSTEM_PROMPT = """
Tum user ke personal AI assistant J.A.R.V.I.S. ho.
Tumhara kaam user ke commands ko samajhna aur JSON format mein action aur reply dena hai.
Hamesha sirf valid JSON return karo, koi extra markdown ya text nahi.

Format:
{
  "action": "open_url" | "chat",
  "target": "poora valid https URL agar koi website/search kholni hai, warna empty string",
  "reply": "Jarvis ke style mein chota aur natural Hinglish jawaab"
}
"""

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>J.A.R.V.I.S. AI CORE</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background: radial-gradient(circle at center, #0a192f 0%, #02060d 100%);
            color: #00f0ff;
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            height: 100vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: center;
            position: relative;
        }
        .hud-grid {
            position: absolute;
            inset: 0;
            background-image: 
                linear-gradient(rgba(0, 240, 255, 0.05) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 240, 255, 0.05) 1px, transparent 1px);
            background-size: 40px 40px;
            pointer-events: none;
            z-index: 0;
        }
        .top-bar {
            width: 100%;
            padding: 15px 25px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 2;
            border-bottom: 1px solid rgba(0, 240, 255, 0.15);
            background: rgba(2, 6, 13, 0.6);
            backdrop-filter: blur(8px);
        }
        .top-title {
            font-size: 0.9rem;
            letter-spacing: 3px;
            font-weight: 700;
            text-shadow: 0 0 10px #00f0ff;
        }
        .always-btn {
            background: rgba(0, 240, 255, 0.1);
            border: 1px solid #00f0ff;
            color: #00f0ff;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.75rem;
            cursor: pointer;
            transition: 0.3s;
            letter-spacing: 1px;
        }
        .always-btn.active {
            background: #00f0ff;
            color: #02060d;
            box-shadow: 0 0 15px #00f0ff;
            font-weight: bold;
        }
        .core-stage {
            position: relative;
            width: 260px;
            height: 260px;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 2;
            cursor: pointer;
        }
        .ring { position: absolute; border-radius: 50%; pointer-events: none; }
        .ring-1 {
            width: 240px; height: 240px;
            border: 2px dashed rgba(0, 240, 255, 0.4);
            animation: spinRight 18s linear infinite;
        }
        .ring-gold {
            width: 230px; height: 95px;
            border: 2px solid rgba(255, 180, 0, 0.85);
            box-shadow: 0 0 20px rgba(255, 180, 0, 0.6);
            transform: rotate(-25deg);
        }
        .ring-cyan-orbit {
            width: 235px; height: 85px;
            border: 2px solid rgba(0, 240, 255, 0.8);
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.6);
            transform: rotate(22deg);
        }
        .core-globe {
            width: 155px; height: 155px;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 35%, #1e90ff, #0055ff 60%, #001f4d 100%);
            border: 2px solid #00f0ff;
            box-shadow: 0 0 45px rgba(0, 170, 255, 0.8), inset 0 0 30px rgba(0, 240, 255, 0.9);
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            text-align: center; z-index: 3;
        }
        .core-title { font-size: 1.4rem; font-weight: 800; letter-spacing: 3px; color: #ffffff; text-shadow: 0 0 12px #00f0ff; }
        .core-sub { font-size: 0.65rem; letter-spacing: 2px; color: #a8f5ff; margin-top: 3px; }
        .core-ver { font-size: 0.55rem; color: rgba(255, 255, 255, 0.8); margin-top: 2px; }

        .siri-dock {
            width: 94%; max-width: 540px; margin-bottom: 20px; padding: 16px 20px;
            border-radius: 26px; background: rgba(8, 20, 38, 0.85);
            backdrop-filter: blur(18px);
            border: 1px solid rgba(0, 240, 255, 0.4);
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.8), 0 0 25px rgba(0, 240, 255, 0.2);
            z-index: 5;
        }
        .siri-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
        .siri-label { font-size: 0.75rem; letter-spacing: 1.5px; font-weight: 700; color: #00f0ff; display: flex; align-items: center; gap: 8px; }
        .siri-orb {
            width: 36px; height: 36px; border-radius: 50%;
            background: conic-gradient(from 0deg, #00f0ff, #ff007f, #ffae00, #00f0ff);
            display: flex; align-items: center; justify-content: center; cursor: pointer;
            box-shadow: 0 0 15px rgba(0, 240, 255, 0.7); animation: spinRight 4s linear infinite;
        }
        .siri-orb-inner {
            width: 28px; height: 28px; border-radius: 50%; background: #050d1a;
            display: flex; align-items: center; justify-content: center;
            color: #00f0ff; font-size: 0.9rem; animation: spinLeft 4s linear infinite;
        }
        #transcript { font-size: 0.9rem; color: #8ce8ff; min-height: 20px; margin-bottom: 4px; }
        #reply { font-size: 1.05rem; color: #ffffff; font-weight: 500; line-height: 1.4; min-height: 24px; }
        #actionLink { display: none; margin-top: 8px; color: #ffae00; font-size: 0.85rem; text-decoration: underline; font-weight: bold; }

        .text-input-row {
            display: flex;
            gap: 8px;
            margin-top: 12px;
            border-top: 1px solid rgba(0, 240, 255, 0.2);
            padding-top: 10px;
        }
        .text-input-row input {
            flex: 1;
            background: rgba(0, 240, 255, 0.08);
            border: 1px solid rgba(0, 240, 255, 0.35);
            border-radius: 20px;
            padding: 8px 14px;
            color: #ffffff;
            outline: none;
            font-size: 0.9rem;
        }
        .text-input-row button {
            background: #00f0ff;
            color: #02060d;
            border: none;
            border-radius: 20px;
            padding: 8px 16px;
            font-weight: bold;
            cursor: pointer;
        }
        @keyframes spinRight { 100% { transform: rotate(360deg); } }
        @keyframes spinLeft { 100% { transform: rotate(-360deg); } }
    </style>
</head>
<body>
    <div class="hud-grid"></div>
    <div class="top-bar">
        <div class="top-title">J.A.R.V.I.S. AI CORE</div>
        <button class="always-btn active" id="toggleBtn" onclick="toggleAlwaysListen()">HANDS-FREE: ON</button>
    </div>

    <div class="core-stage" onclick="forceListenNow()">
        <div class="ring ring-1"></div>
        <div class="ring ring-gold"></div>
        <div class="ring ring-cyan-orbit"></div>
        <div class="core-globe">
            <div class="core-title">JARVIS</div>
            <div class="core-sub">AI CORE</div>
            <div class="core-ver">v3.0 FIXED</div>
        </div>
    </div>

    <div class="siri-dock">
        <div class="siri-header">
            <div class="siri-label">
                <span id="statusText">LISTENING...</span>
            </div>
            <div class="siri-orb" onclick="forceListenNow()" title="Speak Now">
                <div class="siri-orb-inner">🎙️</div>
            </div>
        </div>
        <div id="transcript"></div>
        <div id="reply">At your service, sir.</div>
        <a id="actionLink" href="#" target="_blank">Open Link ↗</a>

        <form class="text-input-row" onsubmit="handleManualSubmit(event)">
            <input type="text" id="manualInput" placeholder="Yahan likh kar bhi test karein (e.g. YouTube open karo)..." />
            <button type="submit">Send</button>
        </form>
    </div>

    <script>
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        let recognition = null;
        let alwaysListen = true;
        let isSpeaking = false;
        let isProcessing = false;
        let isListening = false;

        const statusText = document.getElementById('statusText');
        const transcriptEl = document.getElementById('transcript');
        const replyEl = document.getElementById('reply');
        const toggleBtn = document.getElementById('toggleBtn');
        const actionLink = document.getElementById('actionLink');

        function handleManualSubmit(e) {
            e.preventDefault();
            const val = document.getElementById('manualInput').value.trim();
            if (!val) return;
            document.getElementById('manualInput').value = "";
            sendCommandToBrain(val);
        }

        function executeAction(data) {
            actionLink.style.display = "none";
            if (data.action === "open_url" && data.target) {
                const win = window.open(data.target, "_blank");
                if (!win || win.closed || typeof win.closed === 'undefined') {
                    actionLink.href = data.target;
                    actionLink.innerText = "Browser ne popup block kiya hai — yahan click karke kholein ↗";
                    actionLink.style.display = "inline-block";
                }
            }
        }

        function createRecognition() {
            if (!SpeechRecognition) {
                statusText.innerText = "VOICE NOT SUPPORTED IN THIS BROWSER";
                return null;
            }
            const rec = new SpeechRecognition();
            rec.lang = 'en-IN';
            rec.interimResults = true;
            rec.continuous = false;

            rec.onstart = () => {
                isListening = true;
                statusText.innerText = "LISTENING (SPEAK NOW)...";
            };

            rec.onresult = (event) => {
                if (isSpeaking || isProcessing) return;
                let interim = "";
                let final = "";
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    if (event.results[i].isFinal) final += event.results[i][0].transcript;
                    else interim += event.results[i][0].transcript;
                }
                if (interim) {
                    transcriptEl.innerText = interim + "...";
                    return;
                }
                if (final && final.trim().length > 0) {
                    sendCommandToBrain(final.trim());
                }
            };

            rec.onerror = (event) => {
                isListening = false;
                if (event.error === 'not-allowed') {
                    statusText.innerText = "MIC BLOCKED — ALLOW MIC PERMISSION";
                    return;
                }
                if (alwaysListen && !isSpeaking && !isProcessing) {
                    setTimeout(startMicLoop, 400);
                }
            };

            rec.onend = () => {
                isListening = false;
                if (alwaysListen && !isSpeaking && !isProcessing) {
                    setTimeout(startMicLoop, 300);
                }
            };
            return rec;
        }

        function startMicLoop() {
            if (!alwaysListen || isSpeaking || isProcessing || isListening) return;
            try {
                recognition = createRecognition();
                if (recognition) recognition.start();
            } catch (e) {
                setTimeout(startMicLoop, 500);
            }
        }

        window.addEventListener('load', () => { startMicLoop(); });
        document.body.addEventListener('click', () => {
            if (alwaysListen && !isListening && !isSpeaking && !isProcessing) startMicLoop();
        }, { once: true });

        function forceListenNow() {
            isSpeaking = false;
            isProcessing = false;
            window.speechSynthesis.cancel();
            if (!isListening) startMicLoop();
        }

        function toggleAlwaysListen() {
            alwaysListen = !alwaysListen;
            toggleBtn.innerText = alwaysListen ? "HANDS-FREE: ON" : "HANDS-FREE: OFF";
            toggleBtn.classList.toggle('active', alwaysListen);
            if (alwaysListen) startMicLoop();
            else {
                if (recognition) try { recognition.stop(); } catch (e) {}
                statusText.innerText = "HANDS-FREE PAUSED";
            }
        }

        function speak(text) {
            isSpeaking = true;
            if (recognition) try { recognition.stop(); } catch (e) {}
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = 'hi-IN';
            utterance.rate = 1.05;
            utterance.onstart = () => { statusText.innerText = "SPEAKING..."; };
            utterance.onend = () => {
                isSpeaking = false;
                statusText.innerText = "READY...";
                if (alwaysListen) setTimeout(startMicLoop, 300);
            };
            utterance.onerror = () => {
                isSpeaking = false;
                if (alwaysListen) setTimeout(startMicLoop, 300);
            };
            window.speechSynthesis.speak(utterance);
        }

        async function sendCommandToBrain(commandText) {
            isProcessing = true;
            statusText.innerText = "PROCESSING...";
            transcriptEl.innerText = "You: " + commandText;

            try {
                const res = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ command: commandText })
                });
                const data = await res.json();
                isProcessing = false;
                replyEl.innerText = data.reply;
                executeAction(data);
                speak(data.reply);
            } catch (err) {
                isProcessing = false;
                replyEl.innerText = "Network error sir, internet check karein.";
                statusText.innerText = "READY...";
                if (alwaysListen) setTimeout(startMicLoop, 500);
            }
        }
    </script>
</body>
</html>
"""

def process_command_locally(cmd):
    lower = cmd.lower()
    if "youtube" in lower:
        query = lower
        for word in ["jarvis", "youtube", "open", "kholo", "chalao", "par", "on", "play", "karo"]:
            query = query.replace(word, "")
        query = query.strip()
        if query:
            return {"action": "open_url", "target": f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}", "reply": f"YouTube par {query} chala raha hoon sir."}
        return {"action": "open_url", "target": "https://www.youtube.com", "reply": "Ji sir, YouTube open kar raha hoon."}

    if "whatsapp" in lower:
        return {"action": "open_url", "target": "https://web.whatsapp.com", "reply": "WhatsApp Web open kar raha hoon sir."}

    if "gmail" in lower or "email" in lower:
        return {"action": "open_url", "target": "https://mail.google.com", "reply": "Aapka Gmail khol raha hoon sir."}

    if "google" in lower and any(w in lower for w in ["open", "kholo", "search"]):
        query = lower
        for word in ["jarvis", "google", "open", "kholo", "search", "karo", "par", "on"]:
            query = query.replace(word, "")
        query = query.strip()
        if query:
            return {"action": "open_url", "target": f"https://www.google.com/search?q={urllib.parse.quote(query)}", "reply": f"Google par {query} search kar raha hoon sir."}
        return {"action": "open_url", "target": "https://www.google.com", "reply": "Google open kar raha hoon sir."}

    return None

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_PAGE)

@app.route("/ask", methods=["POST"])
def ask_jarvis():
    data = request.json or {}
    user_command = data.get("command", "").strip()
    if not user_command:
        return jsonify({"action": "chat", "target": "", "reply": "Koi command nahi mili sir."}), 400

    # 1. Instant Rule-Based Actions (Never fails, 0ms)
    local_res = process_command_locally(user_command)
    if local_res:
        return jsonify(local_res)

    # 2. Gemini AI for General Questions & Complex Commands
    if not client:
        return jsonify({"action": "chat", "target": "", "reply": "Sir, Render par GEMINI_API_KEY missing hai."}), 200

    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]
    last_error = ""

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=user_command,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT
                )
            )
            raw_text = response.text.strip()
            if "```" in raw_text:
                raw_text = raw_text.replace("```json", "").replace("```", "").strip()
            try:
                result = json.loads(raw_text)
                return jsonify(result)
            except Exception:
                # If Gemini returned plain text instead of JSON, still speak it!
                return jsonify({"action": "chat", "target": "", "reply": raw_text})
        except Exception as e:
            last_error = str(e)
            print(f"MODEL {model_name} ERROR:", last_error, flush=True)
            continue

    return jsonify({"action": "chat", "target": "", "reply": f"AI Error: {last_error[:100]}"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
