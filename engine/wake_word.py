import threading
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
CHUNK_SECONDS = 2
VOLUME_THRESHOLD = 0.3
WAKE_WORDS = ["hey zero", "hey zero,", "hey, zero", "zero", "hey zer"]

print("[WAKE] Loading wake word model...")
model = WhisperModel("tiny", device="cpu", compute_type="int8")
print("[WAKE] Wake word detector ready.")

_callback_fn = None
_active = False

def set_callback(fn):
    global _callback_fn
    _callback_fn = fn

def set_active(val: bool):
    global _active
    _active = val
    print(f"[WAKE] {'Activated' if val else 'Deactivated'}")

def is_active():
    return _active

def _listen_for_wake_word():
    global _active
    while True:
        try:
            if _active:
                # Already in command mode — skip wake word detection
                import time
                time.sleep(0.5)
                continue

            audio = sd.rec(
                int(CHUNK_SECONDS * SAMPLE_RATE),
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            audio_flat = audio.flatten()

            volume = np.linalg.norm(audio_flat)
            if volume < VOLUME_THRESHOLD:
                continue

            segments, _ = model.transcribe(
                audio_flat,
                language="en",
                beam_size=1,
                temperature=0.0,
                vad_filter=True,
            )

            transcript = " ".join(s.text.strip() for s in segments).strip().lower()

            if any(w in transcript for w in WAKE_WORDS):
                print(f"[WAKE] Wake word detected: '{transcript}'")
                _active = True
                if _callback_fn:
                    _callback_fn()

        except Exception as e:
            print(f"[WAKE] Error: {e}")

def start():
    thread = threading.Thread(target=_listen_for_wake_word, daemon=True)
    thread.start()
    print("[WAKE] Listening for 'Hey Zero'...")
