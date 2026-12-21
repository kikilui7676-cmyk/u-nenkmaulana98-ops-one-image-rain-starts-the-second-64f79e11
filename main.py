#!/usr/bin/env python3
"""One image: rain starts the second the laundry goes out.

A single small dark cloud, smug-faced, rains only on the freshly hung
laundry while the sun shines everywhere else and the owner, empty basket
in hand, realises the sky waited for the last clothespin. The picture
ships as entry.png beside this file; the entrypoint copies it verbatim
into the output directory so every run is byte-identical.
"""
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("entry.png is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    data = SOURCE.read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"entry.png must be 1..{MAX_BYTES} bytes, got {len(data)}")
    width, height = png_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over {MAX_SIDE}px")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        out_dir = HERE / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(SOURCE, target)
    written = target.read_bytes()
    if written != data:
        raise ValueError("copied entry.png differs from the source")
    if png_size(written) != (width, height):
        raise ValueError("copied entry.png changed dimensions")
    print(f"entry.png {width}x{height} {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
