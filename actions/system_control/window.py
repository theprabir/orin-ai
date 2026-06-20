import pygetwindow as gw
import pyautogui


def show_desktop():

    try:
        pyautogui.hotkey("win", "d")
        return "Desktop displayed."

    except Exception as e:
        return f"Failed: {e}"


def minimize_all():

    try:
        pyautogui.hotkey("win", "m")
        return "All windows minimized."

    except Exception as e:
        return f"Failed: {e}"


def maximize_active():

    try:

        window = gw.getActiveWindow()

        if not window:
            return "No active window."

        window.maximize()

        return "Window maximized."

    except Exception as e:
        return f"Failed: {e}"


def minimize_active():

    try:

        window = gw.getActiveWindow()

        if not window:
            return "No active window."

        window.minimize()

        return "Window minimized."

    except Exception as e:
        return f"Failed: {e}"


def restore_active():

    try:

        window = gw.getActiveWindow()

        if not window:
            return "No active window."

        window.restore()

        return "Window restored."

    except Exception as e:
        return f"Failed: {e}"


def close_active():

    try:

        window = gw.getActiveWindow()

        if not window:
            return "No active window."

        title = window.title.encode('utf-8', errors='replace').decode('utf-8', errors='replace')

        window.close()

        return f"Closed window: {title}"

    except Exception as e:
        return f"Failed: {e}"


def list_windows():

    try:

        windows = []

        for window in gw.getAllWindows():

            if window.title.strip():

                title = window.title.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                windows.append(title)

        if not windows:
            return "No windows found."

        return "\n".join(
            windows[:50]
        )

    except Exception as e:
        return f"Failed: {e}"


def handle_window(action, args):

    action = action.lower()

    if action == "show_desktop":
        return show_desktop()

    elif action == "minimize_all":
        return minimize_all()

    elif action == "maximize_active":
        return maximize_active()

    elif action == "minimize_active":
        return minimize_active()

    elif action == "restore_active":
        return restore_active()

    elif action == "close_active":
        return close_active()

    elif action == "list_windows":
        return list_windows()

    return f"Unknown window action: {action}"