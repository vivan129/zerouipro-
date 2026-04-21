import threading
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
CHUNK_SECONDS = 5
VOLUME_THRESHOLD = 0.8

WHISPER_PROMPT = (
    "hey zero, open terminal, open safari, open chrome, open vscode, "
    "take screenshot, search for, type, copy, paste, undo, redo, "
    "switch window, open github, run tests, new tab, close tab, "
    "open spotify, open slack, open notion, open figma, open finder"
)

NOISE_WORDS = {
    "you", "the", "a", "an", "to", "of", "and", "is", "it",
    "thank you", "thanks", "okay", "ok", "bye", "hmm", "um",
    "uh", "oh", "ah", "huh", "yeah", "yes", "no", ".", ",",
    "you.", "the.", "okay.", "ok."
}

print("[STT] Loading Whisper model...")
model = WhisperModel("small", device="cpu", compute_type="int8")
print("[STT] Model ready.")

_callback_fn = None
_enabled = False

def set_callback(fn):
    global _callback_fn
    _callback_fn = fn

def set_enabled(val: bool):
    global _enabled
    _enabled = val
    print(f"[STT] {'Started' if val else 'Stopped'} listening")

def _loop():
    while True:
        try:
            if not _enabled:
                import time
                time.sleep(0.3)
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

            segments, info = model.transcribe(
                audio_flat,
                language="en",
                beam_size=5,
                best_of=5,
                temperature=0.0,
                condition_on_previous_text=False,
                initial_prompt=WHISPER_PROMPT,
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=500,
                    threshold=0.6,
                    min_speech_duration_ms=400,
                    speech_pad_ms=200,
                )
            )

            transcript = " ".join(
                s.text.strip() for s in segments
            ).strip().strip(".,!?")

            if not transcript:
                continue

            if transcript.lower().strip(".,!? ") in NOISE_WORDS:
                print(f"[STT] Noise filtered: '{transcript}'")
                continue

            words = transcript.split()
            if len(words) < 2:
                print(f"[STT] Too short: '{transcript}'")
                continue

            print(f"[STT] Heard: {transcript}")
            if _callback_fn:
                _callback_fn(transcript)

        except Exception as e:
            print(f"[STT] Error: {e}")

def start():
    print("[STT] Ready — toggle on to start listening")
    threading.Thread(target=_loop, daemon=True).start()
    threading.Event().wait()
