import json
from pathlib import Path
from datetime import datetime

# ── storage ───────────────────────────────────────────────
MEMORY_FILE = Path("data/memory.json")
MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

if not MEMORY_FILE.exists():
    MEMORY_FILE.write_text(json.dumps({
        "facts":       [],   # things boss told orin to remember
        "preferences": {},   # boss's preferences and settings
        "notes":       [],   # general notes
    }, indent=4), encoding="utf-8")


def _load() -> dict:
    try:
        return json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"facts": [], "preferences": {}, "notes": []}


def _save(data: dict):
    MEMORY_FILE.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


# ── operations ────────────────────────────────────────────

def remember(parameters: dict) -> str:
    """Store a fact or note."""
    text = parameters.get("text", "").strip()
    category = parameters.get("category", "facts").strip().lower()

    if not text:
        return "Nothing to remember."

    data = _load()
    entry = {
        "text": text,
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    if category == "preference":
        key = parameters.get("key", text[:30]).strip()
        data["preferences"][key] = text
    elif category == "note":
        data["notes"].append(entry)
    else:
        data["facts"].append(entry)

    _save(data)
    return f"Got it Boss, I'll remember: {text}"


def recall(parameters: dict) -> str:
    """Recall stored memories."""
    category = parameters.get("category", "all").strip().lower()
    keyword  = parameters.get("keyword", "").strip().lower()

    data = _load()
    results = []

    if category in ("facts", "all"):
        for f in data["facts"]:
            if not keyword or keyword in f["text"].lower():
                results.append(f"[Fact] {f['text']}")

    if category in ("notes", "all"):
        for n in data["notes"]:
            if not keyword or keyword in n["text"].lower():
                results.append(f"[Note] {n['text']}")

    if category in ("preferences", "all"):
        for k, v in data["preferences"].items():
            if not keyword or keyword in v.lower():
                results.append(f"[Preference] {v}")

    if not results:
        if keyword:
            return f"Nothing found about '{keyword}'."
        return "No memories stored yet."

    return "\n".join(results)


def forget(parameters: dict) -> str:
    """Delete a specific memory by keyword."""
    keyword = parameters.get("keyword", "").strip().lower()

    if not keyword:
        return "Please specify what to forget."

    data  = _load()
    before = (
        len(data["facts"])
        + len(data["notes"])
        + len(data["preferences"])
    )

    data["facts"] = [
        f for f in data["facts"]
        if keyword not in f["text"].lower()
    ]
    data["notes"] = [
        n for n in data["notes"]
        if keyword not in n["text"].lower()
    ]
    data["preferences"] = {
        k: v for k, v in data["preferences"].items()
        if keyword not in v.lower()
    }

    after = (
        len(data["facts"])
        + len(data["notes"])
        + len(data["preferences"])
    )

    _save(data)
    removed = before - after

    if removed == 0:
        return f"Nothing found about '{keyword}'."
    return f"Forgot {removed} memory/memories about '{keyword}'."


def forget_all(parameters: dict) -> str:
    """Wipe all memories."""
    _save({"facts": [], "preferences": {}, "notes": []})
    return "All memories cleared, Boss."


def handle_memory(parameters: dict) -> str:
    action = parameters.get("action", "").strip().lower()

    if action == "remember":
        return remember(parameters)
    elif action == "recall":
        return recall(parameters)
    elif action == "forget":
        return forget(parameters)
    elif action == "forget_all":
        return forget_all(parameters)

    return f"Unknown memory action: {action}"