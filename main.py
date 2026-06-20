import asyncio
import re
import threading
import traceback
import json
from pathlib import Path

import sounddevice as sd
from google import genai
from google.genai import types

# ── paths ────────────────────────────────────────────────
BASE_DIR        = Path(__file__).resolve().parent
API_CONFIG_PATH = BASE_DIR / "config" / "api_keys.json"
PROMPT_PATH     = BASE_DIR / "core" / "prompt.txt"

# ── audio settings ───────────────────────────────────────
LIVE_MODEL          = "models/gemini-2.5-flash-native-audio-preview-12-2025"
CHANNELS            = 1
SEND_SAMPLE_RATE    = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE          = 1024

# ── helpers ──────────────────────────────────────────────
def _get_api_key() -> str:
    with open(API_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["gemini_api_key"]

def _load_system_prompt() -> str:
    try:
        return PROMPT_PATH.read_text(encoding="utf-8")
    except Exception:
        return "You are Orin, a personal AI assistant. Be concise and direct."

_CTRL_RE = re.compile(r"<ctrl\d+>", re.IGNORECASE)

def _clean_transcript(text: str) -> str:
    text = _CTRL_RE.sub("", text)
    text = re.sub(r"[\x00-\x08\x0b-\x1f]", "", text)
    return text.strip()

# ── tool declarations ─────────────────────────────────────
TOOL_DECLARATIONS = [
    {
        "name": "open_app",
        "description": (
            "Opens any application, software, or website on the computer. "
            "Use this whenever Boss asks to open, launch, or start any app or program. "
            "Always call this tool — never just say you opened it."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {
                    "type": "STRING",
                    "description": "Name of the application to open e.g. 'Chrome', 'Spotify', 'Notepad'"
                }
            },
            "required": ["app_name"]
        }
    },

    {
        "name": "web_search",
        "description": (
            "Searches the web for any information, news, facts, or questions. "
            "Use this whenever Boss asks about anything that requires current information. "
            "Always call this tool — never answer from memory alone."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {
                    "type": "STRING",
                    "description": "The search query e.g. 'latest iPhone price' or 'who is Elon Musk'"
                }
            },
            "required": ["query"]
        }
    },

    {
        "name": "close_app",
        "description": (
            "Closes any running application or all open apps. "
            "Use when Boss says close, quit, exit, or kill an app. "
            "Set close_all to true when Boss says 'close everything' or 'close all apps'."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {
                    "type": "STRING",
                    "description": "Name of the app to close e.g. 'Chrome', 'Notepad'. Leave empty if closing all."
                },
                "close_all": {
                    "type": "BOOLEAN",
                    "description": "Set to true to close all running applications at once."
                }
            },
            "required": []
        }
    },

    {
        "name": "weather_report",
        "description": (
            "Gets current weather. If Boss mentions a city, get weather for that city. "
            "If no city is mentioned, get weather for Boss's current location automatically."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "city": {
                    "type": "STRING",
                    "description": "City name e.g. 'Mumbai', 'London'. Leave empty to use Boss's current location."
                }
            },
            "required": []
        }
    },

    {
        "name": "browser_control",
        "description": (
            "Controls the Chrome browser. Use for opening websites, "
            "searching Google, clicking elements, scrolling, typing, "
            "navigating pages, opening new tabs, or any web-based task."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "go_to | search | click | type | scroll | back | forward | reload | new_tab | close | get_url | get_text | press | screenshot"
                },
                "url": {
                    "type": "STRING",
                    "description": "URL for go_to or new_tab action e.g. 'youtube.com'"
                },
                "query": {
                    "type": "STRING",
                    "description": "Search query for search action"
                },
                "text": {
                    "type": "STRING",
                    "description": "Text to click or type"
                },
                "direction": {
                    "type": "STRING",
                    "description": "up or down for scroll"
                },
                "amount": {
                    "type": "INTEGER",
                    "description": "Scroll amount in pixels"
                },
                "key": {
                    "type": "STRING",
                    "description": "Key to press e.g. Enter, Escape, F5"
                },
                "path": {
                    "type": "STRING",
                    "description": "Save path for screenshot"
                }
            },
            "required": ["action"]
        }
    },

    {
    "name": "screen_capture",
    "description": (
        "Takes screenshots and records the screen. "
        "Supports screenshot, start recording, pause recording, "
        "resume recording, and stop recording."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": (
                    "screenshot | start_recording | "
                    "pause_recording | resume_recording | "
                    "stop_recording"
                )
            }
        },
        "required": ["action"]
    }
},

