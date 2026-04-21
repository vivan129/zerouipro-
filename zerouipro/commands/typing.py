import pyautogui
import time


def type_text(text: str = ""):
    """Types the given text at the current cursor position."""
    time.sleep(0.1)  # tiny delay so focus is correct
    pyautogui.typewrite(text, interval=0.05)


def press_enter():
    """Presses the Enter/Return key."""
    pyautogui.press("enter")


def copy():
    """Presses Cmd+C to copy."""
    pyautogui.hotkey("command", "c")


def paste():
    """Presses Cmd+V to paste."""
    pyautogui.hotkey("command", "v")


def undo():
    """Presses Cmd+Z to undo."""
    pyautogui.hotkey("command", "z")


def select_all():
    """Presses Cmd+A to select all."""
    pyautogui.hotkey("command", "a")