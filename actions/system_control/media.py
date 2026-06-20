import pyautogui


def play_pause():
    try:
        pyautogui.press("playpause")
        return "Media play/pause toggled."
    except Exception as e:
        return f"Failed: {e}"


def next_track():
    try:
        pyautogui.press("nexttrack")
        return "Skipped to next track."
    except Exception as e:
        return f"Failed: {e}"


def previous_track():
    try:
        pyautogui.press("prevtrack")
        return "Returned to previous track."
    except Exception as e:
        return f"Failed: {e}"


def volume_up():
    try:
        pyautogui.press("volumeup")
        return "Volume increased."
    except Exception as e:
        return f"Failed: {e}"


def volume_down():
    try:
        pyautogui.press("volumedown")
        return "Volume decreased."
    except Exception as e:
        return f"Failed: {e}"


def mute():
    try:
        pyautogui.press("volumemute")
        return "Volume muted/unmuted."
    except Exception as e:
        return f"Failed: {e}"


def handle_media(action, args):

    action = action.lower()

    if action == "play_pause":
        return play_pause()

    elif action == "next_track":
        return next_track()

    elif action == "previous_track":
        return previous_track()

    elif action == "volume_up":
        return volume_up()

    elif action == "volume_down":
        return volume_down()

    elif action == "mute":
        return mute()

    return f"Unknown media action: {action}"