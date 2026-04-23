import threading
import uvicorn
import sys
import os

# Make sure engine/ and root are importable
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import engine.stt as stt
from engine.api import app
from engine.api import _state


def on_transcript(text: str):
    """
    Called by stt.py every time speech is detected.
    Forwards transcript to the API handler directly.
    """
    import requests
    try:
        requests.post(
            "http://localhost:8000/transcript",
            json={"text": text},
            timeout=3,
        )
    except Exception as e:
        print(f"[MAIN] Failed to send transcript to API: {e}")


def start_stt():
    """Starts the voice listener in a background thread."""
    print("[MAIN] Starting STT engine...")
    stt.set_callback(on_transcript)
    stt.start()


def start_api():
    """Starts the FastAPI server on port 8000."""
    print("[MAIN] Starting API server on http://localhost:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")


if __name__ == "__main__":
    print("""
  ███████╗███████╗██████╗  ██████╗ ██╗   ██╗██╗
     ███╔╝██╔════╝██╔══██╗██╔═══██╗██║   ██║██║
    ███╔╝ █████╗  ██████╔╝██║   ██║██║   ██║██║
   ███╔╝  ██╔══╝  ██╔══██╗██║   ██║██║   ██║██║
  ███████╗███████╗██║  ██║╚██████╔╝╚██████╔╝██║
  ╚══════╝╚══════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝
  ClickFree AI — Voice Engine v0.1
    """)

    # Start STT in background thread
    stt_thread = threading.Thread(target=start_stt, daemon=True)
    stt_thread.start()

    # Start API server (blocking — keeps process alive)
    start_api()