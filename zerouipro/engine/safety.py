import time
import threading

# How long to wait for a confirmation gesture/voice (seconds)
CONFIRM_TIMEOUT = 5

# Holds a pending high/medium risk command waiting for confirmation
_pending: dict | None = None
_pending_lock = threading.Lock()


def check_risk(command: dict) -> str:
    """
    Returns the risk level of a command.
    Possible values: 'low', 'medium', 'high'
    """
    return command.get("risk", "low")


def request_confirmation(command: dict, on_confirm, on_cancel):
    """
    For medium and high risk commands.
    Waits CONFIRM_TIMEOUT seconds for a confirmation signal.
    Calls on_confirm() if confirmed, on_cancel() if not.
    """
    global _pending

    with _pending_lock:
        _pending = command

    print(f"[SAFETY] Awaiting confirmation for: {command['id']} ({command['risk']} risk)")
    print(f"[SAFETY] Say 'confirm' or 'cancel' within {CONFIRM_TIMEOUT} seconds...")

    # Start a timeout thread
    confirmed = threading.Event()
    cancelled = threading.Event()

    def timeout_watcher():
        start = time.time()
        while time.time() - start < CONFIRM_TIMEOUT:
            if confirmed.is_set() or cancelled.is_set():
                return
            time.sleep(0.1)
        # Timed out — treat as cancel
        if not confirmed.is_set():
            print("[SAFETY] Confirmation timed out. Action cancelled.")
            with _pending_lock:
                global _pending
                _pending = None
            on_cancel()

    watcher = threading.Thread(target=timeout_watcher, daemon=True)
    watcher.start()

    # Store events so executor can resolve them
    with _pending_lock:
        if _pending:
            _pending["_confirmed"] = confirmed
            _pending["_cancelled"] = cancelled
            _pending["_on_confirm"] = on_confirm
            _pending["_on_cancel"] = on_cancel


def resolve_confirmation(response: str):
    """
    Called when user says 'confirm' or 'cancel'.
    Resolves the pending command.
    """
    global _pending

    with _pending_lock:
        if not _pending:
            print("[SAFETY] No pending action to confirm.")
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


def has_pending() -> bool:
    """Returns True if there is a command waiting for confirmation."""
    with _pending_lock:
        return _pending is not None