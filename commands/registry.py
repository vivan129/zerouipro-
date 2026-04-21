from commands import system, browser
from commands import typing as typer

COMMAND_REGISTRY = [
    {"id": "open_terminal", "triggers": ["open terminal", "terminal", "open console"], "risk": "low", "action": system.open_terminal},
    {"id": "open_vscode", "triggers": ["open vscode", "open vs code", "open editor"], "risk": "low", "action": system.open_vscode},
    {"id": "open_browser", "triggers": ["open browser", "open chrome", "open safari"], "risk": "low", "action": system.open_browser},
    {"id": "switch_window", "triggers": ["switch window", "next window", "switch app"], "risk": "low", "action": system.switch_window},
    {"id": "screenshot", "triggers": ["take screenshot", "screenshot", "capture screen"], "risk": "low", "action": system.take_screenshot},
    {"id": "lock_screen", "triggers": ["lock screen", "lock computer"], "risk": "medium", "action": system.lock_screen},
    {"id": "empty_trash", "triggers": ["empty trash", "clear trash"], "risk": "high", "action": system.empty_trash},
    {"id": "quit_app", "triggers": ["quit app", "close app", "quit this"], "risk": "medium", "action": system.quit_app},
    {"id": "new_tab", "triggers": ["new tab", "open tab", "open new tab"], "risk": "low", "action": browser.new_tab},
    {"id": "close_tab", "triggers": ["close tab", "shut tab"], "risk": "low", "action": browser.close_tab},
    {"id": "search_web", "triggers": ["search for", "google", "search web", "look up"], "risk": "low", "action": browser.search_web},
    {"id": "go_back", "triggers": ["go back", "browser back", "previous page"], "risk": "low", "action": browser.go_back},
    {"id": "open_github", "triggers": ["open github", "open pull request", "open pr"], "risk": "low", "action": browser.open_github},
    {"id": "type_text", "triggers": ["type", "write", "dictate"], "risk": "low", "action": typer.type_text},
    {"id": "press_enter", "triggers": ["press enter", "hit enter", "submit"], "risk": "low", "action": typer.press_enter},
    {"id": "copy", "triggers": ["copy", "copy that", "copy this"], "risk": "low", "action": typer.copy},
    {"id": "paste", "triggers": ["paste", "paste that"], "risk": "low", "action": typer.paste},
    {"id": "undo", "triggers": ["undo", "undo that"], "risk": "low", "action": typer.undo},
    {"id": "select_all", "triggers": ["select all"], "risk": "low", "action": typer.select_all},
    {"id": "run_tests", "triggers": ["run tests", "run test", "test this"], "risk": "medium", "action": system.run_tests},
]
