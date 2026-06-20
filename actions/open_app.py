import subprocess
import os

APP_MAP = {
    # browsers
    "chrome":           "chrome",
    "google chrome":    "chrome",
    "firefox":          "firefox",
    "edge":             "msedge",
    "microsoft edge":   "msedge",
    "opera":            "opera",
    "brave":            "brave",

    # communication
    "whatsapp":         "whatsapp",
    "telegram":         "telegram",
    "discord":          "discord",
    "zoom":             "zoom",
    "teams":            "teams",

    # productivity
    "notepad":          "notepad",
    "word":             "winword",
    "excel":            "excel",
    "powerpoint":       "powerpnt",
    "vscode":           "code",
    "visual studio code": "code",

    # media
    "spotify":          "spotify",
    "vlc":              "vlc",

    # system
    "calculator":       "calc",
    "task manager":     "taskmgr",
    "file explorer":    "explorer",
    "explorer":         "explorer",
    "paint":            "mspaint",
    "cmd":              "cmd",
    "terminal":         "wt",       # windows terminal
    "settings":         "ms-settings:",
}

def open_app(parameters: dict) -> str:
    app_name = parameters.get("app_name", "").strip().lower()

    if not app_name:
        return "No app name provided."

    # check app map first
    executable = APP_MAP.get(app_name)

    try:
        if executable:
            # known app — use mapped executable
            if executable.startswith("ms-"):
                # windows settings style URI
                os.startfile(executable)
            else:
                subprocess.Popen(
                    executable,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            return f"Opened {app_name.title()}, Boss."

        else:
            # unknown app — try directly with the name as given
            # this handles apps not in our map
            subprocess.Popen(
                parameters.get("app_name"),
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return f"Opened {parameters.get('app_name')}, Boss."

    except Exception as e:
        return f"Couldn't open {app_name}. Error: {str(e)}"