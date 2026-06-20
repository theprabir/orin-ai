import threading
import time
from pathlib import Path
from datetime import datetime

import cv2
import dxcam
import mss
import numpy as np


# ==========================================================
# Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_DIR = Path("media")

SCREENSHOTS_DIR = MEDIA_DIR / "screenshots"
RECORDINGS_DIR = MEDIA_DIR / "screen_recordings"

SCREENSHOTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

RECORDINGS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================================
# Global State
# ==========================================================

_recording = False
_paused = False

_recording_thread = None
_video_writer = None
_output_path = None
_camera = None

_state_lock = threading.Lock()


# ==========================================================
# Screenshot
# ==========================================================

def take_screenshot():

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filepath = SCREENSHOTS_DIR / f"screenshot_{timestamp}.png"

    with mss.mss() as sct:
        monitor = sct.monitors[1]
        img = np.array(sct.grab(monitor))

    cv2.imwrite(str(filepath), img)

    return f"Screenshot saved: {filepath}"


# ==========================================================
# Recording Worker
# ==========================================================

def _record_screen():

    global _recording
    global _paused
    global _video_writer
    global _camera

    fps = 30

    try:

        frame = _camera.get_latest_frame()

        while frame is None:
            time.sleep(0.1)
            frame = _camera.get_latest_frame()

        height, width, _ = frame.shape

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        _video_writer = cv2.VideoWriter(
            str(_output_path),
            fourcc,
            fps,
            (width, height)
        )

        while _recording:

            if _paused:
                time.sleep(0.1)
                continue

            frame = _camera.get_latest_frame()

            if frame is None:
                continue

            frame = cv2.cvtColor(
                frame,
                cv2.COLOR_RGB2BGR
            )

            _video_writer.write(frame)

            time.sleep(1 / fps)

    except Exception as e:
        print(f"[ScreenCapture] Recording error: {e}")

    finally:

        if _video_writer:
            _video_writer.release()
            _video_writer = None

        if _camera:
            _camera.stop()


# ==========================================================
# Start Recording
# ==========================================================

def start_recording():

    global _recording
    global _paused
    global _recording_thread
    global _output_path
    global _camera

    with _state_lock:

        if _recording:
            return "Screen recording is already running."

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        _output_path = (
            RECORDINGS_DIR /
            f"recording_{timestamp}.mp4"
        )

        _camera = dxcam.create(
            output_idx=0,
            output_color="RGB"
        )

        _camera.start(
            target_fps=30,
            video_mode=True
        )

        _recording = True
        _paused = False

        _recording_thread = threading.Thread(
            target=_record_screen,
            daemon=True
        )

        _recording_thread.start()

    return "Screen recording started."


# ==========================================================
# Pause Recording
# ==========================================================

def pause_recording():

    global _recording
    global _paused

    with _state_lock:

        if not _recording:
            return "No active recording found."

        if _paused:
            return "Recording is already paused."

        _paused = True

    return "Screen recording paused."


# ==========================================================
# Resume Recording
# ==========================================================

def resume_recording():

    global _recording
    global _paused

    with _state_lock:

        if not _recording:
            return "No active recording found."

        if not _paused:
            return "Recording is not paused."

        _paused = False

    return "Screen recording resumed."


# ==========================================================
# Stop Recording
# ==========================================================

def stop_recording():

    global _recording
    global _paused
    global _recording_thread
    global _output_path

    with _state_lock:

        if not _recording:
            return "No active recording found."

        _recording = False
        _paused = False

    if _recording_thread:
        _recording_thread.join(timeout=10)

    saved_file = _output_path

    _recording_thread = None
    _output_path = None

    return f"Recording saved: {saved_file}"


# ==========================================================
# Tool Entry Point
# ==========================================================

def screen_capture(args):

    action = str(
        args.get("action", "")
    ).strip().lower()

    if action == "screenshot":
        return take_screenshot()

    elif action == "start_recording":
        return start_recording()

    elif action == "pause_recording":
        return pause_recording()

    elif action == "resume_recording":
        return resume_recording()

    elif action == "stop_recording":
        return stop_recording()

    return f"Unknown screen_capture action: {action}"