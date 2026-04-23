import inspect
import subprocess
import time
import pyautogui
import engine.safety as safety
import engine.logger as logger
from engine.license import can_run_command, increment_usage


def run(intent: dict, transcript: str = ""):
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
        # MESSAGING
        if action == "send_whatsapp":
            from commands.messaging import send_whatsapp
            contact = params.get("contact", "")
            message = params.get("message", "")
            success, msg = send_whatsapp(contact, message)
            print(f"[EXECUTOR] WhatsApp: {msg}")

        elif action == "send_imessage":
            from commands.messaging import send_imessage
            contact = params.get("contact", "")
            message = params.get("message", "")
            success, msg = send_imessage(contact, message)
            print(f"[EXECUTOR] iMessage: {msg}")

        elif action == "send_telegram":
            from commands.messaging import send_telegram
            contact = params.get("contact", "")
            message = params.get("message", "")
            success, msg = send_telegram(contact, message)
            print(f"[EXECUTOR] Telegram: {msg}")

        elif action == "open_whatsapp":
            from commands.messaging import open_whatsapp
            open_whatsapp()

        elif action == "open_telegram":
            from commands.messaging import open_telegram
            open_telegram()

        # SYSTEM
        elif action == "open_app":
            app = params.get("app", "")
            subprocess.Popen(["open", "-a", app])

        elif action == "screenshot":
            pyautogui.hotkey("command", "shift", "3")

        elif action == "type_text":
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

        elif action == "system_action" or action == "run_script":
            script = params.get("script", "")
            if script:
                subprocess.Popen(["osascript", "-e", script])


        elif action == "spotify_play":
            from commands.media import spotify_play
            query = params.get("query", "")
            spotify_play(query)

        elif action == "spotify_pause":
            from commands.media import spotify_pause
            spotify_pause()

        elif action == "spotify_next":
            from commands.media import spotify_next
            spotify_next()

        elif action == "spotify_previous":
            from commands.media import spotify_previous
            spotify_previous()

        elif action == "volume_up":
            from commands.media import volume_up
            volume_up()

        elif action == "volume_down":
            from commands.media import volume_down
            volume_down()

        elif action == "volume_mute":
            from commands.media import volume_mute
            volume_mute()

        elif action == "volume_unmute":
            from commands.media import volume_unmute
            volume_unmute()

        elif action == "set_volume":
            from commands.media import set_volume
            set_volume(int(params.get("level", 50)))

        elif action == "brightness_up":
            from commands.media import brightness_up
            brightness_up()

        elif action == "brightness_down":
            from commands.media import brightness_down
            brightness_down()

        elif action == "open_spotify":
            subprocess.Popen(["open", "-a", "Spotify"])

        else:
            print(f"[EXECUTOR] Unknown action: {action}")
            return

        increment_usage()
        logger.log_success(desc)
        print(f"[EXECUTOR] Done: {desc}")

    except Exception as e:
        logger.log_error(desc, str(e))
        print(f"[EXECUTOR] Error: {desc} — {e}")
