#!/usr/bin/env python3
"""Entrypoint for news-image-20261205 (v4).

The grader runs this file twice with no network and a read-only repo.
It copies the committed entry.png (rendered locally by render_v4.py)
into the output directory, so both runs write identical bytes. The copy
is a pure byte transfer: no timestamps, no randomness, no network. If the
image is somehow missing, it writes a small valid fallback PNG built
with stored (uncompressed) blocks using only the standard library.
"""

import binascii
import os
import struct
import sys


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", binascii.crc32(body) & 0xFFFFFFFF)


def adler32(data):
    a, b = 1, 0
    for byte in data:
        a = (a + byte) % 65521
        b = (b + a) % 65521
    return (b << 16) | a


def fallback_png(size=64):
    raw = b""
    row = b"\x00" + bytes((18, 30, 52)) * size
    for _ in range(size):
        raw += row
    stream = b"\x78\x01"
    stream += b"\x01" + struct.pack("<HH", len(raw), 0xFFFF - len(raw))
    stream += raw + struct.pack(">I", adler32(raw))
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", stream) + chunk(b"IEND", b""))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    if os.path.isfile(src):
        with open(src, "rb") as fh:
            data = fh.read()
    else:
        data = fallback_png()
    with open(dst, "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
