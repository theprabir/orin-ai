import cv2
import threading
import time
from pathlib import Path
from datetime import datetime


# ==================================================
# PATHS
# ==================================================

MEDIA_DIR = Path("media")

PHOTO_DIR = (
    MEDIA_DIR
    / "camera_photos"
)

VIDEO_DIR = (
    MEDIA_DIR
    / "camera_recordings"
)

PHOTO_DIR.mkdir(
    parents=True,
    exist_ok=True
)

VIDEO_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# GLOBALS
# ==================================================

_recording = False
_paused = False

_recording_thread = None

_video_writer = None
_capture = None

_current_video_path = None


# ==================================================
# HELPERS
# ==================================================

def _timestamp():

    return datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )


def _generate_photo_path():

    return PHOTO_DIR / (
        f"photo_{_timestamp()}.jpg"
    )


def _generate_video_path():

    return VIDEO_DIR / (
        f"recording_{_timestamp()}.mp4"
    )


# ==================================================
# CAMERA INFO
# ==================================================

def camera_info():

    available = []

    for index in range(10):

        cap = cv2.VideoCapture(index)

        if cap.isOpened():
            available.append(index)
            cap.release()

    if not available:

        return (
            "No camera devices found."
        )

    return (
        f"Available cameras: "
        f"{available}"
    )


# ==================================================
# PHOTO CAPTURE
# ==================================================

def take_photo(filename=None):

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        return "Failed to open camera."

    success, frame = cap.read()
    cap.release()

    if not success:
        return "Failed to capture image."

    if filename:
        path = PHOTO_DIR / filename
        if not str(path).lower().endswith(".jpg"):
            path = path.with_suffix(".jpg")
    else:
        path = _generate_photo_path()

    cv2.imwrite(str(path), frame)

    # auto open the photo immediately after saving
    import os
    os.startfile(str(path))

    return f"Photo saved and opened: {path}"


# ==================================================
# RECORDING LOOP
# ==================================================

def _recording_loop():

    global _recording
    global _paused
    global _capture
    global _video_writer

    fps = 30

    while _recording:

        if _paused:

            time.sleep(0.1)
            continue

        success, frame = _capture.read()

        if not success:

            time.sleep(0.05)
            continue

        _video_writer.write(frame)

        time.sleep(
            1 / fps
        )

    try:

        if _video_writer:
            _video_writer.release()

        if _capture:
            _capture.release()

    except Exception:
        pass


# ==================================================
# VIDEO RECORDING
# ==================================================

def start_recording():

    global _recording
    global _paused
    global _capture
    global _video_writer
    global _recording_thread
    global _current_video_path

    if _recording:

        return (
            "Camera recording is already active."
        )

    _capture = cv2.VideoCapture(0)

    if not _capture.isOpened():

        return (
            "Failed to open camera."
        )

    width = int(
        _capture.get(
            cv2.CAP_PROP_FRAME_WIDTH
        )
    )

    height = int(
        _capture.get(
            cv2.CAP_PROP_FRAME_HEIGHT
        )
    )

    fps = 30

    _current_video_path = (
        _generate_video_path()
    )

    fourcc = cv2.VideoWriter_fourcc(
        *"mp4v"
    )

    _video_writer = cv2.VideoWriter(
        str(_current_video_path),
        fourcc,
        fps,
        (width, height)
    )

    _recording = True
    _paused = False

    _recording_thread = threading.Thread(
        target=_recording_loop,
        daemon=True
    )

    _recording_thread.start()

    return (
        f"Recording started.\n"
        f"Saving to: "
        f"{_current_video_path}"
    )


def pause_recording():

    global _paused

    if not _recording:

        return (
            "No active recording."
        )

    if _paused:

        return (
            "Recording is already paused."
        )

    _paused = True

    return (
        "Recording paused."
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
        "Recording resumed."
    )


def stop_recording():

    global _recording
    global _paused
    global _recording_thread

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

    return (
        f"Recording saved:\n"
        f"{_current_video_path}"
    )


# ==================================================
# STATUS
# ==================================================

def recording_status():

    if _recording:

        if _paused:
            return (
                "Recording paused."
            )

        return (
            "Recording in progress."
        )

    return (
        "No active recording."
    )


# ==================================================
# MAIN HANDLER
# ==================================================

def handle_camera(
    action,
    args
):

    action = (
        action.lower()
        .strip()
    )

    if action == "take_photo":

        return take_photo(
            args.get(
                "filename"
            )
        )

    elif action == "start_recording":

        return start_recording()

    elif action == "pause_recording":

        return pause_recording()

    elif action == "resume_recording":

        return resume_recording()

    elif action == "stop_recording":

        return stop_recording()

    elif action == "status":

        return recording_status()

    elif action == "camera_info":

        return camera_info()

    return (
        f"Unknown camera action: "
        f"{action}"
    )