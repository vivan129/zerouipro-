import subprocess
import base64
import os
import tempfile
import time
import anthropic
import pyautogui
import pyperclip

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SCREEN_TRIGGERS = [
    "fix this", "fix it", "fix the error",
    "what is this", "what's this", "explain this",
    "what does this do", "what does this mean",
    "reply to this", "reply to this email",
    "summarize this", "summarize this article",
    "translate this",
    "book this", "fill this",
    "what should i do", "what should i do next",
    "help me with this", "help",
    "read this", "read this to me",
    "what is on my screen", "what's on my screen",
]

def is_screen_command(transcript: str) -> bool:
    t = transcript.lower().strip()
    return any(trigger in t for trigger in SCREEN_TRIGGERS)

def take_screenshot() -> str:
    """Take screenshot and return base64 encoded image."""
    path = os.path.join(tempfile.gettempdir(), "clickfreeai_screen.png")
    subprocess.run(["screencapture", "-x", path], capture_output=True)
    time.sleep(0.3)
    with open(path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")

def speak(text: str):
    """Read text aloud using macOS TTS."""
    # Clean text for speech
    clean = text.replace("```", "").replace("**", "").replace("#", "")
    clean = clean[:400]  # limit length
    subprocess.Popen(["say", "-v", "Samantha", "-r", "200", clean])

def analyze_and_act(transcript: str) -> dict:
    """
    Core function — takes screenshot, sends to Claude Vision,
    gets back action + explanation, executes it.
    """
    print("[SCREEN AI] Taking screenshot...")
    screenshot_b64 = take_screenshot()

    print("[SCREEN AI] Analyzing screen...")

    system_prompt = """You are ClickFree AI's screen intelligence engine running on macOS.

The user has said a voice command while looking at their screen. You can see their screen.

Your job:
1. Understand what's on the screen
2. Understand what the user wants
3. Decide the best action to take
4. Return a JSON response

You must return ONLY this JSON, nothing else:
{
  "understanding": "what you see on screen in one sentence",
  "response": "what you will say back to the user - be conversational and helpful",
  "action": "none|type_text|run_command|open_url|copy_text|paste_text|click_coordinates",
  "action_params": {
    "text": "text to type if action is type_text",
    "command": "terminal command if action is run_command", 
    "url": "url if action is open_url",
    "content": "content to copy if action is copy_text",
    "x": 0,
    "y": 0
  },
  "confidence": "high|medium|low"
}

Examples:
- User says "fix this error", screen shows Python error → run_command with the fix
- User says "summarize this", screen shows article → response with summary, action none
- User says "reply to this email", screen shows Gmail → type_text with draft reply
- User says "what does this code do", screen shows VS Code → response explaining the code
- User says "translate this", screen shows foreign text → response with translation

Be direct and helpful. Execute actions confidently."""

    try:
        message = client.messages.create(
            model="claude-opus-4-5-20251101",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": screenshot_b64,
                            },
                        },
                        {
                            "type": "text",
                            "text": f"The user said: \"{transcript}\"\n\nAnalyze the screen and respond with the JSON."
                        }
                    ],
                }
            ],
        )

        import json
        import re
        raw = message.content[0].text.strip()
        raw = re.sub(r'^```json', '', raw).strip()
        raw = re.sub(r'^```', '', raw).strip()
        raw = re.sub(r'```$', '', raw).strip()
        result = json.loads(raw)

        print(f"[SCREEN AI] Understanding: {result.get('understanding')}")
        print(f"[SCREEN AI] Response: {result.get('response')}")
        print(f"[SCREEN AI] Action: {result.get('action')}")

        # Speak the response
        speak(result.get("response", ""))

        # Execute the action
        action = result.get("action", "none")
        params = result.get("action_params", {})

        if action == "type_text" and params.get("text"):
            time.sleep(1)
            pyperclip.copy(params["text"])
            pyautogui.hotkey("command", "v")

        elif action == "run_command" and params.get("command"):
            cmd = params["command"]
            print(f"[SCREEN AI] Running: {cmd}")
            # Open terminal and run command
            script = f'''
            tell application "Terminal"
                activate
                do script "{cmd}"
            end tell
            '''
            subprocess.Popen(["osascript", "-e", script])

        elif action == "open_url" and params.get("url"):
            subprocess.Popen(["open", params["url"]])

        elif action == "copy_text" and params.get("content"):
            pyperclip.copy(params["content"])
            speak("Copied to clipboard")

        return {
            "success": True,
            "understanding": result.get("understanding"),
            "response": result.get("response"),
            "action": action
        }

    except Exception as e:
        print(f"[SCREEN AI] Error: {e}")
        speak("Sorry, I couldn't analyze the screen. Try again.")
        return {"success": False, "error": str(e)}
