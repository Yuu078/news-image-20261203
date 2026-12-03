#!/usr/bin/env python3
"""Deliver the finished news front page for the grader.

The artwork already lives in this repository as entry.png, rendered
ahead of time by render.py. Running this program places a copy of that
file into the directory named by MAKEFUN_OUTPUT_DIR (falling back to
/output) and marks it readable, so the harness can pick it up.
"""

import os
import shutil
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"
FALLBACK_DIR = "/output"
READABLE_MODE = 0o644


def artwork_path() -> Path:
    return Path(__file__).resolve().with_name(IMAGE_NAME)


def destination_dir() -> Path:
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    folder = Path(chosen) if chosen else Path(FALLBACK_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def run() -> int:
    origin = artwork_path()
    if not origin.exists():
        sys.stderr.write("entry image not found beside main.py: %s\n" % origin)
        return 1
    target = destination_dir() / IMAGE_NAME
    with origin.open("rb") as src, target.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    target.chmod(READABLE_MODE)
    announce(target)
    return 0


def announce(target: Path) -> None:
    payload = target.read_bytes()
    print("wrote " + str(target) + " (" + str(len(payload)) + " bytes)")


if __name__ == "__main__":
    sys.exit(run())
