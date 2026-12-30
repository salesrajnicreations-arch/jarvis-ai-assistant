import os
import time
import webbrowser
import subprocess
import requests
import speech_recognition as sr
import pyttsx3
import pyautogui

# Yahan apna Render server URL daalein (deploy karne ke baad)
SERVER_URL = "http://127.0.0.1:5000/ask" 

engine = pyttsx3.init()
engine.setProperty('rate', 170)

def speak(text):
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

def wake_screen():
    # Screen agar sleep/lock par hai toh mouse hila kar screen on karein
    pyautogui.moveRel(10, 0)
    pyautogui.moveRel(-10, 0)
    pyautogui.press('shift')

def execute_action(action, target):
    if action == "open_app":
        target_lower = target.lower()
        if "chrome" in target_lower:
            os.system("start chrome" if os.name == "nt" else "open -a 'Google Chrome'")
        elif "notepad" in target_lower:
            os.system("start notepad")
        elif "calculator" in target_lower:
            os.system("start calc")
        else:
            os.system(f"start {target_lower}")
    elif action == "search_web":
        if target.startswith("http"):
            webbrowser.open(target)
        else:
            webbrowser.open(f"https://www.google.com/search?q={target}")
    elif action == "system_control":
        if "shutdown" in target.lower():
            os.system("shutdown /s /t 10")
        elif "lock" in target.lower():
            os.system("rundll32.exe user32.dll,LockWorkStation")

def listen_loop():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        print("J.A.R.V.I.S. Background Service Active. Say 'Jarvis'...")

    while True:
        try:
            with mic as source:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            
            command = recognizer.recognize_google(audio, language="en-IN")
            print(f"Heard: {command}")

            if "jarvis" in command.lower():
                wake_screen()
                clean_command = command.lower().replace("jarvis", "").strip()
                
                if not clean_command:
                    speak("Ji sir, boliye kya kaam hai?")
                    with mic as source:
                        audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
                    clean_command = recognizer.recognize_google(audio, language="en-IN")

                response = requests.post(SERVER_URL, json={"command": clean_command})
                data = response.json()
                
                speak(data.get("reply", "Done sir."))
                execute_action(data.get("action"), data.get("target"))

        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            pass
        except Exception as e:
            print("Error:", e)
            time.sleep(1)

if __name__ == "__main__":
    listen_loop()
