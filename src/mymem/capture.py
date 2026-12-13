"""Make one capture: pick the file name and write the capture file."""

from datetime import datetime
from pathlib import Path


class CaptureError(Exception):
    """A capture could not be made; the message is ready to show the user."""


def capture_text(text: str, folder: Path, now: datetime) -> Path:
    """Write `text` as a new capture file in `folder`; return the file's path."""
    if not text.strip():
        raise CaptureError("the text is empty, nothing was captured")
    if not folder.is_dir():
        raise CaptureError(f"the capture folder does not exist: {folder}")
    content = f"---\ncaptured: {now.isoformat(timespec='seconds')}\n---\n\n{text}\n"
    stem = f"{now:%Y-%m-%d-%H%M%S}"
    number = 1
    while True:
        name = f"{stem}.md" if number == 1 else f"{stem}-{number}.md"
        path = folder / name
        try:
            created = False
            try:
                with open(path, "x", encoding="utf-8", newline="") as file:
                    created = True
                    file.write(content)
            except BaseException:
                if created:
                    path.unlink(missing_ok=True)
                raise
            return path
        except FileExistsError:
            number += 1
        except OSError as error:
            reason = error.strerror or str(error)
            raise CaptureError(
                f"could not write the capture in {folder}: {reason}"
            ) from error
