# J.A.R.V.I.S. Personal AI Assistant Setup Guide

Is project mein 2 main hisse hain:
1. **Cloud Brain (`app.py`)**: Ise Render par deploy karein taaki phone aur laptop dono isse baat kar sakein.
2. **Laptop Client (`laptop_client.py`)**: Ise apne laptop ke background mein chalayein.

---

## Step 1: Render Par Server Deploy Karein
1. Apne GitHub repository mein `app.py` aur `requirements.txt` upload karein.
2. Render.com par jaakar **New Web Service** banayein aur apna GitHub repo select karein.
3. **Start Command** mein likhein:
   `gunicorn app:app`
4. **Environment Variables** mein jaakar add karein:
   - Key: `GEMINI_API_KEY`
   - Value: *(Apni Gemini API Key paste karein)*
5. Deploy hone ke baad Render aapko ek URL dega (jaise `https://jarvis-ai.onrender.com`).
   - Is URL ko apne phone ke browser mein kholkar **"Add to Home Screen"** kar lein. Aapka Phone App taiyar hai!

---

## Step 2: Laptop Ko Voice Se Wake & Control Karna
1. `laptop_client.py` file kholein aur line 11 par `SERVER_URL` mein apna Render URL daalein:
   `SERVER_URL = "https://your-render-url.onrender.com/ask"`
2. Laptop ke terminal/CMD mein libraries install karein:
   `pip install requests SpeechRecognition pyttsx3 pyautogui pyaudio`
   *(Note: Windows par agar `pyaudio` mein error aaye toh `pip install pipwin` aur fir `pipwin install pyaudio` chalayein).*
3. **Auto-Unlock Setup (Windows):**
   - Laptop ki Settings > Accounts > Sign-in options mein jaakar **Windows Hello Face Recognition** on kar lein.
   - Jab laptop lock hoga aur aap **"Jarvis"** bolenge, toh script screen on karega aur Windows Hello aapka chehra dekhkar turant laptop unlock kar dega!
4. Script ko run karein:
   `python laptop_client.py`

---

## Step 3: Phone Ko Lock Screen Se Unlock Karna (Android)
1. Play Store se **Tasker** aur **AutoVoice** apps install karein.
2. AutoVoice mein **"Continuous Listening"** on karein aur wake word `"Jarvis"` set karein.
3. Tasker mein ek Profile banayein:
   - **Event:** Plugin -> AutoVoice -> Recognized ("Jarvis")
   - **Task:**
     1. Display -> Turn On
     2. AutoInput -> Unlock Screen (apna PIN/Pattern set karein)
     3. Browse URL -> Apna Render Web App URL kholein.
