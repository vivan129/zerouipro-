import hashlib
import json
import os
import datetime
import secrets

KEYS_FILE = os.path.expanduser("~/.clickfreeai/keys.json")

PLAN_DURATIONS = {
    "pro_monthly": 31,
    "pro_yearly": 366,
    "lifetime": None  # never expires
}

def load_keys():
    try:
        with open(KEYS_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_keys(keys):
    os.makedirs(os.path.dirname(KEYS_FILE), exist_ok=True)
    with open(KEYS_FILE, 'w') as f:
        json.dump(keys, f, indent=2)

def generate_key(plan="pro_monthly", count=1):
    keys = load_keys()
    new_keys = []
    for _ in range(count):
        raw = secrets.token_hex(8).upper()
        key = f"CF-{raw[:4]}-{raw[4:8]}-{raw[8:12]}-{raw[12:16]}"
        days = PLAN_DURATIONS.get(plan)
        expires_at = None
        if days:
            expires_at = (datetime.datetime.now() + datetime.timedelta(days=days)).isoformat()
        keys[key] = {
            "plan": plan,
            "activated": False,
            "activated_by": None,
            "activated_at": None,
            "expires_at": expires_at,
            "created_at": datetime.datetime.now().isoformat()
        }
        new_keys.append(key)
    save_keys(keys)
    return new_keys

def validate_key(key: str, machine_id: str = "") -> dict:
    keys = load_keys()

    if key not in keys:
        return {"valid": False, "plan": "free", "message": "Invalid license key."}

    entry = keys[key]

    # Check expiry
    if entry.get("expires_at"):
        expiry = datetime.datetime.fromisoformat(entry["expires_at"])
        if datetime.datetime.now() > expiry:
            return {"valid": False, "plan": "free", "message": "License expired. Please renew at clickfreeai.vercel.app"}

    # Check machine lock
    if entry["activated"] and entry["activated_by"] and entry["activated_by"] != machine_id:
        return {"valid": False, "plan": "free", "message": "Key already activated on another device."}

    # Activate if first time
    if not entry["activated"]:
        keys[key]["activated"] = True
        keys[key]["activated_by"] = machine_id
        keys[key]["activated_at"] = datetime.datetime.now().isoformat()
        save_keys(keys)

    plan = entry["plan"]
    expires_at = entry.get("expires_at")
    days_left = None
    if expires_at:
        delta = datetime.datetime.fromisoformat(expires_at) - datetime.datetime.now()
        days_left = max(0, delta.days)

    return {
        "valid": True,
        "plan": "lifetime" if plan == "lifetime" else "pro",
        "raw_plan": plan,
        "expires_at": expires_at,
        "days_left": days_left,
        "message": f"{'Lifetime' if plan == 'lifetime' else 'Pro'} plan activated!"
    }

def renew_key(key: str) -> dict:
    """Extend an existing key by its plan duration."""
    keys = load_keys()
    if key not in keys:
        return {"success": False, "message": "Key not found"}

    entry = keys[key]
    plan = entry["plan"]
    days = PLAN_DURATIONS.get(plan)

    if not days:
        return {"success": False, "message": "Lifetime keys don't need renewal"}

    now = datetime.datetime.now()
    current_expiry = datetime.datetime.fromisoformat(entry["expires_at"]) if entry.get("expires_at") else now
    new_expiry = max(now, current_expiry) + datetime.timedelta(days=days)
    keys[key]["expires_at"] = new_expiry.isoformat()
    save_keys(keys)

    return {"success": True, "message": f"Renewed until {new_expiry.strftime('%Y-%m-%d')}"}

def revoke_key(key: str):
    keys = load_keys()
    if key in keys:
        keys[key]["activated"] = False
        keys[key]["activated_by"] = None
        keys[key]["expires_at"] = datetime.datetime.now().isoformat()
        save_keys(keys)
        return True
    return False

def list_keys():
    keys = load_keys()
    now = datetime.datetime.now()
    print(f"\n{'KEY':<45} {'PLAN':<15} {'STATUS':<12} {'EXPIRES'}")
    print("-" * 90)
    for key, entry in keys.items():
        status = "unused"
        if entry["activated"]:
            if entry.get("expires_at"):
                expiry = datetime.datetime.fromisoformat(entry["expires_at"])
                status = "active" if now < expiry else "expired"
            else:
                status = "active"
        expires = entry.get("expires_at", "never")[:10] if entry.get("expires_at") else "never"
        print(f"{key:<45} {entry['plan']:<15} {status:<12} {expires}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Commands:")
        print("  generate [pro_monthly|pro_yearly|lifetime] [count]")
        print("  validate KEY")
        print("  renew KEY")
        print("  revoke KEY")
        print("  list")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "generate":
        plan = sys.argv[2] if len(sys.argv) > 2 else "pro_monthly"
        count = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        keys = generate_key(plan, count)
        print(f"\nGenerated {len(keys)} {plan} key(s):")
        for k in keys:
            print(f"  {k}")
    elif cmd == "validate":
        result = validate_key(sys.argv[2])
        print(json.dumps(result, indent=2))
    elif cmd == "renew":
        result = renew_key(sys.argv[2])
        print(json.dumps(result, indent=2))
    elif cmd == "revoke":
        print("Revoked" if revoke_key(sys.argv[2]) else "Key not found")
    elif cmd == "list":
        list_keys()
