#!/usr/bin/env python3
"""Entry for make.fun news-image-20261129.

Copies the pre-drawn 29 November 2026 world-news image (entry.png, 1024x1024)
to the output directory as /output/entry.png. The image was drawn offline with
Pillow from the day's verified news (see README); this program only delivers
it, and checks it before writing.
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576
EXPECTED_SHA256 = "dcedbbe944beb3774b213f2d35582b137ace34255a3a47f547e4648d1e58cb8e"


def read_and_check():
    with open(SRC, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print(f"entry.png too large: {len(data)} bytes", file=sys.stderr)
        sys.exit(1)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG", file=sys.stderr)
        sys.exit(1)
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        print(f"entry.png is {width}x{height}, expected 1024x1024", file=sys.stderr)
        sys.exit(1)
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        print("entry.png sha256 mismatch", file=sys.stderr)
        sys.exit(1)
    return data


def write_back(out_path, data):
    """Write the image and verify the copy byte for byte."""
    with open(out_path, "wb") as fh:
        fh.write(data)
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        print("written entry.png does not match the source", file=sys.stderr)
        sys.exit(1)
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("written entry.png sha256 mismatch", file=sys.stderr)
        sys.exit(1)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = read_and_check()
    out_path = os.path.join(out_dir, "entry.png")
    write_back(out_path, data)
    print(f"wrote {out_path} ({len(data)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
