import json
import threading
import time
from pathlib import Path
from datetime import datetime, timedelta

from winotify import Notification


# ==================================================
# CONFIG
# ==================================================

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

REMINDERS_FILE = DATA_DIR / "reminders.json"

if not REMINDERS_FILE.exists():
    REMINDERS_FILE.write_text("[]", encoding="utf-8")


# ==================================================
# GLOBALS
# ==================================================

_voice_callback = None

_scheduler_started = False

_lock = threading.Lock()


# ==================================================
# VOICE CALLBACK
# ==================================================

def register_voice_callback(callback):
    """
    Example:

    register_voice_callback(
        orin.speak
    )
    """
    global _voice_callback

    _voice_callback = callback


def _speak(message):

    try:

        if _voice_callback:
            _voice_callback(message)

    except Exception as e:

        print(
            f"[Notification] "
            f"Voice callback failed: {e}"
        )


# ==================================================
# STORAGE
# ==================================================

def _load_reminders():

    try:

        with open(
            REMINDERS_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception:

        return []


def _save_reminders(reminders):

    with open(
        REMINDERS_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            reminders,
            f,
            indent=4
        )


# ==================================================
# NOTIFICATIONS
# ==================================================

def _toast(title, message):

    try:

        toast = Notification(
            app_id="Orin",
            title=str(title),
            msg=str(message)
        )

        toast.show()

        return True

    except Exception as e:

        print(
            f"[Notification] "
            f"Toast failed: {e}"
        )

        return False


def show(title, message):

    _toast(title, message)

    return (
        f"Notification shown: "
        f"{title}"
    )


def success(message):

    return show(
        "Success",
        message
    )


def warning(message):

    return show(
        "Warning",
        message
    )


def error(message):

    return show(
        "Error",
        message
    )


# ==================================================
# REMINDER HELPERS
# ==================================================

def _next_id():

    reminders = _load_reminders()

    if not reminders:
        return 1

    return (
        max(
            r["id"]
            for r in reminders
        )
        + 1
    )


def _create_reminder(
    message,
    trigger_time
):

    with _lock:

        reminders = _load_reminders()

        reminder = {
            "id": _next_id(),
            "message": message,
            "trigger_time": trigger_time.isoformat(),
            "triggered": False
        }

        reminders.append(reminder)

        _save_reminders(reminders)

    return reminder


# ==================================================
# SCHEDULE REMINDERS
# ==================================================

def remind_in_minutes(
    message,
    minutes
):

    trigger = (
        datetime.now()
        + timedelta(
            minutes=int(minutes)
        )
    )

    reminder = _create_reminder(
        message,
        trigger
    )

    return (
        f"Reminder #{reminder['id']} "
        f"scheduled in "
        f"{minutes} minute(s)."
    )


def remind_in_hours(
    message,
    hours
):

    trigger = (
        datetime.now()
        + timedelta(
            hours=int(hours)
        )
    )

    reminder = _create_reminder(
        message,
        trigger
    )

    return (
        f"Reminder #{reminder['id']} "
        f"scheduled in "
        f"{hours} hour(s)."
    )


def remind_at_time(
    message,
    hour,
    minute
):

    now = datetime.now()

    trigger = now.replace(
        hour=int(hour),
        minute=int(minute),
        second=0,
        microsecond=0
    )

    if trigger <= now:

        trigger += timedelta(
            days=1
        )

    reminder = _create_reminder(
        message,
        trigger
    )

    return (
        f"Reminder #{reminder['id']} "
        f"scheduled for "
        f"{trigger.strftime('%H:%M')}."
    )


def remind_tomorrow(
    message,
    hour,
    minute
):

    trigger = (
        datetime.now()
        + timedelta(days=1)
    )

    trigger = trigger.replace(
        hour=int(hour),
        minute=int(minute),
        second=0,
        microsecond=0
    )

    reminder = _create_reminder(
        message,
        trigger
    )

    return (
        f"Reminder #{reminder['id']} "
        f"scheduled for tomorrow "
        f"at {hour}:{minute}."
    )


# ==================================================
# REMINDER MANAGEMENT
# ==================================================

def list_reminders():

    reminders = _load_reminders()

    active = [
        r
        for r in reminders
        if not r["triggered"]
    ]

    if not active:
        return (
            "No active reminders."
        )

    lines = []

    for r in active:

        lines.append(
            f"#{r['id']} | "
            f"{r['message']} | "
            f"{r['trigger_time']}"
        )

    return "\n".join(lines)


def cancel_reminder(reminder_id):

    reminder_id = int(reminder_id)

    reminders = _load_reminders()

    new_reminders = [
        r
        for r in reminders
        if r["id"] != reminder_id
    ]

    if len(new_reminders) == len(reminders):

        return (
            f"Reminder #{reminder_id} "
            f"not found."
        )

    _save_reminders(
        new_reminders
    )

    return (
        f"Reminder #{reminder_id} "
        f"cancelled."
    )


def cancel_all():

    reminders = _load_reminders()

    reminders = [
        r
        for r in reminders
        if r["triggered"]
    ]

    _save_reminders(reminders)

    return (
        "All active reminders "
        "cancelled."
    )


# ==================================================
# SCHEDULER
# ==================================================

def _scheduler_loop():

    while True:

        try:

            reminders = (
                _load_reminders()
            )

            changed = False

            now = (
                datetime.now()
            )

            for reminder in reminders:

                if reminder.get(
                    "triggered",
                    False
                ):
                    continue

                trigger_time = (
                    datetime.fromisoformat(
                        reminder[
                            "trigger_time"
                        ]
                    )
                )

                if now >= trigger_time:

                    message = (
                        reminder[
                            "message"
                        ]
                    )

                    _toast(
                        "Orin Reminder",
                        message
                    )

                    _speak(
                        f"Boss, reminder. "
                        f"{message}"
                    )

                    reminder[
                        "triggered"
                    ] = True

                    changed = True

            if changed:

                _save_reminders(
                    reminders
                )

        except Exception as e:

            print(
                "[Notification] "
                f"Scheduler error: {e}"
            )

        time.sleep(5)


def start_scheduler():

    global _scheduler_started

    if _scheduler_started:
        return

    thread = threading.Thread(
        target=_scheduler_loop,
        daemon=True
    )

    thread.start()

    _scheduler_started = True


# ==================================================
# MAIN HANDLER
# ==================================================

def handle_notification(
    action,
    args
):

    action = (
        action.lower()
        .strip()
    )

    if action == "show":

        return show(
            args.get(
                "title",
                "Orin"
            ),
            args.get(
                "message",
                ""
            )
        )

    elif action == "success":

        return success(
            args.get(
                "message",
                ""
            )
        )

    elif action == "warning":

        return warning(
            args.get(
                "message",
                ""
            )
        )

    elif action == "error":

        return error(
            args.get(
                "message",
                ""
            )
        )

    elif action == "in_minutes":

        return remind_in_minutes(
            args.get(
                "message",
                ""
            ),
            args.get(
                "minutes",
                1
            )
        )

    elif action == "in_hours":

        return remind_in_hours(
            args.get(
                "message",
                ""
            ),
            args.get(
                "hours",
                1
            )
        )

    elif action == "at_time":

        return remind_at_time(
            args.get(
                "message",
                ""
            ),
            args.get(
                "hour"
            ),
            args.get(
                "minute"
            )
        )

    elif action == "tomorrow":

        return remind_tomorrow(
            args.get(
                "message",
                ""
            ),
            args.get(
                "hour"
            ),
            args.get(
                "minute"
            )
        )

    elif action == "list_reminders":

        return list_reminders()

    elif action == "cancel_reminder":

        return cancel_reminder(
            args.get("id")
        )

    elif action == "cancel_all":

        return cancel_all()

    return (
        f"Unknown notification "
        f"action: {action}"
    )


# ==================================================
# AUTO START
# ==================================================

start_scheduler()