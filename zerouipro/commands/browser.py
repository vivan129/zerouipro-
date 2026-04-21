import subprocess
import pyautogui


def new_tab():
    """Opens a new tab in the frontmost browser window."""
    pyautogui.hotkey("command", "t")


def close_tab():
    """Closes the current browser tab."""
    pyautogui.hotkey("command", "w")


def go_back():
    """Navigates back one page in the browser."""
    pyautogui.hotkey("command", "[")


def search_web(query: str = ""):
    """Opens Google search. Optionally types the query."""
    subprocess.Popen(["open", f"https://www.google.com/search?q={query}"])


def open_github():
    """Opens GitHub in the browser."""
    subprocess.Popen(["open", "https://github.com"])