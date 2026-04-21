from commands import system, browser, typing as typer

COMMAND_REGISTRY = [

    # --- SYSTEM ---
    {
        "id": "open_terminal",
        "triggers": ["open terminal", "terminal", "open console"],
        "risk": "low",
        "action": system.open_terminal,
        "description": "Opens the Terminal app",
    },
    {
        "id": "open_vscode",
        "triggers": ["open vscode", "open vs code", "open editor", "open code"],
        "risk": "low",
        "action": system.open_vscode,
        "description": "Opens VS Code",
    },
    {
        "id": "open_browser",
        "triggers": ["open browser", "open chrome", "open safari", "open firefox"],
        "risk": "low",
        "action": system.open_browser,
        "description": "Opens the default browser",
    },
    {
        "id": "switch_window",
        "triggers": ["switch window", "next window", "switch app"],
        "risk": "low",
        "action": system.switch_window,
        "description": "Cycles to the next open window",
    },
    {
        "id": "screenshot",
        "triggers": ["take screenshot", "screenshot", "capture screen"],
        "risk": "low",
        "action": system.take_screenshot,
        "description": "Takes a screenshot",
    },
    {
        "id": "lock_screen",
        "triggers": ["lock screen", "lock computer", "lock mac"],
        "risk": "medium",
        "action": system.lock_screen,
        "description": "Locks the screen",
    },
    {
        "id": "empty_trash",
        "triggers": ["empty trash", "clear trash"],
        "risk": "high",
        "action": system.empty_trash,
        "description": "Empties the trash permanently",
    },
    {
        "id": "quit_app",
        "triggers": ["quit app", "close app", "quit this"],
        "risk": "medium",
        "action": system.quit_app,
        "description": "Quits the frontmost app",
    },

    # --- BROWSER ---
    {
        "id": "new_tab",
        "triggers": ["new tab", "open tab", "open new tab"],
        "risk": "low",
        "action": browser.new_tab,
        "description": "Opens a new browser tab",
    },
    {
        "id": "close_tab",
        "triggers": ["close tab", "shut tab"],
        "risk": "low",
        "action": browser.close_tab,
        "description": "Closes the current browser tab",
    },
    {
        "id": "search_web",
        "triggers": ["search for", "google", "search web", "look up"],
        "risk": "low",
        "action": browser.search_web,
        "description": "Opens a Google search",
    },
    {
        "id": "go_back",
        "triggers": ["go back", "browser back", "previous page"],
        "risk": "low",
        "action": browser.go_back,
        "description": "Browser back button",
    },

    # --- TYPING ---
    {
        "id": "type_text",
        "triggers": ["type", "write", "dictate"],
        "risk": "low",
        "action": typer.type_text,
        "description": "Types whatever follows the trigger word",
    },
    {
        "id": "press_enter",
        "triggers": ["press enter", "hit enter", "submit", "confirm"],
        "risk": "low",
        "action": typer.press_enter,
        "description": "Presses the Enter key",
    },
    {
        "id": "copy",
        "triggers": ["copy", "copy that", "copy this"],
        "risk": "low",
        "action": typer.copy,
        "description": "Presses Cmd+C",
    },
    {
        "id": "paste",
        "triggers": ["paste", "paste that"],
        "risk": "low",
        "action": typer.paste,
        "description": "Presses Cmd+V",
    },
    {
        "id": "undo",
        "triggers": ["undo", "undo that"],
        "risk": "low",
        "action": typer.undo,
        "description": "Presses Cmd+Z",
    },
    {
        "id": "select_all",
        "triggers": ["select all"],
        "risk": "low",
        "action": typer.select_all,
        "description": "Presses Cmd+A",
    },

    # --- DEV MACRO TRIGGERS ---
    {
        "id": "run_tests",
        "triggers": ["run tests", "run test", "test this"],
        "risk": "medium",
        "action": system.run_tests,
        "description": "Runs tests in the terminal",
    },
    {
        "id": "open_github",
        "triggers": ["open github", "open pull request", "open pr"],
        "risk": "low",
        "action": browser.open_github,
        "description": "Opens GitHub in the browser",
    },
]