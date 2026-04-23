import os
import json
import hashlib
import subprocess

LICENSE_FILE = os.path.expanduser("~/.clickfreeai/license.json")
FREE_COMMAND_LIMIT = 5

def get_machine_id() -> str:
    try:
        result = subprocess.run(["system_profiler", "SPHardwareDataType"], capture_output=True, text=True)
        for line in result.stdout.split("\n"):
            if "Serial Number" in line:
                serial = line.split(":")[-1].strip()
                return hashlib.sha256(serial.encode()).hexdigest()[:16]
    except:
        pass
    return "unknown"

def load_license():
    try:
        with open(LICENSE_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"key": None, "plan": "free", "commands_used": 0}

def save_license(data):
    os.makedirs(os.path.dirname(LICENSE_FILE), exist_ok=True)
    with open(LICENSE_FILE, 'w') as f:
        json.dump(data, f)

def is_pro():
    data = load_license()
    if data.get("plan") not in ("pro", "lifetime"):
        return False
    # Check expiry
    expires_at = data.get("expires_at")
    if expires_at:
        import datetime
        expiry = datetime.datetime.fromisoformat(expires_at)
        if datetime.datetime.now() > expiry:
            return False
    return True

def get_commands_used():
    return load_license().get("commands_used", 0)

def increment_usage():
    data = load_license()
    data["commands_used"] = data.get("commands_used", 0) + 1
    save_license(data)

def can_run_command():
    if is_pro():
        return True, None
    used = get_commands_used()
    if used >= FREE_COMMAND_LIMIT:
        return False, "Free limit reached. Upgrade at clickfreeai.vercel.app"
    return True, None

def activate_license(key: str) -> dict:
    try:
        from engine.license_server import validate_key
        machine_id = get_machine_id()
        result = validate_key(key, machine_id)
        if result["valid"]:
            data = load_license()
            data["key"] = key
            data["plan"] = result["plan"]
            data["expires_at"] = result.get("expires_at")
            data["days_left"] = result.get("days_left")
            save_license(data)
            msg = result["message"]
            if result.get("days_left"):
                msg += f" ({result['days_left']} days remaining)"
            return {"success": True, "plan": result["plan"], "message": msg}
        return {"success": False, "plan": "free", "message": result["message"]}
    except Exception as e:
        return {"success": False, "plan": "free", "message": str(e)}
