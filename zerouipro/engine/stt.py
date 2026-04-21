import queue
import threading
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
BLOCK_SIZE = 4000
SILENCE_THRESHOLD = 0.01
SILENCE_BLOCKS = 8  # how many silent blocks before we transcribe

model = WhisperModel("base", device="cpu", compute_type="int8")

audio_queue = queue.Queue()
_callback_fn = None


def set_callback(fn):
    """Register a function to call when a transcript is ready."""
    global _callback_fn
    _callback_fn = fn


def _audio_callback(indata, frames, time, status):
    audio_queue.put(indata.copy())


def _process_audio():
    buffer = []
    silent_blocks = 0

    while True:
        block = audio_queue.get()
        volume = np.linalg.norm(block)

        if volume > SILENCE_THRESHOLD:
            buffer.append(block)
            silent_blocks = 0
        elif buffer:
            silent_blocks += 1
            buffer.append(block)

            if silent_blocks >= SILENCE_BLOCKS:
                audio_data = np.concatenate(buffer).flatten().astype(np.float32)
                buffer = []
                silent_blocks = 0
                _transcribe(audio_data)


def _transcribe(audio_data):
    segments, _ = model.transcribe(audio_data, language="en")
    transcript = " ".join(seg.text.strip() for seg in segments).strip()

    if transcript and _callback_fn:
        print(f"[STT] Heard: {transcript}")
        _callback_fn(transcript)


def start():
    """Start listening in a background thread."""
    processor = threading.Thread(target=_process_audio, daemon=True)
    processor.start()

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        dtype="float32",
        channels=1,
        callback=_audio_callback,
    ):
        print("[STT] Listening...")
        threading.Event().wait()