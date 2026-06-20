import pyautogui


def move_mouse(x, y):

    try:

        pyautogui.moveTo(
            int(x),
            int(y)
        )

        return f"Mouse moved to {x}, {y}"

    except Exception as e:
        return f"Failed: {e}"


def left_click():

    try:

        pyautogui.click()

        return "Left click performed."

    except Exception as e:
        return f"Failed: {e}"


def right_click():

    try:

        pyautogui.rightClick()

        return "Right click performed."

    except Exception as e:
        return f"Failed: {e}"


def double_click():

    try:

        pyautogui.doubleClick()

        return "Double click performed."

    except Exception as e:
        return f"Failed: {e}"


def type_text(text):

    try:

        pyautogui.write(
            str(text),
            interval=0.02
        )

        return "Text typed."

    except Exception as e:
        return f"Failed: {e}"


def press_key(key):

    try:

        pyautogui.press(key)

        return f"Pressed {key}"

    except Exception as e:
        return f"Failed: {e}"


def hotkey(keys):

    try:

        pyautogui.hotkey(*keys)

        return (
            f"Executed hotkey: "
            f"{' + '.join(keys)}"
        )

    except Exception as e:
        return f"Failed: {e}"


def handle_mouse_keyboard(action, args):

    action = action.lower()

    if action == "move":
        return move_mouse(
            args.get("x", 0),
            args.get("y", 0)
        )

    elif action == "left_click":
        return left_click()

    elif action == "right_click":
        return right_click()

    elif action == "double_click":
        return double_click()

    elif action == "type":
        return type_text(
            args.get("text", "")
        )

    elif action == "press":
        return press_key(
            args.get("key", "")
        )

    elif action == "hotkey":
        return hotkey(
            args.get("keys", [])
        )

    return (
        f"Unknown mouse_keyboard "
        f"action: {action}"
    )