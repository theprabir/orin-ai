"""
Orin — Dependency Installer
Run this once before starting Orin for the first time.
"""

import subprocess
import sys
import os

# ── packages to install via pip ──────────────────────────
PACKAGES = [
    # Gemini
    "google-genai",

    # Audio
    "sounddevice",
    "soundfile",
    "numpy",

    # Web & Search
    "requests",
    "ddgs",
    "beautifulsoup4",

    # Browser
    "playwright",

    # System control
    "psutil",
    "pyautogui",
    "pygetwindow",
    "pycaw",
    "comtypes",
    "screen-brightness-control",
    "pyperclip",
    "winshell",
    "winapps",

    # Camera & Vision
    "opencv-python",
    "Pillow",

    # Notifications
    "winotify",

    # VAD
    "torch",
    "torchaudio",

    # Wake word
    "openwakeword",

    # STT
    "faster-whisper",

    # Vosk
    "vosk",
]

# ── colors for terminal output ────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

def print_header():
    print(f"""
{CYAN}{BOLD}
╔═══════════════════════════════════════════╗
║         ORIN — Dependency Installer       ║
║              Version 1.0 Nebula           ║
╚═══════════════════════════════════════════╝
{RESET}""")

def install_package(package: str) -> bool:
    print(f"{YELLOW}Installing {package}...{RESET}", end=" ", flush=True)
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package, "--quiet"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"{GREEN}✓{RESET}")
            return True
        else:
            print(f"{RED}✗ Failed{RESET}")
            print(f"  {result.stderr.strip()[:100]}")
            return False
    except Exception as e:
        print(f"{RED}✗ Error: {e}{RESET}")
        return False

def install_playwright_browsers():
    print(f"\n{YELLOW}Installing Playwright browsers (Chrome)...{RESET}")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"{GREEN}✓ Playwright Chromium installed{RESET}")
        else:
            print(f"{RED}✗ Playwright browser install failed{RESET}")
            print(f"  Run manually: playwright install chromium")
    except Exception as e:
        print(f"{RED}✗ Error: {e}{RESET}")

def create_folders():
    """Create required project folders."""
    folders = [
        "config",
        "core",
        "actions/system_control",
        "data",
        "media/camera_photos",
        "media/camera_recordings",
        "media/audio_recordings",
        "media/generated_images",
        "whisper_model",
        "vosk_model",
        "piper_voices",
        "wakeword_model",
    ]
    print(f"\n{YELLOW}Creating project folders...{RESET}")
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    print(f"{GREEN}✓ All folders created{RESET}")

def create_api_keys_template():
    """Create api_keys.json template if it doesn't exist."""
    import json
    path = "config/api_keys.json"
    if not os.path.exists(path):
        template = {
            "gemini_api_key": "YOUR_GEMINI_API_KEY_HERE",
            "location": "YourCityName"
        }
        with open(path, "w") as f:
            json.dump(template, f, indent=4)
        print(f"{GREEN}✓ Created config/api_keys.json template{RESET}")
        print(f"{YELLOW}  → Add your Gemini API key to config/api_keys.json{RESET}")
    else:
        print(f"{GREEN}✓ config/api_keys.json already exists{RESET}")

def main():
    print_header()

    # create folders
    create_folders()

    # install packages
    print(f"\n{CYAN}{BOLD}Installing Python packages...{RESET}\n")
    failed = []
    for package in PACKAGES:
        success = install_package(package)
        if not success:
            failed.append(package)

    # install playwright browsers
    install_playwright_browsers()

    # create config template
    print()
    create_api_keys_template()

    # summary
    print(f"\n{CYAN}{BOLD}{'='*45}{RESET}")
    total   = len(PACKAGES)
    success = total - len(failed)
    print(f"{GREEN}✓ {success}/{total} packages installed successfully{RESET}")

    if failed:
        print(f"{RED}✗ Failed packages ({len(failed)}):{RESET}")
        for p in failed:
            print(f"  - {p}")
        print(f"\n{YELLOW}Try installing failed packages manually:{RESET}")
        print(f"  pip install {' '.join(failed)}")

    print(f"""
{CYAN}{BOLD}Next steps:{RESET}
  1. Add your Gemini API key to {BOLD}config/api_keys.json{RESET}
  2. Set your city name in {BOLD}config/api_keys.json{RESET}
  3. Run Orin: {BOLD}python main.py{RESET}

{GREEN}Get Gemini API key (free): https://aistudio.google.com{RESET}
""")

if __name__ == "__main__":
    main()