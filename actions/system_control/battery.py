import psutil


def _battery():

    battery = psutil.sensors_battery()

    if battery is None:
        return None

    return battery


def battery_percentage():

    battery = _battery()

    if not battery:
        return "Battery information unavailable."

    return f"Battery: {battery.percent:.0f}%"


def charging_status():

    battery = _battery()

    if not battery:
        return "Battery information unavailable."

    if battery.power_plugged:
        return "Laptop is charging."

    return "Laptop is running on battery."


def remaining_time():

    battery = _battery()

    if not battery:
        return "Battery information unavailable."

    if battery.power_plugged:
        return "Charging. Remaining time not applicable."

    secs = battery.secsleft

    if secs < 0:
        return "Remaining time unavailable."

    hours = secs // 3600
    minutes = (secs % 3600) // 60

    return (
        f"Estimated battery remaining: "
        f"{hours}h {minutes}m"
    )


def battery_report():

    battery = _battery()

    if not battery:
        return "Battery information unavailable."

    report = []

    report.append(
        f"Battery: {battery.percent:.0f}%"
    )

    report.append(
        "Charging"
        if battery.power_plugged
        else "Discharging"
    )

    if not battery.power_plugged:

        secs = battery.secsleft

        if secs > 0:

            hours = secs // 3600
            minutes = (secs % 3600) // 60

            report.append(
                f"Remaining: {hours}h {minutes}m"
            )

    return " | ".join(report)


def handle_battery(action, args):

    action = action.lower()

    if action == "percentage":
        return battery_percentage()

    elif action == "charging_status":
        return charging_status()

    elif action == "remaining_time":
        return remaining_time()

    elif action == "report":
        return battery_report()

    return f"Unknown battery action: {action}"