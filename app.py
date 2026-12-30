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

        /* Background Grid & HUD Telemetry */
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

        .telemetry-left {
            position: absolute;
            left: 15px;
            top: 25%;
            font-family: monospace;
            font-size: 0.75rem;
            color: rgba(0, 240, 255, 0.5);
            line-height: 2;
            pointer-events: none;
            z-index: 1;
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

        .controls-group {
            display: flex;
            gap: 10px;
            align-items: center;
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

        /* 3D Holographic AI Core */
        .core-stage {
            position: relative;
            width: 300px;
            height: 300px;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 2;
            cursor: pointer;
            margin-top: 10px;
        }

        .ring {
            position: absolute;
            border-radius: 50%;
            pointer-events: none;
        }

        .ring-1 {
            width: 280px;
            height: 280px;
            border: 2px dashed rgba(0, 240, 255, 0.4);
            animation: spinRight 18s linear infinite;
        }

        .ring-gold {
            width: 260px;
            height: 110px;
            border: 2px solid rgba(255, 180, 0, 0.85);
            box-shadow: 0 0 20px rgba(255, 180, 0, 0.6), inset 0 0 15px rgba(255, 180, 0, 0.4);
            transform: rotate(-25deg);
            animation: pulseGold 3s ease-in-out infinite;
        }

        .ring-cyan-orbit {
            width: 270px;
            height: 95px;
            border: 2px solid rgba(0, 240, 255, 0.8);
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.6);
            transform: rotate(22deg);
            animation: pulseCyan 2.5s ease-in-out infinite;
        }

        .core-globe {
            width: 175px;
            height: 175px;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 35%, #1e90ff, #0055ff 60%, #001f4d 100%);
            border: 2px solid #00f0ff;
            box-shadow: 0 0 45px rgba(0, 170, 255, 0.8), inset 0 0 30px rgba(0, 240, 255, 0.9);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            z-index: 3;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .core-stage:hover .core-globe {
            transform: scale(1.04);
        }

        .core-title {
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: 3px;
            color: #ffffff;
            text-shadow: 0 0 12px #00f0ff;
        }

        .core-sub {
            font-size: 0.7rem;
            letter-spacing: 2px;
            color: #a8f5ff;
            margin-top: 3px;
        }

        .core-ver {
            font-size: 0.6rem;
            color: rgba(255, 255, 255, 0.7);
            margin-top: 2px;
        }

        .holo-base {
            position: absolute;
            bottom: -25px;
            width: 240px;
            height: 45px;
            border-radius: 50%;
            border: 2px solid rgba(0, 240, 255, 0.5);
            box-shadow: 0 0 30px rgba(0, 240, 255, 0.5), inset 0 0 20px rgba(0, 240, 255, 0.4);
            background: radial-gradient(ellipse at center, rgba(0, 240, 255, 0.25) 0%, transparent 70%);
            pointer-events: none;
        }

        /* Siri-Style Bottom Popup Overlay */
        .siri-dock {
            width: 92%;
            max-width: 520px;
            margin-bottom: 22px;
            padding: 16px 22px;
            border-radius: 28px;
            background: rgba(8, 20, 38, 0.78);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(0, 240, 255, 0.35);
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.7), 0 0 25px rgba(0, 240, 255, 0.15);
            z-index: 5;
            transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
            transform: translateY(0);
        }

        .siri-dock.active-pop {
            border-color: #00f0ff;
            box-shadow: 0 10px 45px rgba(0, 240, 255, 0.35), inset 0 0 15px rgba(0, 240, 255, 0.15);
            transform: translateY(-6px) scale(1.01);
        }

        .siri-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
        }

        .siri-label {
            font-size: 0.75rem;
            letter-spacing: 1.5px;
            font-weight: 700;
            color: #00f0ff;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .siri-orb {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: conic-gradient(from 0deg, #00f0ff, #ff007f, #ffae00, #00f0ff);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 0 15px rgba(0, 240, 255, 0.7);
            animation: spinRight 4s linear infinite;
        }

        .siri-orb-inner {
            width: 26px;
            height: 26px;
            border-radius: 50%;
            background: #050d1a;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #00f0ff;
            font-size: 0.85rem;
            animation: spinLeft 4s linear infinite;
        }

        .wave-bars {
            display: flex;
            align-items: center;
            gap: 3px;
            height: 18px;
            opacity: 0.3;
            transition: opacity 0.3s;
        }
        .wave-bars.listening { opacity: 1; }
        .bar {
            width: 3px;
            height: 6px;
            background: linear-gradient(to top, #00f0ff, #ffae00);
            border-radius: 3px;
        }
        .wave-bars.listening .bar:nth-child(1) { animation: wave 0.6s infinite ease-in-out 0.1s; }
        .wave-bars.listening .bar:nth-child(2) { animation: wave 0.6s infinite ease-in-out 0.3s; }
        .wave-bars.listening .bar:nth-child(3) { animation: wave 0.6s infinite ease-in-out 0.2s; }
        .wave-bars.listening .bar:nth-child(4) { animation: wave 0.6s infinite ease-in-out 0.4s; }
        .wave-bars.listening .bar:nth-child(5) { animation: wave 0.6s infinite ease-in-out 0.15s; }

        #transcript {
            font-size: 0.9rem;
            color: #8ce8ff;
            min-height: 20px;
            margin-bottom: 4px;
        }

        #reply {
            font-size: 1.05rem;
            color: #ffffff;
            font-weight: 500;
            line-height: 1.4;
            min-height: 24px;
        }

        /* Start Overlay for Browser Auto-Mic Permission */
        .start-overlay {
            position: fixed;
            inset: 0;
            background: rgba(2, 6, 13, 0.88);
            backdrop-filter: blur(10px);
            z-index: 20;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 20px;
        }

        .init-btn {
            background: linear-gradient(135deg, #00f0ff, #0077ff);
            color: #02060d;
            border: none;
            padding: 15px 34px;
            border-radius: 30px;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 2px;
            cursor: pointer;
            box-shadow: 0 0 30px rgba(0, 240, 255, 0.7);
            transition: transform 0.2s;
            margin-top: 20px;
        }
        .init-btn:hover { transform: scale(1.05); }

        @keyframes spinRight { 100% { transform: rotate(360deg); } }
        @keyframes spinLeft { 100% { transform: rotate(-360deg); } }
        @keyframes pulseGold {
            0%, 100% { transform: rotate(-25deg) scale(1); opacity: 0.85; }
            50% { transform: rotate(-25deg) scale(1.04); opacity: 1; }
        }
        @keyframes pulseCyan {
            0%, 100% { transform: rotate(22deg) scale(1); opacity: 0.8; }
            50% { transform: rotate(22deg) scale(1.03); opacity: 1; }
        }
        @keyframes wave {
            0%, 100% { height: 5px; }
            50% { height: 18px; }
        }
    </style>
</head>
<body>
    <!-- One-time activation screen so browser allows permanent hands-free mic -->
    <div class="start-overlay" id="startOverlay">
        <div class="core-title" style="font-size: 2rem;">J.A.R.V.I.S.</div>
        <p style="color: #8ce8ff; margin-top: 10px; max-width: 380px;">
            Hands-Free Voice Mode shuru karne ke liye ek baar niche click karein. Iske baad sirf <b>"Jarvis"</b> bolkar baat karein.
        </p>
        <button class="init-btn" onclick="initializeJarvis()">ACTIVATE HANDS-FREE</button>
    </div>

    <div class="hud-grid"></div>
    <div class="telemetry-left">
        SYS: ONLINE<br>
        CORE: 98.4%<br>
        NET: SYNCED<br>
        VOICE: BOSS-ONLY<br>
        AI: GEMINI-3.8
    </div>

    <div class="top-bar">
        <div class="top-title">J.A.R.V.I.S. AI CORE</div>
        <div class="controls-group">
            <button class="always-btn active" id="toggleBtn" onclick="toggleAlwaysListen()">HANDS-FREE: ON</button>
        </div>
    </div>

    <div class="core-stage" onclick="forceListenNow()">
        <div class="ring ring-1"></div>
        <div class="ring ring-gold"></div>
        <div class="ring ring-cyan-orbit"></div>
        <div class="core-globe">
            <div class="core-title">JARVIS</div>
            <div class="core-sub">AI CORE</div>
            <div class="core-ver">v2.2 HANDS-FREE</div>
        </div>
        <div class="holo-base"></div>
    </div>

    <!-- Siri-Style Bottom Popup Bar -->
    <div class="siri-dock" id="siriDock">
        <div class="siri-header">
            <div class="siri-label">
                <span id="statusText">SAY "JARVIS" TO COMMAND...</span>
                <div class="wave-bars" id="waveBars">
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                </div>
            </div>
            <div class="siri-orb" onclick="forceListenNow()" title="Manual Trigger">
                <div class="siri-orb-inner">🎙️</div>
            </div>
        </div>
        <div id="transcript"></div>
        <div id="reply">At your service, sir.</div>
    </div>

    <script>
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.lang = 'en-IN';
        recognition.interimResults = true;
        recognition.continuous = true; // Keep listening continuously

        let alwaysListen = true;
        let isSpeaking = false;
        let isProcessing = false;
        let awaitingCommand = false;
        let commandTimeout = null;

        const siriDock = document.getElementById('siriDock');
        const waveBars = document.getElementById('waveBars');
        const statusText = document.getElementById('statusText');
        const transcriptEl = document.getElementById('transcript');
        const replyEl = document.getElementById('reply');
        const toggleBtn = document.getElementById('toggleBtn');

        function initializeJarvis() {
            document.getElementById('startOverlay').style.display = 'none';
            speak("Hands-free mode activated, sir. Just say Jarvis whenever you need me.");
        }

        function setListeningUI(active, label) {
            if (active) {
                siriDock.classList.add('active-pop');
                waveBars.classList.add('listening');
            } else {
                siriDock.classList.remove('active-pop');
                waveBars.classList.remove('listening');
            }
            if (label) statusText.innerText = label;
        }

        function speak(text) {
            isSpeaking = true;
            try { recognition.stop(); } catch (e) {}
            window.speechSynthesis.cancel();

            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = 'hi-IN';
            utterance.rate = 1.05;

            utterance.onstart = () => {
                setListeningUI(true, "SPEAKING...");
            };

            utterance.onend = () => {
                isSpeaking = false;
                awaitingCommand = false;
                setListeningUI(false, alwaysListen ? "STANDBY — SAY 'JARVIS'..." : "MIC PAUSED");
                if (alwaysListen) startRecognitionSafe();
            };

            utterance.onerror = () => {
                isSpeaking = false;
                if (alwaysListen) startRecognitionSafe();
            };

            window.speechSynthesis.speak(utterance);
        }

        function startRecognitionSafe() {
            if (isSpeaking || isProcessing || !alwaysListen) return;
            try {
                recognition.start();
            } catch (e) {}
        }

        function forceListenNow() {
            awaitingCommand = true;
            setListeningUI(true, "LISTENING FOR COMMAND...");
            startRecognitionSafe();
        }

        function toggleAlwaysListen() {
            alwaysListen = !alwaysListen;
            toggleBtn.innerText = alwaysListen ? "HANDS-FREE: ON" : "HANDS-FREE: OFF";
            toggleBtn.classList.toggle('active', alwaysListen);
            if (alwaysListen) {
                setListeningUI(false, "STANDBY — SAY 'JARVIS'...");
                startRecognitionSafe();
            } else {
                try { recognition.stop(); } catch (e) {}
                setListeningUI(false, "HANDS-FREE PAUSED");
            }
        }

        async function sendCommandToBrain(commandText) {
            isProcessing = true;
            awaitingCommand = false;
            clearTimeout(commandTimeout);
            setListeningUI(true, "PROCESSING...");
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
                speak(data.reply);

                if (data.action === "search_web" && data.target) {
                    window.open(data.target, "_blank");
                }
            } catch (err) {
                isProcessing = false;
                replyEl.innerText = "Connection error sir.";
                setListeningUI(false, "STANDBY — SAY 'JARVIS'...");
                if (alwaysListen) startRecognitionSafe();
            }
        }

        recognition.onresult = (event) => {
            if (isSpeaking || isProcessing) return;

            let interim = "";
            let final = "";
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) final += event.results[i][0].transcript;
                else interim += event.results[i][0].transcript;
            }

            const currentText = (final || interim).trim();
            if (!currentText) return;

            const lower = currentText.toLowerCase();
            // Common speech-to-text variations for "Jarvis"
            const wakeRegex = /\b(jarvis|jarves|service|जार्विस|जार्विस|जावेद)\b/i;
            const hasWakeWord = wakeRegex.test(lower);

            if (hasWakeWord) {
                setListeningUI(true, "YES SIR, LISTENING...");
                const afterWake = currentText.replace(wakeRegex, "").trim();

                if (final) {
                    if (afterWake.length > 1) {
                        // User said "Jarvis open YouTube" in one breath
                        sendCommandToBrain(afterWake);
                    } else {
                        // User only said "Jarvis", now wait for next sentence
                        awaitingCommand = true;
                        transcriptEl.innerText = "Jarvis activated — boliyé sir...";
                        clearTimeout(commandTimeout);
                        commandTimeout = setTimeout(() => {
                            awaitingCommand = false;
                            setListeningUI(false, "STANDBY — SAY 'JARVIS'...");
                        }, 8000);
                    }
                } else {
                    transcriptEl.innerText = currentText + "...";
                }
            } else if (awaitingCommand) {
                if (final) {
                    sendCommandToBrain(final);
                } else {
                    transcriptEl.innerText = currentText + "...";
                }
            }
        };

        recognition.onerror = (event) => {
            if (event.error === 'not-allowed') {
                setListeningUI(false, "MIC PERMISSION BLOCKED");
                return;
            }
            if (alwaysListen && !isSpeaking && !isProcessing) {
                setTimeout(startRecognitionSafe, 500);
            }
        };

        recognition.onend = () => {
            // Automatically restart mic so user never has to click again
            if (alwaysListen && !isSpeaking && !isProcessing) {
                setTimeout(startRecognitionSafe, 300);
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

    models_to_try = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.6-flash"]
    last_error = ""

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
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
            last_error = str(e)
            print(f"MODEL {model_name} ERROR:", last_error, flush=True)
            continue

    return jsonify({
        "action": "chat",
        "target": "",
        "reply": f"Server error sir: {last_error[:120]}"
    }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
