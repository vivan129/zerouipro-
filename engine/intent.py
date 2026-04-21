import json
import re
import os
import anthropic

SYSTEM_PROMPT = """
You are the intent parser for ZeroUI Pro, a voice control app for macOS.

The user will say a voice command. Your job is to extract the intent.

Respond ONLY with a JSON object, no markdown, no backticks, no explanation:
{
  "action": "open_app" | "type_text" | "search_web" | "open_url" | "hotkey" | "run_script" | "system_action" | "unknown",
  "params": {
    "app": "app name if opening an app",
    "text": "text to type if typing",
    "query": "search query if searching",
    "url": "url if opening a url",
    "keys": ["cmd", "c"] if hotkey,
    "script": "osascript or shell command if needed"
  },
  "risk": "low" | "medium" | "high",
  "description": "one line of what you will do"
}

Risk guide:
- low: opening apps, typing, searching, screenshots, new tab
- medium: quitting apps, running scripts, locking screen
- high: deleting files, emptying trash, force quitting, shutdown

Only return raw JSON. No markdown. No backticks. No explanation whatsoever.
"""

def parse_intent(transcript: str):
    print(f"[INTENT] Parsing: '{transcript}'")
    try:
        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=256,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": transcript}]
        )
        raw = message.content[0].text.strip()
        raw = re.sub(r"^```json", "", raw).strip()
        raw = re.sub(r"^```", "", raw).strip()
        raw = re.sub(r"```$", "", raw).strip()
        intent = json.loads(raw)
        print(f"[INTENT] Parsed: {intent}")
        if intent.get("action") == "unknown":
            print(f"[INTENT] Could not understand: '{transcript}'")
            return None
        return intent
    except Exception as e:
        print(f"[INTENT] Error parsing intent: {e}")
        return None
