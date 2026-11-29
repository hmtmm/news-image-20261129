#!/usr/bin/env python3
"""news-image-20261129 entry runner.

Copies the pre-rendered 29 November 2026 world-news image
(repo-20261129/entry.png) to the make.fun output directory as
entry.png, verifying integrity along the way.

Stdlib only. Deterministic: the output is a byte-for-byte copy of
the bundled entry.png, so repeated runs always produce identical
bytes.
"""

import hashlib
import os
import struct
import sys

# Location of the bundled artwork, relative to this script.
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

# sha256 of the bundled entry.png (computed from the image itself).
EXPECTED_SHA256 = (
    "dcedbbe944beb3774b213f2d35582b137ace34255a3a47f547e4648d1e58cb8e"
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def read_png_dimensions(data):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    if len(data) < 33:
        fail("entry.png is too short to contain an IHDR chunk")
    if data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    # MAKEFUN_OUTPUT_DIR may be a directory or a full file path.
    if out_dir.endswith(".png"):
        out_path = out_dir
        out_dir = os.path.dirname(out_path) or "."
    else:
        out_path = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(SOURCE):
        fail("bundled entry.png not found next to main.py: " + SOURCE)

    with open(SOURCE, "rb") as handle:
        data = handle.read()

    # 1. PNG magic bytes.
    if not data.startswith(PNG_MAGIC):
        fail("entry.png does not start with PNG magic bytes")

    # 2. Dimensions must be 1024x1024.
    width, height = read_png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    # 3. Size limit: at most 1 MiB.
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))

    # 4. Integrity: sha256 must match the bundled image.
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(
            "entry.png sha256 mismatch: got %s, expected %s"
            % (digest, EXPECTED_SHA256)
        )

    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as handle:
        handle.write(data)

    # Write-back verification: re-read the written file and compare
    # it byte-for-byte against the bundled image, so a truncated or
    # corrupted write is caught instead of silently submitted.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("write-back verification failed: %s differs from entry.png"
             % out_path)
    written_digest = hashlib.sha256(written).hexdigest()
    if written_digest != EXPECTED_SHA256:
        fail("write-back sha256 mismatch: got %s" % written_digest)

    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (out_path, len(data), width, height, digest))
    print("write-back verification passed: output is byte-identical "
          "to entry.png")


if __name__ == "__main__":
    main()
