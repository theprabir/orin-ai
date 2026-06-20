import threading
import time
from pathlib import Path
from datetime import datetime

import numpy as np
import sounddevice as sd
import soundfile as sf


# ==================================================
# PATHS
# ==================================================

MEDIA_DIR = Path("media")

AUDIO_DIR = (
    MEDIA_DIR
    / "audio_recordings"
)

AUDIO_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# GLOBALS
# ==================================================

_recording = False
_paused = False

_recording_thread = None

_audio_frames = []

_sample_rate = 44100
_channels = 1

_current_file = None


# ==================================================
# HELPERS
# ==================================================

def _timestamp():

    return datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )


def _generate_file_path():

    return AUDIO_DIR / (
        f"recording_{_timestamp()}.wav"
    )


# ==================================================
# DEVICE INFO
# ==================================================

def list_devices():

    try:

        devices = sd.query_devices()

        lines = []

        for i, device in enumerate(devices):

            if device["max_input_channels"] > 0:

                lines.append(
                    f"{i}: "
                    f"{device['name']}"
                )

        if not lines:

            return (
                "No microphone devices found."
            )

        return "\n".join(lines)

    except Exception as e:

        return (
            f"Failed to list devices: {e}"
        )


def default_device():

    try:

        device_id = sd.default.device[0]

        device = sd.query_devices(
            device_id
        )

        return (
            f"Default microphone: "
            f"{device['name']}"
        )

    except Exception as e:

        return (
            f"Failed: {e}"
        )


# ==================================================
# RECORDING CALLBACK
# ==================================================

def _audio_callback(
    indata,
    frames,
    time_info,
    status
):

    global _audio_frames

    if status:
        print(status)

    if not _recording:
        return

    if _paused:
        return

    _audio_frames.append(
        indata.copy()
    )


# ==================================================
# RECORDING LOOP
# ==================================================

def _recording_loop():

    try:

        with sd.InputStream(
            samplerate=_sample_rate,
            channels=_channels,
            callback=_audio_callback
        ):

            while _recording:

                time.sleep(0.1)

    except Exception as e:

        print(
            f"[Microphone] Error: {e}"
        )


# ==================================================
# RECORDING CONTROL
# ==================================================

def start_recording():

    global _recording
    global _paused
    global _audio_frames
    global _recording_thread
    global _current_file

    if _recording:

        return (
            "Audio recording is already active."
        )

    _audio_frames = []

    _current_file = (
        _generate_file_path()
    )

    _recording = True
    _paused = False

    _recording_thread = threading.Thread(
        target=_recording_loop,
        daemon=True
    )

    _recording_thread.start()

    return (
        f"Audio recording started.\n"
        f"Saving to: {_current_file}"
    )


def pause_recording():

    global _paused

    if not _recording:

        return (
            "No active recording."
        )

    if _paused:

        return (
            "Recording already paused."
        )

    _paused = True

    return (
        "Audio recording paused."
    )


def resume_recording():

    global _paused

    if not _recording:

        return (
            "No active recording."
        )

    if not _paused:

        return (
            "Recording is not paused."
        )

    _paused = False

    return (
        "Audio recording resumed."
    )


def stop_recording():

    global _recording
    global _paused

    if not _recording:

        return (
            "No active recording."
        )

    _recording = False
    _paused = False

    if _recording_thread:

        _recording_thread.join(
            timeout=5
        )

    try:

        if not _audio_frames:

            return (
                "Recording stopped but no audio captured."
            )

        audio_data = np.concatenate(
            _audio_frames,
            axis=0
        )

        sf.write(
            str(_current_file),
            audio_data,
            _sample_rate
        )

        return (
            f"Audio saved:\n"
            f"{_current_file}"
        )

    except Exception as e:

        return (
            f"Failed to save audio: {e}"
        )


# ==================================================
# STATUS
# ==================================================

def recording_status():

    if _recording:

        if _paused:

            return (
                "Audio recording paused."
            )

        return (
            "Audio recording in progress."
        )

    return (
        "No active audio recording."
    )


# ==================================================
# MAIN HANDLER
# ==================================================

def handle_microphone(
    action,
    args
):

    action = (
        action.lower()
        .strip()
    )

    if action == "start_recording":

        return start_recording()

    elif action == "pause_recording":

        return pause_recording()

    elif action == "resume_recording":

        return resume_recording()

    elif action == "stop_recording":

        return stop_recording()

    elif action == "status":

        return recording_status()

    elif action == "list_devices":

        return list_devices()

    elif action == "default_device":

        return default_device()

    return (
        f"Unknown microphone action: "
        f"{action}"
    )