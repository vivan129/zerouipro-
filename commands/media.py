import subprocess
import pyautogui

def spotify_play(query: str = ""):
    if query:
        import urllib.parse
        encoded = urllib.parse.quote(query)
        subprocess.Popen(["open", f"spotify:search:{encoded}"])
    else:
        subprocess.Popen(["open", "-a", "Spotify"])
    _spotify_script("play")

def spotify_pause():
    _spotify_script("pause")

def spotify_next():
    _spotify_script("next track")

def spotify_previous():
    _spotify_script("previous track")

def spotify_play_song(song: str):
    script = f'''
    tell application "Spotify"
        activate
        play track "spotify:search:{song}"
    end tell
    '''
    subprocess.run(["osascript", "-e", script])

def _spotify_script(command: str):
    script = f'''
    tell application "Spotify"
        {command}
    end tell
    '''
    subprocess.run(["osascript", "-e", script])

def volume_up():
    script = '''
    set curVol to output volume of (get volume settings)
    set volume output volume (curVol + 10)
    '''
    subprocess.run(["osascript", "-e", script])

def volume_down():
    script = '''
    set curVol to output volume of (get volume settings)
    set volume output volume (curVol - 10)
    '''
    subprocess.run(["osascript", "-e", script])

def volume_mute():
    subprocess.run(["osascript", "-e", "set volume with output muted"])

def volume_unmute():
    subprocess.run(["osascript", "-e", "set volume without output muted"])

def set_volume(level: int):
    subprocess.run(["osascript", "-e", f"set volume output volume {level}"])

def brightness_up():
    script = '''
    tell application "System Events"
        key code 144
    end tell
    '''
    subprocess.run(["osascript", "-e", script])

def brightness_down():
    script = '''
    tell application "System Events"
        key code 145
    end tell
    '''
    subprocess.run(["osascript", "-e", script])

def set_brightness(level: float):
    """Set brightness 0.0 to 1.0"""
    script = f'''
    tell application "System Events"
        tell appearance preferences
            set properties to {{}}
        end tell
    end tell
    '''
    try:
        subprocess.run(["brightness", str(level)])
    except:
        pass
