import screen_brightness_control as sbc


def get_brightness():
    try:
        brightness = sbc.get_brightness()[0]
        return f"Current brightness: {brightness}%"

    except Exception as e:
        return f"Failed to get brightness: {e}"


def set_brightness(value):

    try:

        value = max(0, min(100, int(value)))

        sbc.set_brightness(value)

        return f"Brightness set to {value}%"

    except Exception as e:
        return f"Failed to set brightness: {e}"


def increase_brightness(step=10):

    try:

        current = sbc.get_brightness()[0]

        new_value = min(
            100,
            current + int(step)
        )

        sbc.set_brightness(new_value)

        return (
            f"Brightness increased "
            f"to {new_value}%"
        )

    except Exception as e:
        return f"Failed to increase brightness: {e}"


def decrease_brightness(step=10):

    try:

        current = sbc.get_brightness()[0]

        new_value = max(
            0,
            current - int(step)
        )

        sbc.set_brightness(new_value)

        return (
            f"Brightness decreased "
            f"to {new_value}%"
        )

    except Exception as e:
        return f"Failed to decrease brightness: {e}"


def handle_brightness(action, args):

    action = action.lower()

    if action == "get":
        return get_brightness()

    elif action == "set":
        return set_brightness(
            args.get("value", 50)
        )

    elif action == "increase":
        return increase_brightness(
            args.get("step", 10)
        )

    elif action == "decrease":
        return decrease_brightness(
            args.get("step", 10)
        )

    return (
        f"Unknown brightness action: "
        f"{action}"
    )