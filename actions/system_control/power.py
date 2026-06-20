import os
import subprocess


def shutdown():
    try:
        os.system("shutdown /s /t 0")
        return "Shutting down the computer."
    except Exception as e:
        return f"Failed to shutdown: {e}"


def restart():
    try:
        os.system("shutdown /r /t 0")
        return "Restarting the computer."
    except Exception as e:
        return f"Failed to restart: {e}"


def sleep():
    try:
        subprocess.run(
            [
                "rundll32.exe",
                "powrprof.dll,SetSuspendState",
                "0,1,0"
            ]
        )
        return "Putting computer to sleep."
    except Exception as e:
        return f"Failed to sleep: {e}"


def hibernate():
    try:
        subprocess.run(
            ["shutdown", "/h"],
            check=True
        )
        return "Hibernating computer."
    except Exception as e:
        return f"Failed to hibernate: {e}"


def lock():
    try:
        subprocess.run(
            ["rundll32.exe", "user32.dll,LockWorkStation"]
        )
        return "Computer locked."
    except Exception as e:
        return f"Failed to lock computer: {e}"


def logout():
    try:
        subprocess.run(
            ["shutdown", "/l"]
        )
        return "Logging out."
    except Exception as e:
        return f"Failed to logout: {e}"


def cancel_shutdown():
    try:
        subprocess.run(
            ["shutdown", "/a"]
        )
        return "Scheduled shutdown cancelled."
    except Exception as e:
        return f"Failed to cancel shutdown: {e}"


def handle_power(action, args):

    action = action.lower()

    if action == "shutdown":
        return shutdown()

    elif action == "restart":
        return restart()

    elif action == "sleep":
        return sleep()

    elif action == "hibernate":
        return hibernate()

    elif action == "lock":
        return lock()

    elif action == "logout":
        return logout()

    elif action == "cancel_shutdown":
        return cancel_shutdown()

    return f"Unknown power action: {action}"