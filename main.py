import os
import speech_recognition as sr
import webbrowser
import pyttsx3
import music_library
from gtts import gTTS
import pygame
from jarvis_info import handle_command
import pywhatkit
import pyautogui
import sys
import random
import edge_tts
from AppOpener import open as open_app
from AppOpener import close as close_app

recognizer = sr.Recognizer()
recognizer.pause_threshold = 0.6
recognizer.non_speaking_duration = 0.4
recognizer.dynamic_energy_threshold = False

WAKE_WORDS = ("jarvis", "jarvice", "jarvis's", "jarvis is", "jervis", "jarves", "jarvish" ,"jar")

def speak_old(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()

def speak(text):
    temp_file = "temp.mp3"
    pygame.mixer.init()
    try:
        edge_tts.Communicate(text.strip(), "en-GB-RyanNeural").save_sync(temp_file)
        pygame.time.wait(150)
        pygame.mixer.music.load(temp_file)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
    except Exception as e:
        print(f"Playback error, falling back to pyttsx3: {e}")
        speak_old(text)
    finally:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        pygame.mixer.quit()
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except PermissionError:
                pass

def media_control(cmd):
    if "volume down" in cmd or "decrease" in cmd or "lower" in cmd:
        pyautogui.press("volumedown", presses=5)
    elif "volume up" in cmd or "increase" in cmd:
        pyautogui.press("volumeup", presses=5)
    elif "unmute" in cmd:
        # Volume up always unmutes on Windows; volume down restores the level
        pyautogui.press(["volumeup", "volumedown"])
    elif "mute" in cmd:
        pyautogui.press("volumemute")
    elif "next" in cmd:
        pyautogui.press("nexttrack")
    elif "previous" in cmd:
        pyautogui.press("prevtrack")
    elif "pause" in cmd or "resume" in cmd or "pause pause" in cmd or "resume resume" in cmd:
        pyautogui.press("playpause")
    else:
        speak("Say volume up, volume down, mute, pause, or next song.")

def process_command(c):

    cmd = c.lower().strip()
    #Commands to exit the program without crashing it : 
    if cmd in ("stop", "quit", "exit", "goodbye", "shut down" , "shutdown"):
        speak(random.choice([
            "Powering down. Have a great day, sir.",
            "As you wish, sir. Signing off .",
            "I'll be here when you need me, sir.",
        ]))
        sys.exit()
    #command to play any music you like on youtube : 
    if cmd.startswith("play"):
        parts = cmd.split(" ", 1)
        if len(parts) < 2 or not parts[1].strip():
            speak("Please tell me which song to play.")
            return
        song = parts[1].strip()
        link = music_library.music.get(song)
        if link:
            webbrowser.open(link)
        else:
            speak(f"Playing {song} on YouTube.")
            pywhatkit.playonyt(song)

    elif "close tab" in cmd:   #used to close tab
        pyautogui.hotkey("ctrl", "w")
     
    elif cmd.startswith("close "):  #used to close any app
        app = cmd.replace("close ", "", 1).strip()
        try:
            close_app(app, match_closest=True, throw_error=True)
            speak(f"Closing {app}.")
        except Exception:
            speak(f"Sorry, I couldn't close {app}.")
    elif "open google" in cmd:
        webbrowser.open("https://google.com")
    elif "linkedin" in cmd:
        webbrowser.open("https://www.linkedin.com")
    elif "open youtube" in cmd:
        webbrowser.open("https://www.youtube.com")
    elif "open whatsapp" in cmd:
        webbrowser.open("https://web.whatsapp.com")
         
    elif cmd.startswith("open "):
        app = cmd.replace("open ", "", 1).strip()
        try:
            open_app(app, match_closest=True, throw_error=True)
            speak(f"Opening {app}.")
        except Exception:
            speak(f"Sorry, I couldn't find {app}.")

    elif "thank" in cmd:
        speak(random.choice([
            "You're welcome, sir.",
            "My pleasure, sir.",
            "Anytime, sir.",
        ]))
            
    elif any(w in cmd for w in ("volume", "mute", "pause", "resume", "next song", "previous song")):
        media_control(cmd)
    else:
        # time, weather and news
        reply = handle_command(cmd)
        if reply:
            print("Jarvis:", reply)
            speak(reply)
        else:
            speak("Sorry, I don't know that one yet.")

if __name__ == "__main__":
    speak("Initializing Jarvis.")
    with sr.Microphone() as source:
        print("Stay quiet for a moment...")
        recognizer.adjust_for_ambient_noise(source, duration=1.5)
    recognizer.energy_threshold = max(recognizer.energy_threshold, 70)
    print("Threshold:", recognizer.energy_threshold)

    while True:
        try:
            # Keep the mic open until the wake word is heard
            with sr.Microphone() as source:
                print("Listening.....")
                while True:
                    audio = recognizer.listen(source, phrase_time_limit=3)
                    try:
                        result = recognizer.recognize_google(audio, language="en-IN", show_all=True)
                    except sr.UnknownValueError:
                        continue  # just noise: keep the mic open
                    if not result:
                        continue
                    # Check all of Google's guesses, not only the top one
                    guesses = [a["transcript"].lower() for a in result["alternative"]]
                    print("Heard:", guesses)
                    if any(w in g for g in guesses for w in WAKE_WORDS):
                        break

            speak("Yes sir.")

            with sr.Microphone() as source:
                print("Jarvis Active...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)

            command = recognizer.recognize_google(audio, language="en-IN")
            print("Command:", repr(command))
            process_command(command)
        except sr.WaitTimeoutError:
            print("Timed out waiting for speech.")
        except sr.UnknownValueError:
            print("Could not understand audio.")
        except sr.RequestError as e:
            print(f"Google API error: {e}")
        except Exception as e:
            print(f"error; {e}")