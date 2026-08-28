# 🤖 Orin — Personal AI Voice Assistant

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)
![Gemini](https://img.shields.io/badge/Gemini-Live%20API-orange?style=for-the-badge&logo=google)
![Platform](https://img.shields.io/badge/Platform-Windows-lightblue?style=for-the-badge&logo=windows)
![Version](https://img.shields.io/badge/Version-1.0%20Nebula-purple?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A powerful, privacy-focused AI voice assistant powered by Gemini Live API.**
**Talks. Listens. Acts. All in real time.**

</div>

---

## 🌟 What is Orin?

Orin is a fully voice-controlled personal AI assistant built from scratch in Python. Unlike traditional voice assistants, Orin uses **Gemini Live API** for real-time, natural two-way conversation — no robotic delays, no keyword detection, just fluid human-like interaction.

Orin runs on your Windows PC, controls your system, browses the web, manages your files, sets reminders, generates images, and much more — all through natural voice commands.

> *"Wake up Orin. Open Chrome, search for the weather in Mumbai, and remind me to call mom in 10 minutes."*
> — And Orin does all three. Instantly.

---

## ✨ Features

### 🎙️ Voice Interaction
- Real-time voice conversation powered by **Gemini Live API**
- Natural deep male voice (Charon) — not robotic TTS
- Always listening — no wake word needed
- Prints live transcripts of both your speech and Orin's responses

### 🧠 AI Brain
- Powered by **Gemini 2.5 Flash** (free tier)
- Custom personality — loyal, sharp, slightly witty
- Knows current date and time automatically
- Calls you **Boss**

### 💻 PC Control
| Category | Capabilities |
|---|---|
| 🔊 Audio | Volume control, mute/unmute, set exact level |
| 🔋 Battery | Percentage, charging status, remaining time |
| 🔵 Bluetooth | Enable, disable, status check |
| ☀️ Brightness | Get, set, increase, decrease |
| 📋 Clipboard | Copy, paste, clear clipboard |
| 🖥️ Display | Monitor off, resolution info |
| 🎵 Media | Play/pause, next/previous track, volume |
| 🖱️ Mouse & Keyboard | Move, click, type, hotkeys |
| 🌐 Network | Local IP, public IP, internet status |
| ⚡ Power | Shutdown, restart, sleep, hibernate, lock, logout |
| 🖨️ Process | List, check, kill processes |
| 🗑️ Recycle Bin | Empty, check size |
| 📊 System Info | CPU, RAM, disk usage, uptime |
| 📶 WiFi | Enable, disable, list networks |
| 🪟 Window | Minimize, maximize, show desktop, list windows |

### 🌐 Web & Browser
- **Web search** via DuckDuckGo (no API key needed)
- **Browser control** — open URLs, search Google, scroll, click, type, new tabs
- **YouTube** — search and play any video

### 📁 File Management
- List, create, read, write, delete files and folders
- Move, copy, rename files
- Search files by keyword
- Get file info

### 📸 Camera & Media
- **Take photos** — saves and opens automatically
- **Record video** — start, pause, resume, stop
- **Record audio** — via microphone

### ⏰ Notifications & Reminders
- Windows toast notifications
- Set reminders by minutes, hours, specific time, or tomorrow
- List and cancel reminders
- Reminders fire even while Orin is running — speaks reminder aloud

### 🧠 Memory System
- Permanently remembers facts, preferences, and notes about you
- Recalls specific memories on command
- Forgets specific or all memories

### 🎨 Image Generation
- Generate AI images from text descriptions
- Powered by **Pollinations.ai** (completely free, no API key)
- Auto-opens generated image immediately
- Saves to `media/generated_images/`

### 🔍 App Management
- Open any installed application by name
- Close specific apps or all open apps

---

## 📁 Project Structure

```
Orin/
├── main.py                          # Entry point
├── config/
│   ├── api_keys.json                # API keys and location config
│   └── settings.py                  # Config loader
├── core/
│   └── prompt.txt                   # Orin's personality and system prompt
├── actions/
│   ├── open_app.py                  # App launcher
│   ├── close_app.py                 # App closer
│   ├── web_search.py                # DuckDuckGo search
│   ├── weather.py                   # Weather via wttr.in
│   ├── browser_control.py           # Playwright browser control
│   ├── notification.py              # Windows notifications + reminders
│   ├── memory.py                    # Persistent memory system
│   ├── file_manager.py              # File operations
│   ├── youtube.py                   # YouTube player
│   ├── image_generation.py          # AI image generation
│   └── system_control/
│       ├── router.py                # System control router
│       ├── audio.py                 # Volume control
│       ├── battery.py               # Battery info
│       ├── bluetooth.py             # Bluetooth control
│       ├── brightness.py            # Brightness control
│       ├── camera.py                # Camera photos/recording
│       ├── clipboard.py             # Clipboard management
│       ├── display_control.py       # Display/monitor control
│       ├── media.py                 # Media keys
│       ├── microphone.py            # Microphone recording
│       ├── mouse_keyboard.py        # Mouse and keyboard control
│       ├── network.py               # Network info
│       ├── power.py                 # Power management
│       ├── printer.py               # Printer control
│       ├── process.py               # Process management
│       ├── recycle_bin.py           # Recycle bin
│       ├── system_info.py           # System stats
│       ├── wifi.py                  # WiFi control
│       └── window.py                # Window management
├── data/
│   ├── memory.json                  # Persistent memory storage
│   └── reminders.json               # Active reminders
├── media/
│   ├── camera_photos/               # Photos taken by Orin
│   ├── camera_recordings/           # Videos recorded by Orin
│   ├── audio_recordings/            # Audio recordings
│   └── generated_images/            # AI generated images
├── requirements.txt                 # All dependencies
└── install.py                       # Auto installer
```

---

## ⚙️ Setup

### 1. Prerequisites
- Windows 10/11
- Python 3.12+
- Google Chrome installed
- Microphone and speakers

### 2. Clone the repository
```bash
git clone https://github.com/theprabir/orin-ai.git
cd orin
```

### 3. Install dependencies
```bash
python installation.py
```

### 4. Get your Gemini API key (free)
1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Sign in with your Google account
3. Click **Get API Key**
4. Copy your API key

### 5. Configure `config/api_keys.json`
```json
{
    "gemini_api_key": "YOUR_GEMINI_API_KEY_HERE",
    "location": "YourCityName"
}
```

Replace:
- `YOUR_GEMINI_API_KEY_HERE` → your actual Gemini API key
- `YourCityName` → your city for weather (e.g. `"Mumbai"`, `"London"`)

### 6. Run Orin
```bash
python main.py
```

---

## 🗣️ Example Voice Commands

### General
```
"What's today's date?"
"Tell me a joke"
"What can you do?"
```

### Apps
```
"Open Chrome"
"Open Spotify"
"Open Notepad"
"Close Chrome"
"Close all apps"
```

### Web & Browser
```
"Search for latest AI news"
"Open github.com"
"Search Python tutorials on Google"
"Play lo-fi music on YouTube"
"Open YouTube"
```

### System Control
```
"Mute the volume"
"Set volume to 60 percent"
"What's my battery percentage?"
"Lock the screen"
"Shutdown the computer"
"Turn off the monitor"
"What's my CPU usage?"
"Show desktop"
"Minimize all windows"
```

### Weather
```
"What's the weather?"
"Weather in Tokyo"
"Is it raining in Mumbai?"
```

### Camera & Media
```
"Take a photo"
"Start recording"
"Stop recording"
"Record audio"
```

### Files
```
"List files on my desktop"
"Create a file called notes.txt on desktop"
"Read the file at C:/Users/me/notes.txt"
"Search for resume in my documents"
```

### Memory
```
"Remember that I prefer dark mode"
"Remember my phone number is 9876543210"
"What do you remember about me?"
"Forget everything about phone number"
```

### Reminders
```
"Remind me to drink water in 10 minutes"
"Set a reminder at 5 PM to call mom"
"Remind me tomorrow at 9 AM to exercise"
"Show my reminders"
"Cancel all reminders"
```

### Image Generation
```
"Generate an image of a futuristic city at night"
"Create a picture of a dragon flying over mountains"
"Draw a cute robot in a garden"
```

### Notifications
```
"Show a notification saying meeting in 5 minutes"
"Send me a warning notification"
```

---

## 🔑 API Keys & Services Used

| Service | Purpose | Cost |
|---|---|---|
| [Gemini Live API](https://aistudio.google.com) | AI brain + voice | Free tier (1500 req/day) |
| [wttr.in](https://wttr.in) | Weather data | Completely free |
| [DuckDuckGo Search](https://duckduckgo.com) | Web search | Completely free |
| [Pollinations.ai](https://pollinations.ai) | Image generation | Completely free |
| [ipapi.co](https://ipapi.co) | Location detection | Completely free |

**No hidden charges. No credit card required.**

---

## 📦 Dependencies

See `requirements.txt` for full list. Install with:
```bash
python install.py
```

---

## 🔒 Privacy

- Your **voice audio** is sent to Google's Gemini API for processing
- All other data (files, memory, preferences, photos) stays **100% local**
- No data is sold or shared with third parties
- API keys are stored locally in `config/api_keys.json` — never committed to git

---

## ⚠️ Important Notes

- Orin requires an active internet connection for Gemini API
- Some system control features require running as Administrator
- Bluetooth control requires elevated permissions on Windows
- Chrome must be installed for browser control features
- Camera features require a working webcam

---

## 🗺️ Roadmap

### v2.0 — Phantom
- 🖥️ Beautiful PyQt6 UI with JARVIS-style visualizer
- 👤 Face recognition security lock
- 📧 Email reading and sending
- 📅 Google Calendar integration
- 🧾 PDF and document summarizer
- 💬 Persistent conversation history

### v3.0 — Spectre
- 🌍 Multi-language support
- 🎭 Emotion detection from voice
- 🏠 Smart home integration
- 🤖 Custom skill builder
- 📱 Mobile companion app

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs via Issues
- Suggest features via Discussions
- Submit pull requests

---

## 📄 License

MIT License — free to use, modify and distribute.

---

## 👨‍💻 Author

Built with ❤️ by **Prabir kumar Das**

> *"I didn't want just another voice assistant. I wanted my own."*

---

<div align="center">

⭐ **Star this repo if Orin impressed you!** ⭐

</div>
