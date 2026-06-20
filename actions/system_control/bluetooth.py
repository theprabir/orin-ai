import subprocess


def bluetooth_status():

    try:

        cmd = [
            "powershell",
            "-Command",
            "(Get-PnpDevice -Class Bluetooth)"
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

        if "OK" in result.stdout:
            return "Bluetooth appears enabled."

        return "Bluetooth appears disabled."

    except Exception as e:
        return (
            f"Failed to get Bluetooth "
            f"status: {e}"
        )


def enable_bluetooth():

    try:

        cmd = [
            "powershell",
            "-Command",
            """
            Get-PnpDevice -Class Bluetooth |
            Enable-PnpDevice -Confirm:$false
            """
        ]

        subprocess.run(cmd)

        return "Bluetooth enabled."

    except Exception as e:
        return (
            f"Failed to enable Bluetooth: "
            f"{e}"
        )


def disable_bluetooth():

    try:

        cmd = [
            "powershell",
            "-Command",
            """
            Get-PnpDevice -Class Bluetooth |
            Disable-PnpDevice -Confirm:$false
            """
        ]

        subprocess.run(cmd)

        return "Bluetooth disabled."

    except Exception as e:
        return (
            f"Failed to disable Bluetooth: "
            f"{e}"
        )


def handle_bluetooth(action, args):

    action = action.lower()

    if action == "status":
        return bluetooth_status()

    elif action == "enable":
        return enable_bluetooth()

    elif action == "disable":
        return disable_bluetooth()

    return (
        f"Unknown Bluetooth action: "
        f"{action}"
    )