#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes the finished picture to the output directory as entry.png.
The artwork ships next to this script; the program only copies it,
byte for byte, so every run produces the identical file.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # the gate allows at most 1 MiB
WANT_WIDTH = 1024
WANT_HEIGHT = 1024


def pick_output_dir(argv):
    """argv wins, then the environment, then the grader default."""
    if len(argv) > 1 and argv[1].strip():
        return Path(argv[1])
    from_env = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if from_env:
        return Path(from_env)
    return Path("/output")


def check_source(picture):
    if not picture.is_file():
        raise SystemExit(f"missing artwork beside main.py: {picture}")
    size = picture.stat().st_size
    if size == 0 or size > MAX_BYTES:
        raise SystemExit(f"entry.png must be 1..{MAX_BYTES} bytes, got {size}")
    with picture.open("rb") as handle:
        head = handle.read(24)
    if head[: len(PNG_MAGIC)] != PNG_MAGIC:
        raise SystemExit("entry.png does not start with the PNG signature")
    # The first chunk must be IHDR; width and height sit at bytes 16..24.
    if len(head) < 24 or head[12:16] != b"IHDR":
        raise SystemExit("entry.png is truncated before its IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        raise SystemExit(
            f"entry.png must be {WANT_WIDTH}x{WANT_HEIGHT}, got {width}x{height}"
        )


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main(argv):
    here = Path(__file__).resolve().parent
    picture = here / "entry.png"
    check_source(picture)

    destination_dir = pick_output_dir(argv)
    destination_dir.mkdir(parents=True, exist_ok=True)
    target = destination_dir / "entry.png"
    shutil.copyfile(picture, target)

    # Read the copy back: a short or altered write must fail loudly,
    # never slip a corrupt picture through to the judge.
    if target.stat().st_size != picture.stat().st_size:
        raise SystemExit("copied entry.png has a different length than the source")
    if digest(target) != digest(picture):
        raise SystemExit("copied entry.png differs from the source artwork")
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
