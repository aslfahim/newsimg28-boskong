#!/usr/bin/env python3
"""Entrypoint for news-image-20261128 (The Saturday Broadsheet).

Copies the pre-rendered entry.png into $MAKEFUN_OUTPUT_DIR.
Stdlib only: the grader runs this in a bare python3.13 image with no
third-party packages, so no PIL import here. The image itself is drawn
by gen_image.py (PIL) at build time and shipped in the repo.
"""
import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    if not os.path.isfile(SRC):
        print("entry.png missing", file=sys.stderr)
        return 1
    with open(SRC, "rb") as fh:
        data = fh.read()
    if data[:8] != PNG_MAGIC:
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("entry.png exceeds 1 MiB", file=sys.stderr)
        return 1
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        print("entry.png is truncated (no IEND trailer)", file=sys.stderr)
        return 1
    # Parse IHDR (width, height) straight from the PNG header.
    if len(data) < 33 or data[12:16] != b"IHDR":
        print("entry.png has no IHDR chunk", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        print(f"entry.png is {width}x{height}, expected 1024x1024", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))
    print(f"wrote entry.png ({width}x{height}, {len(data)} bytes) to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
