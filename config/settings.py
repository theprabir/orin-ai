import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_KEYS_PATH = os.path.join(BASE_DIR, "config", "api_keys.json")
PROMPT_PATH   = os.path.join(BASE_DIR, "core", "prompt.txt")

def get_api_key(service: str) -> str:
    """Read and return API key for given service."""
    try:
        with open(API_KEYS_PATH, "r") as f:
            keys = json.load(f)
        return keys[service]
    except FileNotFoundError:
        raise FileNotFoundError(f"api_keys.json not found at {API_KEYS_PATH}")
    except KeyError:
        raise KeyError(f"Key '{service}' not found in api_keys.json")

def get_prompt() -> str:
    """Read and return Orin's system prompt."""
    try:
        with open(PROMPT_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"prompt.txt not found at {PROMPT_PATH}")