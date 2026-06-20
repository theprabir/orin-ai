import psutil


CRITICAL_PROCESSES = {
    "explorer.exe",
    "winlogon.exe",
    "csrss.exe",
    "services.exe",
    "lsass.exe",
    "smss.exe",
    "dwm.exe",
    "taskhostw.exe",
    "svchost.exe",
}


def list_processes(limit=25):

    processes = []

    for proc in psutil.process_iter(
        ["pid", "name"]
    ):
        try:
            processes.append(
                f"{proc.info['name']} "
                f"(PID: {proc.info['pid']})"
            )
        except Exception:
            pass

    processes.sort()

    return "\n".join(
        processes[:limit]
    )


def check_process(process_name):

    process_name = process_name.lower()

    for proc in psutil.process_iter(
        ["name"]
    ):
        try:
            if (
                proc.info["name"]
                and
                proc.info["name"].lower()
                == process_name
            ):
                return (
                    f"{process_name} "
                    f"is running."
                )
        except Exception:
            pass

    return (
        f"{process_name} "
        f"is not running."
    )


def kill_process(process_name):

    process_name = process_name.lower()

    if process_name in CRITICAL_PROCESSES:
        return (
            f"Refusing to terminate "
            f"critical process "
            f"{process_name}."
        )

    killed = 0

    for proc in psutil.process_iter(
        ["pid", "name"]
    ):
        try:

            if (
                proc.info["name"]
                and
                proc.info["name"].lower()
                == process_name
            ):
                proc.kill()
                killed += 1

        except Exception:
            pass

    if killed == 0:
        return (
            f"No process named "
            f"{process_name} found."
        )

    return (
        f"Terminated {killed} "
        f"instance(s) of "
        f"{process_name}."
    )


def handle_process(action, args):

    action = action.lower()

    if action == "list_processes":
        return list_processes(
            args.get("limit", 25)
        )

    elif action == "check_process":
        return check_process(
            args.get(
                "process_name",
                ""
            )
        )

    elif action == "kill_process":
        return kill_process(
            args.get(
                "process_name",
                ""
            )
        )

    return (
        f"Unknown process action: "
        f"{action}"
    )