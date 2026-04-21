
import tkinter as tk
import threading
import requests
import time

root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.configure(bg="black")
root.geometry("180x38+24+24")

label = tk.Label(root, text="ZERO — Listening", fg="white", bg="black", font=("Helvetica", 12), padx=12)
label.pack(expand=True, fill="both")

dx, dy = 0, 0
def on_press(e):
    global dx, dy
    dx, dy = e.x, e.y

def on_drag(e):
    x = root.winfo_x() + e.x - dx
    y = root.winfo_y() + e.y - dy
    root.geometry(f"+{x}+{y}")

root.bind("<Button-1>", on_press)
root.bind("<B1-Motion>", on_drag)
root.mainloop()
