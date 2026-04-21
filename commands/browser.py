import subprocess
import pyautogui

def new_tab():
    pyautogui.hotkey("command", "t")

def close_tab():
    pyautogui.hotkey("command", "w")

def go_back():
    pyautogui.hotkey("command", "[")

def search_web(query=""):
    subprocess.Popen(["open", f"https://www.google.com/search?q={query}"])

def open_github():
    subprocess.Popen(["open", "https://github.com"])
