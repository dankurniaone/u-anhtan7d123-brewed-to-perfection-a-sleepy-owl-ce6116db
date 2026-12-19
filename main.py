"""Deliver the sleepy owl barista picture to the judging output path.

The artwork ships beside this file as entry.jpg. The competition gate
accepts a whole PNG or JPEG at /output/entry.png, capped at 1 MiB and
1024 by 1024 pixels, so this program checks the shipped picture against
those limits and copies its bytes unchanged. Nothing is re-encoded:
the crooked heart stays exactly as drawn.
"""

from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.jpg"
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read the frame size out of a JPEG byte string.

    Walks the marker segments until a start-of-frame marker turns up;
    that segment carries height and width as big-endian shorts.
    """
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg does not start with a JPEG signature")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"lost JPEG marker sync at byte {pos}")
        marker = data[pos + 1]
        if marker == 0xFF:  # fill byte before the real marker
            pos += 1
            continue
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if length < 2 or pos + 2 + length > len(data):
            raise ValueError("truncated JPEG segment")
        # Start-of-frame markers, excluding the differential/JPGn ones.
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = struct.unpack(
                ">HH", data[pos + 5 : pos + 9]
            )
            return width, height
        if marker == 0xDA:  # scan data starts; no frame header seen
            break
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def check_picture(data: bytes) -> None:
    if not data:
        raise ValueError("entry.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"entry.jpg is {len(data)} bytes, over the 1 MiB cap"
        )
    if data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg is missing its JPEG end marker")
    size = jpeg_dimensions(data)
    if size != EXPECTED:
        raise ValueError(f"entry.jpg is {size[0]}x{size[1]}, want 1024x1024")


def output_targets() -> list[Path]:
    """Where the picture may need to land, grader path first."""
    return [
        Path("/output/entry.png"),
        Path.cwd() / "output" / "entry.png",
        HERE / "output" / "entry.png",
    ]


def main() -> int:
    data = PICTURE.read_bytes()
    check_picture(data)

    written: list[Path] = []
    seen: set[Path] = set()
    for target in output_targets():
        if target in seen:
            continue
        seen.add(target)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        except OSError as err:
            print(f"skip {target}: {err}", file=sys.stderr)
            continue
        written.append(target)

    if not written:
        print("could not write entry.png anywhere", file=sys.stderr)
        return 1
    for target in written:
        print(f"wrote {target} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
