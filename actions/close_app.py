import subprocess
import psutil

# app name → process name mapping
PROCESS_MAP = {
    "chrome":               "chrome.exe",
    "google chrome":        "chrome.exe",
    "firefox":              "firefox.exe",
    "edge":                 "msedge.exe",
    "microsoft edge":       "msedge.exe",
    "opera":                "opera.exe",
    "brave":                "brave.exe",
    "notepad":              "notepad.exe",
    "word":                 "winword.exe",
    "excel":                "excel.exe",
    "powerpoint":           "powerpnt.exe",
    "vscode":               "code.exe",
    "visual studio code":   "code.exe",
    "spotify":              "spotify.exe",
    "vlc":                  "vlc.exe",
    "discord":              "discord.exe",
    "telegram":             "telegram.exe",
    "whatsapp":             "whatsapp.exe",
    "zoom":                 "zoom.exe",
    "teams":                "teams.exe",
    "calculator":           "calculatorapp.exe",
    "paint":                "mspaint.exe",
    "task manager":         "taskmgr.exe",
    "cmd":                  "cmd.exe",
    "terminal":             "windowsterminal.exe",
}

# these system processes should never be force-closed
PROTECTED = {
    "explorer.exe", "svchost.exe", "system", "registry",
    "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
    "lsass.exe", "winlogon.exe"
}

def close_app(parameters: dict) -> str:
    app_name = parameters.get("app_name", "").strip().lower()
    close_all = parameters.get("close_all", False)

    # ── close ALL open apps ───────────────────────────────
    if close_all:
        closed = []
        failed = []

        for proc in psutil.process_iter(["name", "pid"]):
            try:
                pname = proc.info["name"].lower()
                if pname in PROTECTED:
                    continue
                # skip background system processes with no window
                if proc.info["name"].lower() in [p.lower() for p in PROTECTED]:
                    continue
                proc.terminate()
                closed.append(proc.info["name"])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        if closed:
            return f"Closed {len(closed)} applications, Boss."
        return "No applications to close."

    # ── close SPECIFIC app ────────────────────────────────
    if not app_name:
        return "Please specify which app to close."

    # get process name from map
    process_name = PROCESS_MAP.get(app_name)

    if not process_name:
        # not in map — try using the name directly
        process_name = app_name if app_name.endswith(".exe") else app_name + ".exe"

    closed_count = 0
    for proc in psutil.process_iter(["name", "pid"]):
        try:
            if proc.info["name"].lower() == process_name.lower():
                proc.terminate()
                closed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    if closed_count > 0:
        return f"Closed {app_name.title()}, Boss."
    else:
        return f"Couldn't find {app_name.title()} running."