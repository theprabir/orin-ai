import ctypes
import subprocess


def turn_monitor_off():

    try:

        HWND_BROADCAST = 0xFFFF
        WM_SYSCOMMAND = 0x0112
        SC_MONITORPOWER = 0xF170

        ctypes.windll.user32.SendMessageW(
            HWND_BROADCAST,
            WM_SYSCOMMAND,
            SC_MONITORPOWER,
            2
        )

        return "Monitor turned off."

    except Exception as e:
        return f"Failed: {e}"


def get_resolution():

    try:

        user32 = ctypes.windll.user32

        width = user32.GetSystemMetrics(0)
        height = user32.GetSystemMetrics(1)

        return f"Resolution: {width}x{height}"

    except Exception as e:
        return f"Failed: {e}"


def rotate_display(angle):

    try:

        angle = int(angle)

        if angle not in [0, 90, 180, 270]:
            return "Angle must be 0, 90, 180 or 270."

        return (
            "Display rotation support "
            "not yet implemented."
        )

    except Exception as e:
        return f"Failed: {e}"


def handle_display(action, args):

    if action == "monitor_off":
        return turn_monitor_off()

    elif action == "resolution":
        return get_resolution()

    elif action == "rotate":
        return rotate_display(
            args.get("angle", 0)
        )

    return f"Unknown display action: {action}"