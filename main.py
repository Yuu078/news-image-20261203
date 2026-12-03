#!/usr/bin/env python3
"""Entry program for make.fun competition news-image-20261203.

The repository holds the finished front page (entry.png, 1024x1024,
rendered locally by render.py). This program only copies that image to
the output directory the grader requests. It uses the standard library
only, reads nothing from the network, and writes identical bytes on
every run.
"""

import os
import shutil
import stat
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing image next to this program: {source}", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"

    shutil.copyfile(source, target)
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
