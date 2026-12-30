import os
import time
import json
import webbrowser
import subprocess
import ctypes
import requests
import speech_recognition as sr
import pyttsx3
import pyautogui

# ==========================================
# CONFIGURATION (Aapka Live Render Server)
# ==========================================
SERVER_URL = "https://jarvis-ai-assistant-mdcf.onrender.com/ask"
WAKE_WORDS = ["jarvis", "jarves", "service", "जार्विस"]

# Initialize Text-to-Speech (Jarvis Voice)
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for v in voices:
    if "india" in v.name.lower() or "hindi" in v.name.lower() or "ravi" in v.name.lower() or "david" in v.name.lower():
        engine.setProperty('voice', v.id)
        break
engine.setProperty('rate', 175)

def speak(text):
    print(f"JARVIS: {text}")
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("Voice output error:", e)

def wake_and_unlock_screen():
    """Screen off/sleep ho toh wake karta hai (Windows Hello Face Unlock automatic trigger hoga)"""
    try:
        # Simulate harmless Shift key press to wake display
        ctypes.windll.user32.keybd_event(0x10, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0x10, 0, 2, 0)
        pyautogui.moveRel(1, 0)
        pyautogui.moveRel(-1, 0)
    except Exception as e:
        print("Wake error:", e)

def execute_laptop_task(command_text):
    cmd = command_text.lower()
    print(f"Executing: {cmd}")

    # 1. System Controls (Direct Laptop Hardware)
    if "lock" in cmd and ("laptop" in cmd or "screen" in cmd or "pc" in cmd or "system" in cmd):
        speak("Ji sir, laptop lock kar raha hoon.")
        ctypes.windll.user32.LockWorkStation()
        return True

    if "shutdown" in cmd or "band kar do" in cmd:
        speak("Sir, 5 second mein system shutdown ho jayega.")
        os.system("shutdown /s /t 5")
        return True

    if "restart" in cmd:
        speak("System restart kar raha hoon sir.")
        os.system("shutdown /r /t 5")
        return True

    if "volume up" in cmd or "awaaz badhao" in cmd or "volume badhao" in cmd:
        for _ in range(5):
            pyautogui.press("volumeup")
        speak("Volume badha diya hai sir.")
        return True

    if "volume down" in cmd or "awaaz kam" in cmd or "volume kam" in cmd:
        for _ in range(5):
            pyautogui.press("volumedown")
        speak("Volume kam kar diya hai sir.")
        return True

    if "mute" in cmd:
        pyautogui.press("volumemute")
        speak("Audio mute kar diya hai sir.")
        return True

    if "screenshot" in cmd:
        filename = f"screenshot_{int(time.time())}.png"
        pyautogui.screenshot(filename)
        speak("Screenshot save kar liya hai sir.")
        return True

    # 2. Windows Desktop Apps Open Karna
    apps = {
        "notepad": ("notepad.exe", "Notepad open kar raha hoon sir."),
        "calculator": ("calc.exe", "Calculator open kar raha hoon sir."),
        "paint": ("mspaint.exe", "Paint open kar raha hoon sir."),
        "cmd": ("start cmd", "Command Prompt khol raha hoon sir."),
        "command prompt": ("start cmd", "Command Prompt khol raha hoon sir."),
        "file explorer": ("explorer.exe", "File Explorer khol raha hoon sir."),
        "my computer": ("explorer.exe", "File Explorer khol raha hoon sir."),
        "settings": ("start ms-settings:", "Windows Settings open kar raha hoon sir."),
        "chrome": ("start chrome", "Google Chrome open kar raha hoon sir."),
        "vs code": ("code", "VS Code open kar raha hoon sir."),
        "word": ("start winword", "Microsoft Word khol raha hoon sir."),
        "excel": ("start excel", "Microsoft Excel khol raha hoon sir."),
    }

    for app_key, (app_cmd, reply_msg) in apps.items():
        if app_key in cmd and ("open" in cmd or "kholo" in cmd or "chalao" in cmd or "start" in cmd or len(cmd.split()) <= 3):
            speak(reply_msg)
            os.system(app_cmd)
            return True

    # 3. Websites & Search
    if "youtube" in cmd:
        query = cmd.replace("youtube", "").replace("open", "").replace("kholo", "").replace("chalao", "").replace("par", "").replace("play", "").strip()
        if query:
            speak(f"YouTube par {query} chala raha hoon sir.")
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        else:
            speak("YouTube open kar raha hoon sir.")
            webbrowser.open("https://www.youtube.com")
        return True

    if "whatsapp" in cmd:
        speak("WhatsApp open kar raha hoon sir.")
        webbrowser.open("https://web.whatsapp.com")
        return True

    if "google" in cmd and ("search" in cmd or "kholo" in cmd or "open" in cmd):
        query = cmd.replace("google", "").replace("search", "").replace("kholo", "").replace("open", "").replace("par", "").strip()
        if query:
            speak(f"Google par {query} search kar raha hoon sir.")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("Google open kar raha hoon sir.")
            webbrowser.open("https://www.google.com")
        return True

    # 4. Baaki sabhi sawalon ke liye Cloud Gemini Brain se poochein
    try:
        res = requests.post(SERVER_URL, json={"command": command_text}, timeout=15)
        data = res.json()
        reply = data.get("reply", "Ji sir.")
        action = data.get("action", "chat")
        target = data.get("target", "")

        speak(reply)
        if action in ["open_url", "search_web"] and target:
            webbrowser.open(target)
    except Exception as e:
        speak("Sir, cloud server se connect nahi ho pa raha hoon, internet check karein.")

    return True

def listen_loop():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    mic = sr.Microphone()
    with mic as source:
        print("Mic calibrate ho raha hai, 1 second shant rahein...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

    speak("Laptop system online sir. Main background mein sun raha hoon.")

    while True:
        try:
            with mic as source:
                print("\n[Listening in background... Say 'Jarvis']")
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=7)

            text = recognizer.recognize_google(audio, language="en-IN").lower()
            print(f"Heard: {text}")

            # Check if user said "Jarvis"
            matched_wake = next((w for w in WAKE_WORDS if w in text), None)
            if matched_wake:
                wake_and_unlock_screen()
                clean_cmd = text.replace(matched_wake, "").strip()

                if len(clean_cmd) > 1:
                    # User ne ek hi saans mein bola: "Jarvis notepad kholo"
                    execute_laptop_task(clean_cmd)
                else:
                    # User ne sirf "Jarvis" bola
                    speak("Ji sir, boliye?")
                    with mic as source:
                        audio_cmd = recognizer.listen(source, timeout=5, phrase_time_limit=8)
                    cmd_text = recognizer.recognize_google(audio_cmd, language="en-IN")
                    print(f"Command: {cmd_text}")
                    execute_laptop_task(cmd_text)

        except sr.UnknownValueError:
            # Koi awaaz samajh nahi aayi toh chupchap wapas sunein
            continue
        except sr.RequestError:
            print("Internet connection error for speech recognition.")
            time.sleep(2)
        except Exception as e:
            print("Loop info:", e)
            time.sleep(0.5)

if __name__ == "__main__":
    listen_loop()
