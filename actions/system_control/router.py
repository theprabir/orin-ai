from actions.system_control.audio import handle_audio
from actions.system_control.battery import handle_battery
from actions.system_control.bluetooth import handle_bluetooth
from actions.system_control.brightness import handle_brightness
from actions.system_control.camera import handle_camera
from actions.system_control.clipboard import handle_clipboard
from actions.system_control.display_control import handle_display
from actions.system_control.media import handle_media
from actions.system_control.microphone import handle_microphone
from actions.system_control.mouse_keyboard import handle_mouse_keyboard
from actions.system_control.network import handle_network
from actions.system_control.power import handle_power
from actions.system_control.printer import handle_printer
from actions.system_control.process import handle_process
from actions.system_control.recycle_bin import handle_recycle_bin
from actions.system_control.system_info import handle_system_info
from actions.system_control.wifi import handle_wifi
from actions.system_control.window import handle_window


ROUTES = {
    "audio": handle_audio,
    "battery": handle_battery,
    "bluetooth": handle_bluetooth,
    "brightness": handle_brightness,
    "camera": handle_camera,
    "clipboard": handle_clipboard,
    "display": handle_display,
    "media": handle_media,
    "microphone": handle_microphone,
    "mouse_keyboard": handle_mouse_keyboard,
    "network": handle_network,
    "power": handle_power,
    "printer": handle_printer,
    "process": handle_process,
    "recycle_bin": handle_recycle_bin,
    "system_info": handle_system_info,
    "wifi": handle_wifi,
    "window": handle_window,
}


def route_system_action(
    category: str,
    action: str,
    args: dict | None = None
):
    """
    Routes system control requests.

    Example:
    route_system_action(
        "brightness",
        "set",
        {"value": 70}
    )
    """

    if args is None:
        args = {}

    category = (
        category
        .strip()
        .lower()
    )

    handler = ROUTES.get(category)

    if not handler:

        return (
            f"Unknown system "
            f"category: {category}"
        )

    try:

        return handler(
            action,
            args
        )

    except Exception as e:

        return (
            f"Error in {category}: "
            f"{e}"
        )


def get_available_categories():

    return sorted(
        ROUTES.keys()
    )


def category_exists(
    category: str
):

    return (
        category.lower()
        in ROUTES
    )