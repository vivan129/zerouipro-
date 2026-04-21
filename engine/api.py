from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import engine.safety as safety
import engine.logger as logger
from engine.intent import parse_intent
from engine.executor import run

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

_state = {"last_transcript": "", "last_command": "", "last_status": "idle", "blocked_reason": "", "pending_confirmation": False, "listening_enabled": False, "hud_visible": False}

class TranscriptPayload(BaseModel):
    text: str

class ConfirmPayload(BaseModel):
    response: str

@app.get("/status")
def get_status():
    return _state

@app.post("/transcript")
def receive_transcript(payload: TranscriptPayload):
    text = payload.text.strip()
    _state["last_transcript"] = text
    _state["last_status"] = "listening"
    if safety.has_pending():
        if any(w in text.lower() for w in ["confirm", "yes", "do it"]):
            safety.resolve_confirmation("confirm")
            _state["last_status"] = "confirmed"
            _state["pending_confirmation"] = False
        elif any(w in text.lower() for w in ["cancel", "no", "stop"]):
            safety.resolve_confirmation("cancel")
            _state["last_status"] = "cancelled"
            _state["pending_confirmation"] = False
        return {"ok": True}
    command = parse_intent(text)
    if command:
        _state["last_command"] = command.get("description", command.get("action", ""))
        if command.get("risk") in ("medium", "high"):
            _state["pending_confirmation"] = True
            _state["last_status"] = "awaiting_confirmation"
        run(command, transcript=text)
    else:
        logger.log_no_match(text)
        _state["last_status"] = "no_match"
    return {"ok": True}

@app.post("/confirm")
def confirm_action(payload: ConfirmPayload):
    safety.resolve_confirmation(payload.response)
    _state["pending_confirmation"] = False
    _state["last_status"] = payload.response
    return {"ok": True}

@app.get("/health")
def health():
    return {"alive": True}

from engine.license import activate_license, load_license, is_pro, get_commands_used, FREE_COMMAND_LIMIT

class LicensePayload(BaseModel):
    key: str

@app.post("/license/activate")
def activate(payload: LicensePayload):
    result = activate_license(payload.key)
    return result

@app.get("/license/status")
def license_status():
    data = load_license()
    return {
        "plan": data.get("plan", "free"),
        "commands_used": get_commands_used(),
        "limit": FREE_COMMAND_LIMIT,
        "is_pro": is_pro()
    }

from engine.license import activate_license, load_license, is_pro, get_commands_used, FREE_COMMAND_LIMIT

class LicensePayload(BaseModel):
    key: str

@app.post("/license/activate")
def activate(payload: LicensePayload):
    result = activate_license(payload.key)
    return result

@app.get("/license/status")
def license_status():
    data = load_license()
    return {
        "plan": data.get("plan", "free"),
        "commands_used": get_commands_used(),
        "limit": FREE_COMMAND_LIMIT,
        "is_pro": is_pro()
    }

@app.get("/history")
def get_history():
    try:
        import os
        log_path = os.path.join(os.path.dirname(__file__), "..", "logs", "usage.log")
        history = []
        with open(log_path, "r") as f:
            for line in f.readlines()[-20:]:
                parts = line.strip().split("  ")
                if len(parts) >= 2:
                    time_str = parts[0].strip("[]")
                    status = parts[1].lower()
                    command = parts[2] if len(parts) > 2 else ""
                    history.append({
                        "time": time_str[-8:],
                        "status": "success" if "success" in status else "cancelled" if "cancel" in status else "error",
                        "command": command,
                        "transcript": command
                    })
        return {"history": history}
    except:
        return {"history": []}

@app.post("/start")
def start_engine():
    _state["last_status"] = "idle"
    _state["listening_enabled"] = True
    return {"ok": True}

@app.post("/stop")
def stop_engine():
    _state["last_status"] = "stopped"
    _state["listening_enabled"] = False
    return {"ok": True}

@app.post("/wake")
def wake_detected():
    _state["last_status"] = "listening"
    _state["last_transcript"] = "Hey Zero detected..."
    return {"ok": True}

@app.get("/hud_state")
def hud_state():
    return {"visible": _state.get("hud_visible", False)}

@app.post("/start")
def start_engine_final():
    _state["last_status"] = "idle"
    _state["listening_enabled"] = True
    _state["hud_visible"] = True
    try:
        import engine.stt as stt
        stt.set_enabled(True)
    except: pass
    return {"ok": True}

@app.post("/stop")
def stop_engine_final():
    _state["last_status"] = "stopped"
    _state["listening_enabled"] = False
    _state["hud_visible"] = False
    try:
        import engine.stt as stt
        stt.set_enabled(False)
    except: pass
    return {"ok": True}
