"""Sleepy owl barista entry.

Writes the finished 1024x1024 picture to /output/entry.png.
The picture is a composite of freely licensed photos (see README credits):
a little owl, a steel milk pitcher, and a mug whose foam heart came out
crooked. The apron, droopy eyelid and milk stream were painted in.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
TARGET = "/output/entry.png"


def check_picture(path: str) -> str:
    """Return a problem string, or '' when the file fits the gate."""
    size = os.path.getsize(path)
    if size > 1_048_576:
        return f"picture is {size} bytes, over the 1 MiB gate"
    with open(path, "rb") as fh:
        head = fh.read(3)
    if head[:2] != b"\xff\xd8":
        return "picture is not a JPEG"
    return ""


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing picture: {SOURCE}", file=sys.stderr)
        return 1
    problem = check_picture(SOURCE)
    if problem:
        print(problem, file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    print(f"wrote {TARGET} ({os.path.getsize(TARGET)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
