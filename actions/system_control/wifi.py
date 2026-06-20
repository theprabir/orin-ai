import subprocess


def wifi_status():

    try:

        result = subprocess.run(
            ["netsh", "interface", "show", "interface"],
            capture_output=True,
            text=True
        )

        return result.stdout

    except Exception as e:
        return f"Failed: {e}"


def enable_wifi():

    try:

        subprocess.run(
            [
                "netsh",
                "interface",
                "set",
                "interface",
                "Wi-Fi",
                "enable"
            ]
        )

        return "Wi-Fi enabled."

    except Exception as e:
        return f"Failed: {e}"


def disable_wifi():

    try:

        subprocess.run(
            [
                "netsh",
                "interface",
                "set",
                "interface",
                "Wi-Fi",
                "disable"
            ]
        )

        return "Wi-Fi disabled."

    except Exception as e:
        return f"Failed: {e}"


def available_networks():

    try:

        result = subprocess.run(
            [
                "netsh",
                "wlan",
                "show",
                "networks"
            ],
            capture_output=True,
            text=True
        )

        return result.stdout

    except Exception as e:
        return f"Failed: {e}"


def handle_wifi(action, args):

    action = action.lower()

    if action == "status":
        return wifi_status()

    elif action == "enable":
        return enable_wifi()

    elif action == "disable":
        return disable_wifi()

    elif action == "list":
        return available_networks()

    return f"Unknown wifi action: {action}"