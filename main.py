#!/usr/bin/env python3
"""Write entry.png (the cat is innocent) to the output directory.

Standard library only. No network, no randomness, no timestamps.
The image is a fixed asset shipped with this entry; the program copies
it byte-for-byte so the grader sees exactly the picture that was built.

Output directory: $MAKEFUN_OUTPUT_DIR if set, else /output.

Before writing, the program validates the shipped image against the
competition gate: it must be a whole PNG (magic bytes), at most
1,048,576 bytes and at most 1024x1024 pixels. `--self-test` runs the
same validation without writing anything.
"""
import os
import struct
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a PNG's IHDR chunk."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data: bytes) -> tuple[int, int]:
    """Check the image against the competition gate; return dimensions."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    width, height = png_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"image is {width}x{height}, over the 1024x1024 cap")
    return width, height


def self_test(source: Path) -> int:
    if not source.is_file():
        print(f"error: source not found: {source}", file=sys.stderr)
        return 1
    try:
        width, height = validate(source.read_bytes())
    except (OSError, ValueError) as exc:
        print(f"self-test failed: {exc}", file=sys.stderr)
        return 1
    print(f"self-test passed: {source.name} is a valid PNG, "
          f"{width}x{height}, {source.stat().st_size} bytes")
    return 0


def main(argv: list[str]) -> int:
    source = Path(__file__).resolve().parent / SOURCE_NAME
    if "--self-test" in argv:
        return self_test(source)
    if not source.is_file():
        print(f"error: source not found: {source}", file=sys.stderr)
        return 1

    try:
        data = source.read_bytes()
        width, height = validate(data)
    except (OSError, ValueError) as exc:
        print(f"error: invalid source image: {exc}", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    destination = output_dir / SOURCE_NAME

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    except OSError as exc:
        print(f"error: failed to copy {source} to {destination}: {exc}",
              file=sys.stderr)
        return 1

    print(f"wrote {destination} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
