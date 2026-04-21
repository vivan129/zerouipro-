import inspect
import subprocess
import pyautogui
import engine.safety as safety
import engine.logger as logger
from engine.license import can_run_command, increment_usage


def run(intent: dict, transcript: str = ""):
    # Check license before running
    allowed, reason = can_run_command()
    if not allowed:
        print(f"[EXECUTOR] Blocked — {reason}")
        logger.log_error("license_limit", reason)
        return {"blocked": True, "reason": reason}

    risk = intent.get("risk", "low")
    desc = intent.get("description", intent.get("action"))

    if risk == "low":
        _execute(intent, transcript)
    elif risk == "medium":
        if safety.has_pending():
            return
        safety.request_confirmation(
            {"id": desc, "risk": risk},
            on_confirm=lambda: _execute(intent, transcript),
            on_cancel=lambda: logger.log_cancelled(desc),
        )
    elif risk == "high":
        if safety.has_pending():
            return
        safety.request_confirmation(
            {"id": desc, "risk": risk},
            on_confirm=lambda: _second_confirm(intent, transcript),
            on_cancel=lambda: logger.log_cancelled(desc),
        )


def _second_confirm(intent, transcript):
    desc = intent.get("description", intent.get("action"))
    safety.request_confirmation(
        {"id": desc, "risk": intent.get("risk")},
        on_confirm=lambda: _execute(intent, transcript),
        on_cancel=lambda: logger.log_cancelled(desc),
    )


def _execute(intent: dict, transcript: str = ""):
    action = intent.get("action")
    params = intent.get("params", {})
    desc = intent.get("description", action)

    try:
        if action == "open_app":
            app = params.get("app", "")
            subprocess.Popen(["open", "-a", app])
        elif action == "type_text":
            import time
            time.sleep(0.1)
            text = params.get("text", "")
            pyautogui.typewrite(text, interval=0.05)
        elif action == "search_web":
            query = params.get("query", "").replace(" ", "+")
            subprocess.Popen(["open", f"https://www.google.com/search?q={query}"])
        elif action == "open_url":
            url = params.get("url", "")
            subprocess.Popen(["open", url])
        elif action == "hotkey":
            keys = params.get("keys", [])
            if keys:
                pyautogui.hotkey(*keys)
        elif action == "run_script":
            script = params.get("script", "")
            subprocess.Popen(["osascript", "-e", script])
        elif action == "system_action":
            script = params.get("script", "")
            if script:
                subprocess.Popen(["osascript", "-e", script])
        else:
            print(f"[EXECUTOR] Unknown action: {action}")
            return

        increment_usage()
        logger.log_success(desc)
        print(f"[EXECUTOR] Done: {desc}")

    except Exception as e:
        logger.log_error(desc, str(e))
        print(f"[EXECUTOR] Error: {desc} — {e}")
