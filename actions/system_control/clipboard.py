import pyperclip


def get_clipboard():

    try:
        text = pyperclip.paste()

        if not text:
            return "Clipboard is empty."

        return text

    except Exception as e:
        return f"Failed to read clipboard: {e}"


def set_clipboard(text):

    try:

        pyperclip.copy(str(text))

        return "Clipboard updated."

    except Exception as e:
        return f"Failed to update clipboard: {e}"


def clear_clipboard():

    try:

        pyperclip.copy("")

        return "Clipboard cleared."

    except Exception as e:
        return f"Failed to clear clipboard: {e}"


def handle_clipboard(action, args):

    action = action.lower()

    if action == "get":
        return get_clipboard()

    elif action == "set":
        return set_clipboard(
            args.get("text", "")
        )

    elif action == "clear":
        return clear_clipboard()

    return f"Unknown clipboard action: {action}"