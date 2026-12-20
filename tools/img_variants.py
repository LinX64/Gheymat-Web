import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "img")
WIDTHS = (360, 540)
VARIANT = re.compile(r"\.\d+w\.webp$")


def webp_width(path):
    with open(path, "rb") as f:
        b = f.read(30)
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little")
    if kind == b"VP8 ":
        return int.from_bytes(b[26:28], "little") & 0x3FFF
    if kind == b"VP8L":
        return (int.from_bytes(b[21:25], "little") & 0x3FFF) + 1
    raise ValueError(path)


def source_for(webp):
    stem = webp[:-5]
    for ext in (".png", ".jpg"):
        if os.path.isfile(stem + ext):
            return stem + ext
    return webp


def main():
    made = 0
    for d, _, files in os.walk(ROOT):
        for f in sorted(files):
            if not f.endswith(".webp"):
                continue
            if VARIANT.search(f):
                if not os.path.isfile(VARIANT.sub(".webp", os.path.join(d, f))):
                    os.remove(os.path.join(d, f))
                continue
            path = os.path.join(d, f)
            width = webp_width(path)
            for w in WIDTHS:
                target = "%s.%dw.webp" % (path[:-5], w)
                if w * 1.25 > width:
                    if os.path.isfile(target):
                        os.remove(target)
                    continue
                subprocess.run(["cwebp", "-quiet", "-q", "80", "-m", "6", "-alpha_q", "90", "-resize", str(w), "0", source_for(path), "-o", target], check=True)
                made += 1
    print("variants: %d" % made)


if __name__ == "__main__":
    sys.exit(main())
