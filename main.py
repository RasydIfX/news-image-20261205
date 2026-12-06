#!/usr/bin/env python3
"""news-image-20261205 -- sum up 5 December 2026 world news in one image.

The entry image is the newspaper-front-page illustration in news-image.png
next to this file. The program copies it, byte for byte, to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Deterministic: a plain file copy of a fixed asset. No network, no RNG,
no clock, no environment input besides the output directory (and the
optional command-line arguments), so two runs write identical bytes.

Run it:

    python3 main.py
    python3 main.py <in> <out>
"""

import os
import shutil
import struct
import sys

IMAGE_NAME = "news-image.png"
MAX_PIXELS = 1024
MAX_BYTES = 1024 * 1024


def check_limits(path: str) -> None:
    """Refuse to ship an image outside the competition limits.

    PNG only, at most 1024x1024 pixels and 1 MiB. Reads the IHDR chunk
    with the standard library, no image library needed.
    """
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"{path} is {size} bytes, over the 1 MiB limit")
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"{path} is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_PIXELS or height > MAX_PIXELS:
        raise SystemExit(f"{path} is {width}x{height}, over 1024x1024")
    print(f"image OK: {width}x{height}, {size} bytes")


def main(argv: list) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    if len(argv) >= 3:
        source, dest = argv[1], argv[2]
    elif len(argv) == 2:
        source = os.path.join(here, IMAGE_NAME)
        dest = argv[1]
    else:
        source = os.path.join(here, IMAGE_NAME)
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        dest = os.path.join(out_dir, "entry.png")

    out_dir = os.path.dirname(os.path.abspath(dest))
    os.makedirs(out_dir, exist_ok=True)
    check_limits(source)
    shutil.copyfile(source, dest)
    os.chmod(dest, 0o644)
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
