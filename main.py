#!/usr/bin/env python3
"""Drop the entry picture into the grader's output folder.

The picture ships with this entry as entry.png. This program hands the
grader an exact copy of it and does nothing else: plain standard library,
no network, no clock, no dice. Run it twice and the bytes match.

The folder comes from MAKEFUN_OUTPUT_DIR, or /output when that is unset.
Before copying, the picture is checked against the competition gate: a
whole PNG, no more than 1,048,576 bytes, no side longer than 1024 pixels.
Pass --self-test to run only the check and write nothing.
"""
import os, sys
import pathlib

IMAGE_FILE = "entry.png"
SIZE_LIMIT = 1048576
SIDE_LIMIT = 1024
MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))


def picture_size(blob):
    """Read width and height out of a PNG's IHDR chunk."""
    if len(blob) < 33 or blob[:8] != MAGIC:
        raise ValueError("not a PNG file")
    if blob[12:16] != bytes("IHDR", "ascii"):
        raise ValueError("PNG has no IHDR chunk")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    return width, height


def check_gate(blob):
    """Refuse a picture the gate would refuse; return its size."""
    if len(blob) < 8 or blob[-8:-4] != bytes("IEND", "ascii"):
        raise ValueError("PNG is truncated: no IEND chunk at the end")
    if len(blob) > SIZE_LIMIT:
        raise ValueError("picture is " + str(len(blob)) + " bytes, over the 1 MiB cap")
    width, height = picture_size(blob)
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        raise ValueError("picture is " + str(width) + "x" + str(height) + ", over the 1024x1024 cap")
    return width, height


def selftest(picture):
    if not picture.is_file():
        print("self-test failed: no such picture: " + str(picture), file=sys.stderr)
        return 1
    try:
        blob = open(picture, "rb").read()
        width, height = check_gate(blob)
    except (OSError, ValueError) as problem:
        print("self-test failed: " + str(problem), file=sys.stderr)
        return 1
    print("self-test passed: " + picture.name + " is a valid PNG, " + str(width) + "x" + str(height) + ", " + str(len(blob)) + " bytes")
    return 0


def run(arguments):
    picture = pathlib.Path(__file__).resolve().parent / IMAGE_FILE
    if "--self-test" in arguments:
        return selftest(picture)
    if not picture.is_file():
        print("missing picture: " + str(picture), file=sys.stderr)
        return 1
    try:
        blob = open(picture, "rb").read()
        width, height = check_gate(blob)
    except (OSError, ValueError) as problem:
        print("bad picture: " + str(problem), file=sys.stderr)
        return 1
    folder = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = folder / IMAGE_FILE
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as handle:
            handle.write(blob)
    except OSError as problem:
        print("cannot write " + str(target) + ": " + str(problem), file=sys.stderr)
        return 1
    print("wrote " + str(target) + " (" + str(len(blob)) + " bytes, " + str(width) + "x" + str(height) + ")")
    return 0


raise SystemExit(run(sys.argv[1:]))
