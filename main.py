# news-image-20261206 entry — Python 3.13, standard library only.
#
# The entry image is entry.png next to this file: a 1024x1024 front-page
# graphic summing up Sunday 6 December 2026 world news ("THE WORLD —
# SUNDAY 6 DECEMBER 2026 — One day, five stories"). This program copies
# it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output). It first checks
# the competition gate (whole PNG or JPEG, at most 1 MiB, at most
# 1024x1024 px) and exits non-zero with a stderr message on any breach,
# instead of writing a bad file. The shipped PNG is a 256-colour
# quantised render of the generated front page, which keeps it inside
# the 1 MiB gate at full 1024x1024 resolution. The copy is deterministic:
# both runs write identical bytes.
#
# Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DEST = os.path.join(OUT_DIR, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024


def image_dimensions(data):
    """Width and height from a PNG IHDR chunk or a JPEG frame header."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        return width, height
    if len(data) < 3 or data[0] != 0xFF or data[1] != 0xD8 or data[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def main():
    with open(SOURCE, "rb") as f:
        data = f.read()
    dims = image_dimensions(data)
    if dims is None:
        print("entry.png is neither a PNG nor a JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"entry.png is {len(data)} bytes (max {MAX_BYTES})", file=sys.stderr)
        return 1
    if dims[0] > MAX_DIM or dims[1] > MAX_DIM:
        print(f"entry.png is {dims[0]}x{dims[1]} (max {MAX_DIM}x{MAX_DIM})", file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    # Verify the copy byte-for-byte: a matching size alone cannot catch a
    # truncated or corrupted write, so read the destination back and compare
    # every byte against the source buffer before reporting success.
    with open(DEST, "rb") as f:
        copied = f.read()
    if copied != data:
        print("copied entry.png differs from the source byte-for-byte", file=sys.stderr)
        return 1
    print(f"wrote {DEST} ({len(data)} bytes, {dims[0]}x{dims[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
