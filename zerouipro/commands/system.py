import subprocess
import pyautogui
import time


def open_terminal():
    """Opens the Terminal app using macOS open command."""
    subprocess.Popen(["open", "-a", "Terminal"])


def open_vscode():
    """Opens VS Code. Assumes 'code' CLI is installed."""
    subprocess.Popen(["open", "-a", "Visual Studio Code"])


def open_browser():
    """Opens the default browser."""
    subprocess.Popen(["open", "-a", "Safari"])


def switch_window():
    """Cycles to the next window using Cmd+Tab."""
    pyautogui.hotkey("command", "tab")


def take_screenshot():
    """Takes a screenshot using macOS native shortcut."""
    pyautogui.hotkey("command", "shift", "3")


def lock_screen():
    """Locks the macOS screen."""
    subprocess.Popen([
        "osascript", "-e",
        'tell application "System Events" to keystroke "q" using {control down, command down}'
    ])


def empty_trash():
    """Empties the trash via AppleScript. HIGH RISK — needs dual confirm."""
    subprocess.Popen([
        "osascript", "-e",
        'tell application "Finder" to empty trash'
    ])


def quit_app():
    """Quits the frontmost application using Cmd+Q."""
    pyautogui.hotkey("command", "q")


def run_tests():
    """Opens terminal and runs pytest. MEDIUM RISK."""
    script = '''
    tell application "Terminal"
        activate
        do script "pytest"
    end tell
    '''
    subprocess.Popen(["osascript", "-e", script])


def open_finder():
    """Opens a new Finder window."""
    subprocess.Popen(["open", "-a", "Finder"])