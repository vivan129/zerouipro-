import pyautogui
import time

def type_text(text=""):
    time.sleep(0.1)
    pyautogui.typewrite(text, interval=0.05)

def press_enter():
    pyautogui.press("enter")

def copy():
    pyautogui.hotkey("command", "c")

def paste():
    pyautogui.hotkey("command", "v")

def undo():
    pyautogui.hotkey("command", "z")

def select_all():
    pyautogui.hotkey("command", "a")
