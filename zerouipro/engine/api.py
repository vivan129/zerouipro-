from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import engine.safety as safety
import engine.logger as logger
from intent import parse_intent
from executor import run

app = FastAPI()

# Allow Tauri frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tracks the last heard transcript and last matched command
_state = {
    "last_transcript": "",
    "last_command": "",
    "last_status": "idle",  # idle | listening | confirmed | cancelled | error
    "pending_confirmation": False,
}


class TranscriptPayload(BaseModel):
    text: str


class ConfirmPayload(BaseModel):
    response: str  # "confirm" or "cancel"


@app.get("/status")
def get_status():
    """
    Frontend polls this every second to update the HUD.
    Returns current app state.
    """
    return {
        "status": _state["last_status"],
        "transcript": _state["last_transcript"],
        "command": _state["last_command"],
        "pending": _state["pending_confirmation"],
    }


@app.post("/transcript")
def receive_transcript(payload: TranscriptPayload):
    """
    Called by stt.py when a new transcript is ready.
    Runs it through intent matching and executor.
    """
    text = payload.text.strip()
    _state["last_transcript"] = text
    _state["last_status"] = "listening"

    # If waiting for confirm/cancel, route there first
    if safety.has_pending():
        if any(word in text.lower() for word in ["confirm", "yes", "do it"]):
            safety.resolve_confirmation("confirm")
            _state["last_status"] = "confirmed"
            _state["pending_confirmation"] = False
        elif any(word in text.lower() for word in ["cancel", "no", "stop"]):
            safety.resolve_confirmation("cancel")
            _state["last_status"] = "cancelled"
            _state["pending_confirmation"] = False
        return {"ok": True}

    # Normal flow — match intent and run
    command = parse_intent(text)

    if command:
        _state["last_command"] = command["id"]
        risk = command.get("risk", "low")

        if risk in ("medium", "high"):
            _state["pending_confirmation"] = True
            _state["last_status"] = "awaiting_confirmation"

        run(command, transcript=text)
    else:
        logger.log_no_match(text)
        _state["last_status"] = "no_match"

    return {"ok": True}


@app.post("/confirm")
def confirm_action(payload: ConfirmPayload):
    """
    Manual confirm/cancel endpoint — for gesture-based confirmation
    or the HUD confirm button.
    """
    safety.resolve_confirmation(payload.response)
    _state["pending_confirmation"] = False
    _state["last_status"] = payload.response
    return {"ok": True}


@app.get("/health")
def health():
    """Simple health check so Tauri knows the engine is running."""
    return {"alive": True}