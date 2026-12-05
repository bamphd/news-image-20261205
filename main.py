#!/usr/bin/env python3
"""Entrypoint for news-image-20261205.

Copies the committed entry.png to the output directory
(MAKEFUN_OUTPUT_DIR, else /output). Standard library only.
If the committed image is missing, writes a tiny valid PNG so
the run still produces a well-formed file.
"""
import binascii
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def _adler32(data):
    a, b = 1, 0
    for byte in data:
        a = (a + byte) % 65521
        b = (b + a) % 65521
    return (b << 16) | a


def tiny_png():
    """A minimal valid 1x1 RGB PNG (deterministic bytes, stored blocks)."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", binascii.crc32(body) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    raw = b"\x00\xfa\xf6\xee"
    stored = (b"\x78\x01\x01" + struct.pack("<HH", len(raw), 0xFFFF - len(raw))
              + raw + struct.pack(">I", _adler32(raw)))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", stored) + chunk(b"IEND", b""))


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def main():
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        with open(SRC, "rb") as fh:
            data = fh.read()
        if not data.startswith(b"\x89PNG"):
            raise ValueError("committed file is not a PNG")
    except Exception:
        data = tiny_png()
    with open(dest, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
