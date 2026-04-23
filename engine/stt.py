import threading
import numpy as np
import sounddevice as sd
import os
import time
import ssl
import certifi
import json
import websocket

os.environ['SSL_CERT_FILE'] = certifi.where()

DEEPGRAM_API_KEY = "46d09e2b5cc23049174cd8006afeea40c904da34"
SAMPLE_RATE = 16000
FLAG_FILE = os.path.expanduser("~/.zerouipro/stt_enabled")
WS_URL = f"wss://api.deepgram.com/v1/listen?encoding=linear16&sample_rate={SAMPLE_RATE}&channels=1&model=nova-2&language=en&smart_format=true&interim_results=false&endpointing=400"

NOISE_WORDS = {
    "you", "the", "a", "an", "to", "of", "and", "is", "it",
    "thank you", "thanks", "okay", "ok", "bye", "hmm", "um",
    "uh", "oh", "ah", "huh", "yeah", ".", ","
}

_callback_fn = None

def set_callback(fn):
    global _callback_fn
    _callback_fn = fn

def set_enabled(val: bool):
    os.makedirs(os.path.dirname(FLAG_FILE), exist_ok=True)
    if val:
        with open(FLAG_FILE, 'w') as f:
            f.write("1")
        print("[STT] Started listening")
    else:
        if os.path.exists(FLAG_FILE):
            os.remove(FLAG_FILE)
        print("[STT] Stopped listening")

def is_enabled():
    return os.path.exists(FLAG_FILE)

def _loop():
    while True:
        try:
            if not is_enabled():
                time.sleep(0.5)
                continue

            print("[STT] Connecting to Deepgram...")

            ws = websocket.WebSocket(sslopt={"ca_certs": certifi.where()})
            ws.connect(
                WS_URL,
                header={"Authorization": f"Token {DEEPGRAM_API_KEY}"}
            )
            print("[STT] Connected — speak now!")

            # Receive thread
            def receive():
                while is_enabled():
                    try:
                        msg = ws.recv()
                        if not msg:
                            continue
                        data = json.loads(msg)
                        transcript = data.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "")
                        is_final = data.get("is_final", False)
                        if is_final and transcript and transcript.strip():
                            words = transcript.strip().split()
                            if len(words) >= 2 and transcript.lower().strip(".,!? ") not in NOISE_WORDS:
                                print(f"[STT] Heard: {transcript}")
                                if _callback_fn:
                                    _callback_fn(transcript)
                    except Exception as e:
                        if is_enabled():
                            print(f"[STT] Recv error: {e}")
                        break

            recv_thread = threading.Thread(target=receive, daemon=True)
            recv_thread.start()

            # Send mic audio
            def audio_callback(indata, frames, time_info, status):
                if is_enabled() and ws.connected:
                    audio_bytes = (indata * 32767).astype(np.int16).tobytes()
                    try:
                        ws.send_binary(audio_bytes)
                    except:
                        pass

            stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype='float32',
                blocksize=4000,
                callback=audio_callback
            )
            stream.start()

            while is_enabled():
                time.sleep(0.5)

            stream.stop()
            stream.close()
            ws.send(json.dumps({"type": "CloseStream"}))
            ws.close()
            print("[STT] Disconnected")

        except Exception as e:
            print(f"[STT] Error: {e}")
            time.sleep(2)

def start():
    print("[STT] Ready — toggle on to start listening")
    threading.Thread(target=_loop, daemon=True).start()
    threading.Event().wait()
