import os
import win32api
import win32print


# ==================================================
# PRINTER INFO
# ==================================================

def list_printers():

    try:

        printers = []

        for printer in win32print.EnumPrinters(
            win32print.PRINTER_ENUM_LOCAL |
            win32print.PRINTER_ENUM_CONNECTIONS
        ):
            printers.append(printer[2])

        if not printers:
            return "No printers found."

        return "\n".join(printers)

    except Exception as e:

        return f"Failed to list printers: {e}"


def default_printer():

    try:

        printer = (
            win32print.GetDefaultPrinter()
        )

        return (
            f"Default printer: "
            f"{printer}"
        )

    except Exception as e:

        return (
            f"Failed to get default printer: "
            f"{e}"
        )


def printer_status():

    try:

        printer_name = (
            win32print.GetDefaultPrinter()
        )

        handle = win32print.OpenPrinter(
            printer_name
        )

        info = (
            win32print.GetPrinter(
                handle,
                2
            )
        )

        win32print.ClosePrinter(
            handle
        )

        status = info["Status"]

        return (
            f"Printer: {printer_name}\n"
            f"Status Code: {status}"
        )

    except Exception as e:

        return (
            f"Failed to get printer status: "
            f"{e}"
        )


# ==================================================
# PRINT FILE
# ==================================================

def print_file(file_path):

    try:

        if not os.path.exists(
            file_path
        ):
            return (
                "File not found."
            )

        win32api.ShellExecute(
            0,
            "print",
            file_path,
            None,
            ".",
            0
        )

        return (
            f"Print job sent:\n"
            f"{file_path}"
        )

    except Exception as e:

        return (
            f"Failed to print file: "
            f"{e}"
        )


# ==================================================
# PRINT QUEUE
# ==================================================

def list_jobs():

    try:

        printer_name = (
            win32print.GetDefaultPrinter()
        )

        handle = win32print.OpenPrinter(
            printer_name
        )

        jobs = (
            win32print.EnumJobs(
                handle,
                0,
                999,
                1
            )
        )

        win32print.ClosePrinter(
            handle
        )

        if not jobs:

            return (
                "No print jobs."
            )

        lines = []

        for job in jobs:

            lines.append(
                f"ID: {job['JobId']} | "
                f"Document: "
                f"{job['pDocument']}"
            )

        return "\n".join(lines)

    except Exception as e:

        return (
            f"Failed to get jobs: "
            f"{e}"
        )


def clear_queue():

    try:

        printer_name = (
            win32print.GetDefaultPrinter()
        )

        handle = win32print.OpenPrinter(
            printer_name
        )

        jobs = (
            win32print.EnumJobs(
                handle,
                0,
                999,
                1
            )
        )

        count = 0

        for job in jobs:

            try:

                win32print.SetJob(
                    handle,
                    job["JobId"],
                    0,
                    None,
                    win32print.JOB_CONTROL_DELETE
                )

                count += 1

            except Exception:
                pass

        win32print.ClosePrinter(
            handle
        )

        return (
            f"Removed {count} "
            f"print job(s)."
        )

    except Exception as e:

        return (
            f"Failed to clear queue: "
            f"{e}"
        )


# ==================================================
# MAIN HANDLER
# ==================================================

def handle_printer(
    action,
    args
):

    action = (
        action.lower()
        .strip()
    )

    if action == "list_printers":

        return list_printers()

    elif action == "default_printer":

        return default_printer()

    elif action == "printer_status":

        return printer_status()

    elif action == "print_file":

        return print_file(
            args.get(
                "file_path",
                ""
            )
        )

    elif action == "list_jobs":

        return list_jobs()

    elif action == "clear_queue":

        return clear_queue()

    return (
        f"Unknown printer action: "
        f"{action}"
    )