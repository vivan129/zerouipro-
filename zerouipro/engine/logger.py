import os
import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
USAGE_LOG = os.path.join(LOG_DIR, "usage.log")
ERROR_LOG = os.path.join(LOG_DIR, "errors.log")


def _timestamp() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _write(filepath: str, message: str):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(filepath, "a") as f:
        f.write(f"[{_timestamp()}] {message}\n")


def log_success(cmd_id: str):
    """Logs a successfully executed command."""
    _write(USAGE_LOG, f"SUCCESS  {cmd_id}")
    print(f"[LOG] Success: {cmd_id}")


def log_cancelled(cmd_id: str):
    """Logs a command that was cancelled by the user."""
    _write(USAGE_LOG, f"CANCELLED  {cmd_id}")
    print(f"[LOG] Cancelled: {cmd_id}")


def log_error(cmd_id: str, error: str):
    """Logs a command that threw an error."""
    _write(ERROR_LOG, f"ERROR  {cmd_id}  |  {error}")
    print(f"[LOG] Error in {cmd_id}: {error}")


def log_no_match(transcript: str):
    """Logs when a transcript didn't match any command."""
    _write(USAGE_LOG, f"NO_MATCH  '{transcript}'")
    print(f"[LOG] No match: {transcript}")