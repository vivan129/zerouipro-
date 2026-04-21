import os
import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
USAGE_LOG = os.path.join(LOG_DIR, "usage.log")
ERROR_LOG = os.path.join(LOG_DIR, "errors.log")

def _timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def _write(filepath, message):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(filepath, "a") as f:
        f.write(f"[{_timestamp()}] {message}\n")

def log_success(cmd_id):
    _write(USAGE_LOG, f"SUCCESS  {cmd_id}")

def log_cancelled(cmd_id):
    _write(USAGE_LOG, f"CANCELLED  {cmd_id}")

def log_error(cmd_id, error):
    _write(ERROR_LOG, f"ERROR  {cmd_id}  |  {error}")

def log_no_match(transcript):
    _write(USAGE_LOG, f"NO_MATCH  '{transcript}'")
