import time
import threading

CONFIRM_TIMEOUT = 5
_pending = None
_pending_lock = threading.Lock()

def check_risk(command):
    return command.get("risk", "low")

def request_confirmation(command, on_confirm, on_cancel):
    global _pending
    with _pending_lock:
        _pending = command
    print(f"[SAFETY] Awaiting confirmation for: {command['id']} — say 'confirm' or 'cancel'")
    confirmed = threading.Event()
    cancelled = threading.Event()
    def timeout_watcher():
        global _pending
        start = time.time()
        while time.time() - start < CONFIRM_TIMEOUT:
            if confirmed.is_set() or cancelled.is_set():
                return
            time.sleep(0.1)
        if not confirmed.is_set():
            print("[SAFETY] Timed out. Cancelled.")
            with _pending_lock:
                _pending = None
            on_cancel()
    threading.Thread(target=timeout_watcher, daemon=True).start()
    with _pending_lock:
        if _pending:
            _pending["_confirmed"] = confirmed
            _pending["_cancelled"] = cancelled
            _pending["_on_confirm"] = on_confirm
            _pending["_on_cancel"] = on_cancel

def resolve_confirmation(response):
    global _pending
    with _pending_lock:
        if not _pending:
            return
        confirmed = _pending.get("_confirmed")
        cancelled = _pending.get("_cancelled")
        on_confirm = _pending.get("_on_confirm")
        on_cancel = _pending.get("_on_cancel")
        cmd_id = _pending.get("id")
        _pending = None
    if response == "confirm":
        print(f"[SAFETY] Confirmed: {cmd_id}")
        confirmed.set()
        on_confirm()
    elif response == "cancel":
        print(f"[SAFETY] Cancelled: {cmd_id}")
        cancelled.set()
        on_cancel()

def has_pending():
    with _pending_lock:
        return _pending is not None
