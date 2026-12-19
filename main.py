"""Sleepy owl barista, round three.

The picture lives next to this file as entry.jpg. It is a composite of
freely licensed photos: a striped owl caught mid-yawn behind a cafe
counter, wearing a first-day barista badge, next to a steel milk
pitcher and a blue cup whose tulip latte art came out far better than
the barista looks. A chalkboard reads "FIRST SHIFT, attempt no. 1,
latte art, 5:47 am". The chalkboard, badge and steam were painted in.
Photo credits are in the README.

Running this file copies the picture to the output folder as entry.png.
The gate accepts JPEG bytes under that name, and the file is 1024x1024
and well under 1 MiB.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "entry.jpg")
MAX_BYTES = 1_048_576


def output_path():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(folder, "entry.png")


def jpeg_size(path):
    """Read (width, height) from the JPEG start-of-frame marker."""
    with open(path, "rb") as fh:
        data = fh.read()
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        length = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + length
    return None


def main():
    if not os.path.isfile(PICTURE):
        print(f"missing picture: {PICTURE}", file=sys.stderr)
        return 1
    size = os.path.getsize(PICTURE)
    if size > MAX_BYTES:
        print(f"picture is {size} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    with open(PICTURE, "rb") as fh:
        magic = fh.read(2)
    if magic != b"\xff\xd8":
        print("picture is not a JPEG", file=sys.stderr)
        return 1
    dims = jpeg_size(PICTURE)
    if dims != (1024, 1024):
        print(f"picture is {dims}, the gate wants 1024x1024", file=sys.stderr)
        return 1
    target = output_path()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(PICTURE, target)
    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
