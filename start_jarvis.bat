@echo off
title J.A.R.V.I.S. Laptop Core
echo Installing required libraries for Jarvis Laptop Mode...
pip install SpeechRecognition pyttsx3 pyautogui requests pyaudio
echo.
echo Starting J.A.R.V.I.S. Background Service...
python laptop_jarvis.py
pause
