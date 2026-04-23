import threading
import uvicorn
import sys
import os
import requests

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()

import engine.stt as stt
import engine.wake_word as wake
from engine.api import app

WAKE_MODE = False  # Set False to always listen without wake word

def on_transcript(text: str):
    try:
        requests.post(
            "http://localhost:8000/transcript",
            json={"text": text},
            timeout=3,
        )
    except Exception as e:
        print(f"[MAIN] Failed to send transcript: {e}")
    finally:
        if WAKE_MODE:
            wake.set_active(False)
            print("[WAKE] Back to wake word mode")

def on_wake_word():
    print("[MAIN] Wake word heard — starting STT...")
    requests.post("http://localhost:8000/wake", json={}).ignore_errors if hasattr(requests, 'ignore_errors') else None
    try:
        requests.post("http://localhost:8000/wake", json={}, timeout=2)
    except:
        pass

def start_stt():
    print("[MAIN] Starting STT engine...")
    stt.set_callback(on_transcript)
    stt.start()

def start_wake():
    print("[MAIN] Starting wake word detector...")
    wake.set_callback(on_wake_word)
    wake.start()

def start_api():
    print("[MAIN] Starting API on http://localhost:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

if __name__ == "__main__":
    print("ClickFree AI v0.1 starting...")

    if WAKE_MODE:
        wake_thread = threading.Thread(target=start_wake, daemon=True)
        wake_thread.start()

    stt_thread = threading.Thread(target=start_stt, daemon=True)
    stt_thread.start()

    start_api()
