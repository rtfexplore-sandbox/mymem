"""Make one capture: pick the file name and write the capture file."""

from datetime import datetime
from pathlib import Path


def capture_text(text: str, folder: Path, now: datetime) -> Path:
    """Write `text` as a new capture file in `folder`; return the file's path."""
    path = folder / f"{now:%Y-%m-%d-%H%M%S}.md"
    content = f"---\ncaptured: {now.isoformat(timespec='seconds')}\n---\n\n{text}\n"
    with open(path, "x", encoding="utf-8", newline="") as file:
        file.write(content)
    return path
