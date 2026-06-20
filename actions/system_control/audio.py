from pycaw.pycaw import AudioUtilities


def _get_volume_interface():
    devices = AudioUtilities.GetSpeakers()
    return devices.EndpointVolume


def get_volume():

    volume = _get_volume_interface()

    level = volume.GetMasterVolumeLevelScalar()

    return f"Current volume: {int(level * 100)}%"


def set_volume(percent):

    percent = max(0, min(100, int(percent)))

    volume = _get_volume_interface()

    volume.SetMasterVolumeLevelScalar(
        percent / 100,
        None
    )

    return f"Volume set to {percent}%"


def increase_volume(step=10):

    volume = _get_volume_interface()

    current = volume.GetMasterVolumeLevelScalar()

    new_level = min(
        1.0,
        current + (step / 100)
    )

    volume.SetMasterVolumeLevelScalar(
        new_level,
        None
    )

    return f"Volume increased to {int(new_level * 100)}%"


def decrease_volume(step=10):

    volume = _get_volume_interface()

    current = volume.GetMasterVolumeLevelScalar()

    new_level = max(
        0.0,
        current - (step / 100)
    )

    volume.SetMasterVolumeLevelScalar(
        new_level,
        None
    )

    return f"Volume decreased to {int(new_level * 100)}%"


def mute():

    volume = _get_volume_interface()

    volume.SetMute(1, None)

    return "System muted."


def unmute():

    volume = _get_volume_interface()

    volume.SetMute(0, None)

    return "System unmuted."


def toggle_mute():

    volume = _get_volume_interface()

    current = volume.GetMute()

    volume.SetMute(
        0 if current else 1,
        None
    )

    return (
        "System unmuted."
        if current
        else "System muted."
    )


def handle_audio(action, args):

    action = action.lower()

    if action == "get_volume":
        return get_volume()

    elif action == "set_volume":
        return set_volume(
            args.get("value", 50)
        )

    elif action == "increase_volume":
        return increase_volume(
            args.get("step", 10)
        )

    elif action == "decrease_volume":
        return decrease_volume(
            args.get("step", 10)
        )

    elif action == "mute":
        return mute()

    elif action == "unmute":
        return unmute()

    elif action == "toggle_mute":
        return toggle_mute()

    return f"Unknown audio action: {action}"