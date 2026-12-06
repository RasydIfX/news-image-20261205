#!/usr/bin/env python3
"""news-image-20261205 -- sum up 5 December 2026 world news in one image.

The entry image is the newspaper-front-page illustration in news-image.png
next to this file. The program copies it, byte for byte, to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Deterministic: a plain file copy of a fixed asset. No network, no RNG,
no clock, no environment input besides the output directory (and the
optional command-line arguments), so two runs write identical bytes.

The copy is checked twice: check_limits() validates the source before
copying, and validate_output() re-reads the written file and verifies it
is a valid PNG within the limits and byte-identical to the source, so a
truncated write or a wrong file can never ship silently.

Run it:

    python3 main.py
    python3 main.py <in> <out>
"""

import hashlib
import os
import shutil
import struct
import sys

IMAGE_NAME = "news-image.png"
MAX_PIXELS = 1024
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_info(path: str) -> tuple:
    """Read a PNG's dimensions and size from its header.

    Returns (width, height, size). Raises SystemExit with a named error
    when the file is not a readable PNG or its IHDR chunk is missing.
    Shared by check_limits() and validate_output() so both checks parse
    the header exactly the same way.
    """
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 8 or header[:8] != PNG_MAGIC:
        raise SystemExit(f"{path} is not a valid PNG (bad magic bytes)")
    if len(header) < 33 or header[12:16] != b"IHDR":
        raise SystemExit(f"{path} is not a valid PNG (IHDR chunk missing)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height, size


def check_limits(path: str) -> None:
    """Refuse to ship an image outside the competition limits.

    PNG only, at most 1024x1024 pixels and 1 MiB. Reads the IHDR chunk
    with the standard library, no image library needed.
    """
    width, height, size = read_png_info(path)
    if size > MAX_BYTES:
        raise SystemExit(f"{path} is {size} bytes, over the 1 MiB limit")
    if width > MAX_PIXELS or height > MAX_PIXELS:
        raise SystemExit(f"{path} is {width}x{height}, over 1024x1024")
    print(f"image OK: {width}x{height}, {size} bytes")


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_output(source: str, dest: str) -> None:
    """Re-read the written output and verify it matches the source.

    Checks the output is a valid PNG (magic bytes + IHDR chunk present),
    within the 1024x1024 and 1 MiB limits, and byte-identical to the
    source (sizes and SHA-256 compared). Any failure exits 1 with a
    named error instead of shipping a bad file.
    """
    if not os.path.exists(dest):
        raise SystemExit(f"output missing: {dest} was not written")
    width, height, size = read_png_info(dest)
    if size > MAX_BYTES:
        raise SystemExit(f"output exceeds 1 MiB: {dest} is {size} bytes")
    if width > MAX_PIXELS or height > MAX_PIXELS:
        raise SystemExit(f"output exceeds 1024x1024: {dest} is {width}x{height}")
    src_size = os.path.getsize(source)
    if size != src_size:
        raise SystemExit(
            f"output differs from source: {dest} is {size} bytes, "
            f"source is {src_size} bytes"
        )
    if sha256_file(dest) != sha256_file(source):
        raise SystemExit(f"output differs from source: SHA-256 mismatch for {dest}")
    print(f"output verified: {width}x{height}, {size} bytes, SHA-256 matches source")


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
    validate_output(source, dest)
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
