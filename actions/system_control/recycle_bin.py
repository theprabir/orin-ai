import winshell


def empty_recycle_bin():

    try:

        winshell.recycle_bin().empty(
            confirm=False,
            show_progress=False,
            sound=True
        )

        return "Recycle bin emptied."

    except Exception as e:
        return f"Failed: {e}"


def recycle_bin_info():

    try:

        count = 0

        for _ in winshell.recycle_bin():
            count += 1

        return (
            f"Recycle bin contains "
            f"{count} item(s)."
        )

    except Exception as e:
        return f"Failed: {e}"


def handle_recycle_bin(
    action,
    args
):

    if action == "empty":
        return empty_recycle_bin()

    elif action == "info":
        return recycle_bin_info()

    return (
        f"Unknown recycle_bin "
        f"action: {action}"
    )