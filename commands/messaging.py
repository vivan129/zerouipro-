import subprocess
import time
import urllib.parse
import pyautogui
import pyperclip

def send_whatsapp(contact: str, message: str):
    """
    Uses WhatsApp URL scheme to open a chat.
    Works reliably on any Mac without coordinate clicking.
    """
    # First try to find the phone number from contacts via AppleScript
    contact_script = f"""
    tell application "Contacts"
        set matchedPeople to (every person whose name contains "{contact}")
        if length of matchedPeople > 0 then
            set thePerson to item 1 of matchedPeople
            set thePhones to phones of thePerson
            if length of thePhones > 0 then
                set theNumber to value of item 1 of thePhones
                return theNumber
            end if
        end if
        return ""
    end tell
    """
    result = subprocess.run(["osascript", "-e", contact_script], capture_output=True, text=True)
    phone = result.stdout.strip()
    
    if phone:
        # Clean phone number - remove spaces, dashes, brackets
        phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "").replace("+", "")
        if not phone.startswith("91"):
            phone = "91" + phone
        encoded_msg = urllib.parse.quote(message)
        url = f"whatsapp://send?phone={phone}&text={encoded_msg}"
        subprocess.Popen(["open", url])
        time.sleep(3)
        # Send the pre-filled message
        pyautogui.press("return")
        return True, f"Sent '{message}' to {contact}"
    else:
        # Fallback - just open WhatsApp and search manually
        subprocess.Popen(["open", "-a", "WhatsApp"])
        time.sleep(2)
        encoded_msg = urllib.parse.quote(message)
        subprocess.Popen(["open", f"whatsapp://send?text={encoded_msg}"])
        return False, f"Could not find phone number for {contact}"

def send_imessage(contact: str, message: str):
    script = f"""tell application "Messages"
        activate
        set targetBuddy to "{contact}"
        set targetService to id of 1st account whose service type = iMessage
        set theBuddy to participant targetBuddy of account id targetService
        send "{message}" to theBuddy
    end tell"""
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return result.returncode == 0, f"iMessage to {contact}"

def send_telegram(contact: str, message: str):
    subprocess.Popen(["open", "-a", "Telegram"])
    time.sleep(2.5)
    search_script = """
    tell application "Telegram" to activate
    delay 1
    tell application "System Events"
        tell process "Telegram"
            keystroke "f" using command down
            delay 0.8
        end tell
    end tell
    """
    subprocess.run(["osascript", "-e", search_script])
    time.sleep(0.5)
    pyperclip.copy(contact)
    pyautogui.hotkey("command", "v")
    time.sleep(2)
    pyautogui.key_down("down")
    time.sleep(0.3)
    pyautogui.press("return")
    time.sleep(1.5)
    pyperclip.copy(message)
    pyautogui.hotkey("command", "v")
    time.sleep(0.3)
    pyautogui.press("return")
    return True, f"Sent to {contact}"

def open_whatsapp():
    subprocess.Popen(["open", "-a", "WhatsApp"])

def open_telegram():
    subprocess.Popen(["open", "-a", "Telegram"])

def open_imessage():
    subprocess.Popen(["open", "-a", "Messages"])
