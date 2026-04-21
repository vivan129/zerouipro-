import re
from commands.registry import COMMAND_REGISTRY


def parse_intent(transcript: str) -> dict | None:
    """
    Takes a raw transcript string and returns a matched command dict or None.

    Example:
        parse_intent("open terminal") -> {"id": "open_terminal", "risk": "low", "action": ...}
    """
    text = transcript.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)  # strip punctuation

    for command in COMMAND_REGISTRY:
        for trigger in command["triggers"]:
            if trigger in text:
                print(f"[INTENT] Matched: '{text}' -> {command['id']}")
                return command

    print(f"[INTENT] No match for: '{text}'")
    return None