{
        "name": "notification",
        "description": (
            "Shows notifications and manages reminders. "
            "Use 'show' for instant notifications. "
            "Use 'in_minutes' or 'in_hours' for relative reminders. "
            "Use 'at_time' for a specific time today. "
            "Use 'tomorrow' for tomorrow at a specific time. "
            "Use 'list_reminders' to show all reminders. "
            "Use 'cancel_reminder' to cancel one by id. "
            "Use 'cancel_all' to cancel all reminders."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "show | success | warning | error | in_minutes | in_hours | at_time | tomorrow | list_reminders | cancel_reminder | cancel_all"
                },
                "title": {
                    "type": "STRING",
                    "description": "Notification title for 'show' action"
                },
                "message": {
                    "type": "STRING",
                    "description": "The notification or reminder message"
                },
                "minutes": {
                    "type": "INTEGER",
                    "description": "Minutes from now for 'in_minutes' action"
                },
                "hours": {
                    "type": "INTEGER",
                    "description": "Hours from now for 'in_hours' action"
                },
                "hour": {
                    "type": "INTEGER",
                    "description": "Hour (24h format) for 'at_time' or 'tomorrow' action"
                },
                "minute": {
                    "type": "INTEGER",
                    "description": "Minute for 'at_time' or 'tomorrow' action"
                },
                "id": {
                    "type": "INTEGER",
                    "description": "Reminder ID for 'cancel_reminder' action"
                }
            },
            "required": ["action"]
        }
    },

    {
        "name": "system_control",
        "description": (
            "Controls the user's computer. "
            "ALWAYS use this tool for battery, volume, audio, microphone, "
            "camera, brightness, bluetooth, wifi, power, processes, windows, "
            "clipboard, media control, printer, recycle bin, display, and system information. "
            "Never say you cannot access these features. "
            "Use the tool whenever the user asks."
        ),
        
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "category": {
                    "type": "STRING",
                    "description": "audio | battery | bluetooth | brightness | camera | clipboard | display | media | microphone | mouse_keyboard | network | power | printer | process | recycle_bin | system_info | wifi | window"
                },
                "action": {
                    "type": "STRING",
                    "description": "The specific action to perform e.g. 'set', 'get', 'mute', 'unmute', 'shutdown', 'restart'"
                },
                "value": {
                    "type": "INTEGER",
                    "description": "Numeric value if needed e.g. volume level 0-100, brightness 0-100"
                },
                "name": {
                    "type": "STRING",
                    "description": "Name parameter if needed e.g. bluetooth device name, wifi name, process name, window title"
                },
                "text": {
                    "type": "STRING",
                    "description": "Text parameter if needed e.g. for clipboard or keyboard actions"
                },
                "x": {
                    "type": "INTEGER",
                    "description": "X coordinate for mouse actions"
                },
                "y": {
                    "type": "INTEGER",
                    "description": "Y coordinate for mouse actions"
                }
            },
            "required": ["category", "action"]
        }
    },

    {
        "name": "memory",
        "description": (
            "Stores and retrieves Boss's personal information, preferences, and notes permanently. "
            "Use 'remember' when Boss says remember, note, save, or don't forget. "
            "Use 'recall' when Boss asks what you remember or to recall something. "
            "Use 'forget' to delete a specific memory. "
            "Use 'forget_all' to wipe everything."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "remember | recall | forget | forget_all"
                },
                "text": {
                    "type": "STRING",
                    "description": "The information to remember"
                },
                "category": {
                    "type": "STRING",
                    "description": "facts | preference | note — defaults to facts"
                },
                "keyword": {
                    "type": "STRING",
                    "description": "Keyword to search or forget"
                },
                "key": {
                    "type": "STRING",
                    "description": "Key name for preference storage"
                }
            },
            "required": ["action"]
        }
    },
    {
        "name": "file_manager",
        "description": (
            "Manages files and folders on Boss's computer. "
            "Use for listing, creating, reading, writing, deleting, "
            "renaming, moving, copying, or searching files and folders."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "list | create_file | create_folder | read | write | append | delete | rename | move | copy | search | info"
                },
                "path": {
                    "type": "STRING",
                    "description": "Full file or folder path e.g. 'C:/Users/ADMIN/Desktop/notes.txt'"
                },
                "content": {
                    "type": "STRING",
                    "description": "Text content for create_file or write actions"
                },
                "new_name": {
                    "type": "STRING",
                    "description": "New name for rename action"
                },
                "source": {
                    "type": "STRING",
                    "description": "Source path for move or copy"
                },
                "destination": {
                    "type": "STRING",
                    "description": "Destination path for move or copy"
                },
                "keyword": {
                    "type": "STRING",
                    "description": "Search keyword for search action"
                }
            },
            "required": ["action"]
        }
    },

    {
        "name": "youtube",
        "description": (
            "Opens YouTube or plays any video on YouTube. "
            "Use when Boss wants to watch, play, or search anything on YouTube."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "play | open"
                },
                "query": {
                    "type": "STRING",
                    "description": "Search query e.g. 'lo-fi music', 'Python tutorial'"
                }
            },
            "required": ["action"]
        }
    },
    {
        "name": "image_generation",
        "description": (
            "Generates AI images from a text description. "
            "Use when Boss asks to generate, create, draw, or make an image. "
            "The image opens automatically after generation."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "generate"
                },
                "prompt": {
                    "type": "STRING",
                    "description": "Detailed description of the image to generate"
                },
                "width": {
                    "type": "INTEGER",
                    "description": "Image width in pixels, default 1024"
                },
                "height": {
                    "type": "INTEGER",
                    "description": "Image height in pixels, default 1024"
                }
            },
            "required": ["action", "prompt"]
        }
    },
    
]

