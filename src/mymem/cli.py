"""The mym command: reads the arguments, prints, sets the exit code."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import mymem
from mymem.capture import CaptureError, capture_text


def current_time() -> datetime:
    """The computer's local time, with its offset from UTC, to the second."""
    return datetime.now().astimezone().replace(microsecond=0)


def capture_folder() -> Path:
    """The folder named by MYM_CAPTURE_DIR, or ~/mymem/captures; as a full path."""
    setting = os.environ.get("MYM_CAPTURE_DIR") or "~/mymem/captures"
    return Path(setting).expanduser().absolute()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mym")
    parser.add_argument(
        "--version", action="version", version=f"mym {mymem.__version__}"
    )
    nouns = parser.add_subparsers(dest="noun", required=True, metavar="command")
    capture = nouns.add_parser("capture", help="save a piece of text")
    verbs = capture.add_subparsers(dest="verb", required=True, metavar="action")
    add = verbs.add_parser("add", help="save a short note as a capture file")
    add.add_argument("--text", required=True, help="the text to save")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        path = capture_text(args.text, capture_folder(), current_time())
    except CaptureError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(path)
    return 0
