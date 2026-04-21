import subprocess
import pyautogui

def open_terminal():
    subprocess.Popen(["open", "-a", "Terminal"])

def open_vscode():
    subprocess.Popen(["open", "-a", "Visual Studio Code"])

def open_browser():
    subprocess.Popen(["open", "-a", "Safari"])

def switch_window():
    pyautogui.hotkey("command", "tab")

def take_screenshot():
    pyautogui.hotkey("command", "shift", "3")

def lock_screen():
    subprocess.Popen(["osascript", "-e", 'tell application "System Events" to keystroke "q" using {control down, command down}'])

def empty_trash():
    subprocess.Popen(["osascript", "-e", 'tell application "Finder" to empty trash'])

def quit_app():
    pyautogui.hotkey("command", "q")

def run_tests():
    script = 'tell application "Terminal" to activate\ntell application "Terminal" to do script "pytest"'
    subprocess.Popen(["osascript", "-e", script])

def open_finder():
    subprocess.Popen(["open", "-a", "Finder"])
