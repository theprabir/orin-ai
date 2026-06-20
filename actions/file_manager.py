import os
import shutil
from pathlib import Path
from datetime import datetime


def _size_str(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024**2):.1f} MB"
    return f"{size_bytes / (1024**3):.1f} GB"


def list_files(parameters: dict) -> str:
    """List files in a directory."""
    path = Path(parameters.get("path", os.path.expanduser("~"))).expanduser()

    if not path.exists():
        return f"Path not found: {path}"
    if not path.is_dir():
        return f"{path} is not a folder."

    try:
        items = list(path.iterdir())
        if not items:
            return f"Folder is empty: {path}"

        folders = sorted([i for i in items if i.is_dir()], key=lambda x: x.name)
        files   = sorted([i for i in items if i.is_file()], key=lambda x: x.name)

        lines = [f"Contents of {path}:", f"{len(folders)} folders, {len(files)} files\n"]

        for f in folders[:20]:
            lines.append(f"[DIR]  {f.name}")
        for f in files[:30]:
            size = _size_str(f.stat().st_size)
            lines.append(f"[FILE] {f.name} ({size})")

        if len(items) > 50:
            lines.append(f"... and {len(items) - 50} more items")

        return "\n".join(lines)

    except PermissionError:
        return f"Permission denied: {path}"


def create_file(parameters: dict) -> str:
    """Create a new file with optional content."""
    path    = parameters.get("path", "").strip()
    content = parameters.get("content", "")

    if not path:
        return "No file path provided."

    file_path = Path(path).expanduser()
    file_path.parent.mkdir(parents=True, exist_ok=True)

    if file_path.exists():
        return f"File already exists: {file_path}"

    file_path.write_text(content, encoding="utf-8")
    return f"File created: {file_path}"


def create_folder(parameters: dict) -> str:
    """Create a new folder."""
    path = parameters.get("path", "").strip()

    if not path:
        return "No folder path provided."

    folder = Path(path).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    return f"Folder created: {folder}"


def read_file(parameters: dict) -> str:
    """Read contents of a text file."""
    path = parameters.get("path", "").strip()

    if not path:
        return "No file path provided."

    file_path = Path(path).expanduser()

    if not file_path.exists():
        return f"File not found: {file_path}"
    if not file_path.is_file():
        return f"{file_path} is not a file."

    try:
        content = file_path.read_text(encoding="utf-8")
        if len(content) > 1000:
            return content[:1000] + f"\n\n[... {len(content)-1000} more characters]"
        return content if content else "[Empty file]"
    except Exception as e:
        return f"Failed to read file: {e}"


def write_file(parameters: dict) -> str:
    """Write or overwrite content to a file."""
    path    = parameters.get("path", "").strip()
    content = parameters.get("content", "")

    if not path:
        return "No file path provided."

    file_path = Path(path).expanduser()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")
    return f"File saved: {file_path}"


def append_file(parameters: dict) -> str:
    """Append content to an existing file."""
    path    = parameters.get("path", "").strip()
    content = parameters.get("content", "")

    if not path:
        return "No file path provided."

    file_path = Path(path).expanduser()

    if not file_path.exists():
        return f"File not found: {file_path}"

    with open(file_path, "a", encoding="utf-8") as f:
        f.write("\n" + content)

    return f"Content appended to: {file_path}"


def delete_file(parameters: dict) -> str:
    """Delete a file or empty folder."""
    path = parameters.get("path", "").strip()

    if not path:
        return "No path provided."

    target = Path(path).expanduser()

    if not target.exists():
        return f"Not found: {target}"

    if target.is_file():
        target.unlink()
        return f"Deleted file: {target}"
    elif target.is_dir():
        shutil.rmtree(target)
        return f"Deleted folder: {target}"

    return f"Could not delete: {target}"


def rename_file(parameters: dict) -> str:
    """Rename a file or folder."""
    path     = parameters.get("path", "").strip()
    new_name = parameters.get("new_name", "").strip()

    if not path or not new_name:
        return "Provide both path and new_name."

    target   = Path(path).expanduser()
    new_path = target.parent / new_name

    if not target.exists():
        return f"Not found: {target}"
    if new_path.exists():
        return f"Already exists: {new_path}"

    target.rename(new_path)
    return f"Renamed to: {new_path}"


def move_file(parameters: dict) -> str:
    """Move a file or folder to a new location."""
    source      = parameters.get("source", "").strip()
    destination = parameters.get("destination", "").strip()

    if not source or not destination:
        return "Provide both source and destination."

    src  = Path(source).expanduser()
    dest = Path(destination).expanduser()

    if not src.exists():
        return f"Source not found: {src}"

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    return f"Moved to: {dest}"


def copy_file(parameters: dict) -> str:
    """Copy a file or folder."""
    source      = parameters.get("source", "").strip()
    destination = parameters.get("destination", "").strip()

    if not source or not destination:
        return "Provide both source and destination."

    src  = Path(source).expanduser()
    dest = Path(destination).expanduser()

    if not src.exists():
        return f"Source not found: {src}"

    dest.parent.mkdir(parents=True, exist_ok=True)

    if src.is_file():
        shutil.copy2(str(src), str(dest))
    else:
        shutil.copytree(str(src), str(dest))

    return f"Copied to: {dest}"


def search_files(parameters: dict) -> str:
    """Search for files by name in a directory."""
    keyword   = parameters.get("keyword", "").strip().lower()
    directory = parameters.get("path", os.path.expanduser("~")).strip()

    if not keyword:
        return "No search keyword provided."

    search_dir = Path(directory).expanduser()

    if not search_dir.exists():
        return f"Directory not found: {search_dir}"

    matches = []
    try:
        for root, dirs, files in os.walk(search_dir):
            # skip hidden folders
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for file in files:
                if keyword in file.lower():
                    matches.append(
                        os.path.join(root, file)
                    )
            if len(matches) >= 20:
                break
    except PermissionError:
        pass

    if not matches:
        return f"No files found matching '{keyword}'."

    result = f"Found {len(matches)} file(s):\n"
    result += "\n".join(matches[:20])
    return result


def file_info(parameters: dict) -> str:
    """Get info about a file or folder."""
    path = parameters.get("path", "").strip()

    if not path:
        return "No path provided."

    target = Path(path).expanduser()

    if not target.exists():
        return f"Not found: {target}"

    stat = target.stat()
    modified = datetime.fromtimestamp(
        stat.st_mtime
    ).strftime("%Y-%m-%d %H:%M")

    if target.is_file():
        return (
            f"File: {target.name}\n"
            f"Size: {_size_str(stat.st_size)}\n"
            f"Modified: {modified}\n"
            f"Path: {target}"
        )
    else:
        items = list(target.iterdir())
        return (
            f"Folder: {target.name}\n"
            f"Items: {len(items)}\n"
            f"Modified: {modified}\n"
            f"Path: {target}"
        )


def handle_file_manager(parameters: dict) -> str:
    action = parameters.get("action", "").strip().lower()

    actions = {
        "list":          list_files,
        "create_file":   create_file,
        "create_folder": create_folder,
        "read":          read_file,
        "write":         write_file,
        "append":        append_file,
        "delete":        delete_file,
        "rename":        rename_file,
        "move":          move_file,
        "copy":          copy_file,
        "search":        search_files,
        "info":          file_info,
    }

    handler = actions.get(action)
    if handler:
        return handler(parameters)
    return f"Unknown file action: {action}"