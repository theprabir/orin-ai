import psutil
import time


def cpu_usage():

    return (
        f"CPU Usage: "
        f"{psutil.cpu_percent(interval=1)}%"
    )


def ram_usage():

    ram = psutil.virtual_memory()

    return (
        f"RAM Usage: "
        f"{ram.percent}% "
        f"({ram.used // (1024**3)}GB/"
        f"{ram.total // (1024**3)}GB)"
    )


def disk_usage():

    disk = psutil.disk_usage("/")

    return (
        f"Disk Usage: "
        f"{disk.percent}% "
        f"({disk.used // (1024**3)}GB/"
        f"{disk.total // (1024**3)}GB)"
    )


def uptime():

    uptime_seconds = (
        time.time()
        - psutil.boot_time()
    )

    hours = int(
        uptime_seconds // 3600
    )

    minutes = int(
        (uptime_seconds % 3600) // 60
    )

    return (
        f"System uptime: "
        f"{hours}h {minutes}m"
    )


def report():

    return "\n".join([
        cpu_usage(),
        ram_usage(),
        disk_usage(),
        uptime()
    ])


def handle_system_info(
    action,
    args
):

    if action == "cpu":
        return cpu_usage()

    elif action == "ram":
        return ram_usage()

    elif action == "disk":
        return disk_usage()

    elif action == "uptime":
        return uptime()

    elif action == "report":
        return report()

    return (
        f"Unknown system_info "
        f"action: {action}"
    )