# ── main class ───────────────────────────────────────────
class OrinLive:

    def __init__(self):
        self.session          = None
        self.audio_in_queue   = None
        self.out_queue        = None
        self._loop            = None
        self._is_speaking     = False
        self._speaking_lock   = threading.Lock()
        self._turn_done_event = None
        self._muted           = False

    def set_speaking(self, value: bool):
        with self._speaking_lock:
            self._is_speaking = value

    def speak(self, text: str):
        """Send text to Orin to speak aloud."""
        if not self._loop or not self.session:
            return
        asyncio.run_coroutine_threadsafe(
            self.session.send_client_content(
                turns={"parts": [{"text": text}]},
                turn_complete=True
            ),
            self._loop
        )

    async def _execute_tool(self, fc) -> types.FunctionResponse:
        name = fc.name
        args = dict(fc.args or {})
        loop = asyncio.get_event_loop()

        print(f"[Orin] Tool: {name} → {args}")
        result = "Done."

        self._muted = True  # mute mic while tool runs

        try:
            if name == "open_app":
                from actions.open_app import open_app
                result = await loop.run_in_executor(None, lambda: open_app(args))

            elif name == "close_app":
                from actions.close_app import close_app
                result = await loop.run_in_executor(None, lambda: close_app(args))

            elif name == "web_search":
                from actions.web_search import web_search
                result = await loop.run_in_executor(None, lambda: web_search(args))

            elif name == "weather_report":
                from actions.weather import weather_action
                result = await loop.run_in_executor(None, lambda: weather_action(args))

            elif name == "browser_control":
                from actions.browser_control import browser_control
                result = await browser_control(args)

            elif name == "notification":
                from actions.notification import handle_notification
                action = args.get("action", "")
                result = await loop.run_in_executor(
                    None, lambda: handle_notification(action, args)
                )

            elif name == "system_control":
                from actions.system_control.router import route_system_action
                category = args.get("category", "")
                action   = args.get("action", "")
                result   = await loop.run_in_executor(
                    None, lambda: route_system_action(category, action, args)
                )

            elif name == "memory":
                from actions.memory import handle_memory
                result = await loop.run_in_executor(None, lambda: handle_memory(args))

            elif name == "file_manager":
                from actions.file_manager import handle_file_manager
                result = await loop.run_in_executor(None, lambda: handle_file_manager(args))

            elif name == "youtube":
                from actions.youtube import handle_youtube
                result = await loop.run_in_executor(None, lambda: handle_youtube(args))

            elif name == "image_generation":
                from actions.image_generation import handle_image_generation
                result = await loop.run_in_executor(None, lambda: handle_image_generation(args))

            else:
                result = f"Unknown tool: {name}"

        except Exception as e:
            result = f"Tool failed: {str(e)}"
            traceback.print_exc()

        finally:
            self._muted = False  # always unmute after tool finishes

        print(f"[Orin] Result: {result}")
        return types.FunctionResponse(
            id=fc.id,
            name=name,
            response={"result": result}
        )

    def _build_config(self) -> types.LiveConnectConfig:
        from datetime import datetime
        now      = datetime.now()
        time_str = now.strftime("%A, %B %d, %Y — %I:%M %p")
        time_ctx = (
            f"[CURRENT DATE & TIME]\n"
            f"Right now it is: {time_str}\n\n"
        )
        sys_prompt = _load_system_prompt()
        full_prompt = time_ctx + sys_prompt

        return types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            output_audio_transcription={},
            input_audio_transcription={},
            system_instruction=full_prompt,
            tools=[{"function_declarations": TOOL_DECLARATIONS}],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Charon"
                    )
                )
            ),
        )

    async def _send_realtime(self):
        """Forward mic audio chunks to Gemini."""
        while True:
            msg = await self.out_queue.get()
            await self.session.send_realtime_input(media=msg)

    async def _listen_audio(self):
        """Capture mic and put chunks in queue."""
        print("[Orin] Mic started")
        loop = asyncio.get_event_loop()

        def callback(indata, frames, time_info, status):
            with self._speaking_lock:
                orin_speaking = self._is_speaking
            if not orin_speaking and not self._muted:
                data = indata.tobytes()
                loop.call_soon_threadsafe(
                    self.out_queue.put_nowait,
                    {"data": data, "mime_type": "audio/pcm"}
                )

        try:
            with sd.InputStream(
                samplerate=SEND_SAMPLE_RATE,
                channels=CHANNELS,
                dtype="int16",
                blocksize=CHUNK_SIZE,
                callback=callback,
            ):
                print("[Orin] Mic stream open")
                while True:
                    await asyncio.sleep(0.1)
        except Exception as e:
            print(f"[Orin] Mic error: {e}")
            raise

    async def _receive_audio(self):
        print("[Orin] Receiving...")
        out_buf, in_buf = [], []

        try:
            while True:
                async for response in self.session.receive():

                    # ── audio chunk → playback queue ──────────────────
                    if response.data:
                        if self._turn_done_event and self._turn_done_event.is_set():
                            self._turn_done_event.clear()
                        self.audio_in_queue.put_nowait(response.data)

                    # ── transcripts ───────────────────────────────────
                    if response.server_content:
                        sc = response.server_content

                        if sc.output_transcription and sc.output_transcription.text:
                            txt = _clean_transcript(sc.output_transcription.text)
                            if txt:
                                out_buf.append(txt)

                        if sc.input_transcription and sc.input_transcription.text:
                            txt = _clean_transcript(sc.input_transcription.text)
                            if txt:
                                in_buf.append(txt)

                        if sc.turn_complete:
                            if self._turn_done_event:
                                self._turn_done_event.set()

                            full_in = " ".join(in_buf).strip()
                            if full_in:
                                print(f"\nYou : {full_in}")
                            in_buf = []

                            full_out = " ".join(out_buf).strip()
                            if full_out:
                                print(f"Orin: {full_out}\n")
                            out_buf = []

                    # ── tool calls ────────────────────────────────────
                    # NOTE: same indent level as response.data and response.server_content
                    # NOT inside the server_content block
                    if response.tool_call:
                        fn_responses = []
                        for fc in response.tool_call.function_calls:
                            fr = await self._execute_tool(fc)
                            fn_responses.append(fr)
                        await self.session.send_tool_response(
                            function_responses=fn_responses
                        )

        except Exception as e:
            print(f"[Orin] Receive error: {e}")
            traceback.print_exc()
            raise

    async def _play_audio(self):
        """Play audio chunks from Gemini in real time."""
        print("[Orin] Speaker ready")

        stream = sd.RawOutputStream(
            samplerate=RECEIVE_SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            blocksize=CHUNK_SIZE,
        )
        stream.start()

        try:
            while True:
                try:
                    chunk = await asyncio.wait_for(
                        self.audio_in_queue.get(),
                        timeout=0.1
                    )
                except asyncio.TimeoutError:
                    if (
                        self._turn_done_event
                        and self._turn_done_event.is_set()
                        and self.audio_in_queue.empty()
                    ):
                        self.set_speaking(False)
                        self._turn_done_event.clear()
                    continue

                self.set_speaking(True)
                await asyncio.to_thread(stream.write, chunk)

        except Exception as e:
            print(f"[Orin] Play error: {e}")
            raise
        finally:
            self.set_speaking(False)
            stream.stop()
            stream.close()

    async def run(self):
        client = genai.Client(
            api_key=_get_api_key(),
            http_options={"api_version": "v1beta"}
        )

        while True:
            try:
                print("[Orin] Connecting to Gemini...")
                config = self._build_config()

                async with (
                    client.aio.live.connect(model=LIVE_MODEL, config=config) as session,
                    asyncio.TaskGroup() as tg,
                ):
                    self.session          = session
                    self._loop            = asyncio.get_event_loop()
                    self.audio_in_queue   = asyncio.Queue()
                    self.out_queue        = asyncio.Queue(maxsize=10)
                    self._turn_done_event = asyncio.Event()

                    print("[Orin] Connected!")
                    print("=" * 40)
                    print("  Orin is online. Speak freely, Boss.")
                    print("  Press Ctrl+C to exit.")

                    # start reminder scheduler and link Orin's voice
                    from actions.notification import start_scheduler, register_voice_callback
                    register_voice_callback(self.speak)
                    start_scheduler()
                    
                    print("=" * 40 + "\n")

                    tg.create_task(self._send_realtime())
                    tg.create_task(self._listen_audio())
                    tg.create_task(self._receive_audio())
                    tg.create_task(self._play_audio())

            except KeyboardInterrupt:
                print("\n[Orin] Shutting down. Goodbye Boss.")
                return

            except Exception as e:
                print(f"[Orin] Connection lost: {e}")
                traceback.print_exc()

            self.set_speaking(False)
            print("[Orin] Reconnecting in 3 seconds...")
            await asyncio.sleep(3)
            

if __name__ == "__main__":
    print("\nOrin is starting up...")
    orin = OrinLive()
    try:
        asyncio.run(orin.run())
    except KeyboardInterrupt:
        print("\n[Orin] Goodbye Boss.")