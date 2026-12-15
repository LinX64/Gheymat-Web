#!/usr/bin/env python3
"""English feature shots: phone frame, chips and connected dots on the site ground.

Input: public/img/store-0X-<name>.jpg (dark ground) and store-0X-<name>-light.jpg
(light ground), 720 px wide, with a baked headline block above the phone and a
disclaimer line at the bottom.

Per input:
1. Crop: drop the headline block above KEEP_FROM and the disclaimer below BOTTOM.
   KEEP_FROM sits in the empty gap between the headline and the phone; the
   crop is checked to start on ground.
2. Ground: flood-fill from the crop's left, right, top and bottom borders through
   ground-like pixels (dark: luminance < DARK_T and low chroma; light: luminance
   > LIGHT_T and low chroma). The phone rim, chips, dashed/dotted lines and
   text are brighter or darker than that, so they stop the fill. Bottom-border
   seeds inside the phone width are skipped so the open bottom of the screen is
   not reached. Pixels darker than the dark ground (shadows) stay as they are.
3. The mask is feathered by about 1 px and composited onto the exact page colour
   (#0a0a0b dark, #ffffff light).
4. Output: public/img/feat/<stem>-dark.jpg|webp and <stem>-light.jpg|webp at
   720 px wide (JPEG q84, WebP q82).

Usage: python3 tools/feature_shots.py
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "public/img"
OUT = REPO / "public/img/feat"

DARK_GROUND = (10, 10, 11)  # #0a0a0b
LIGHT_GROUND = (255, 255, 255)  # #ffffff
DARK_T = 32  # luminance below this (and low chroma) is dark ground
LIGHT_T = 237  # luminance above this (and low chroma) is light ground
CHROMA_MAX = 10  # dark ground chroma
LIGHT_CHROMA_MAX = 30  # light ground carries a peach or lavender glow
PHONE_X = (78, 642)  # bottom-border seeds inside this span belong to the phone

# first row of the phone section (headline and top screens above it are dropped)
KEEP_FROM = {
    "02-markets": 400,
    "03-detail": 900,
    "04-convert": 440,
    "05-insights": 640,
    "06-ask": 680,
    "07-alerts": 890,
    "08-holdings": 430,
    "09-favourites": 440,
}
BOTTOM = 1512  # the disclaimer starts at about row 1520

NAMES = list(KEEP_FROM)


def ground_like(rgb, light):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    chroma = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    if light:
        return (lum > LIGHT_T) & (chroma <= LIGHT_CHROMA_MAX)
    return (lum < DARK_T) & (chroma <= CHROMA_MAX)


def border_mask(rgb, light):
    """Ground pixels connected to the crop border, via PIL flood fill (4-way)."""
    gl = ground_like(rgb, light)
    h, w = gl.shape
    m = Image.fromarray((gl * 255).astype(np.uint8)).convert("RGB")
    seeds = []
    seeds += [(x, 0) for x in range(w)]
    seeds += [(x, h - 1) for x in range(w) if not (PHONE_X[0] <= x <= PHONE_X[1])]
    seeds += [(0, y) for y in range(h)]
    seeds += [(w - 1, y) for y in range(h)]
    for xy in seeds:
        if m.getpixel(xy)[0] == 255:
            ImageDraw.floodfill(m, xy, (128, 128, 128), thresh=0)
    return np.asarray(m)[..., 0] == 128


def process(stem, light):
    name = "store-" + stem + ("-light" if light else "") + ".jpg"
    img = np.asarray(Image.open(SRC / name).convert("RGB")).astype(float)
    top = KEEP_FROM[stem]
    crop = img[top:BOTTOM]
    if not ground_like(crop[:1].astype(float), light).all():
        raise SystemExit(f"{name}: crop does not start on ground at row {top}")

    mask = border_mask(crop, light)
    # shadows darker than the dark ground keep their original value
    ground = LIGHT_GROUND if light else DARK_GROUND
    if not light:
        lum = 0.3 * crop[..., 0] + 0.59 * crop[..., 1] + 0.11 * crop[..., 2]
        mask &= lum > 8

    alpha = np.asarray(
        Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    ).astype(float) / 255.0
    out = alpha[..., None] * np.array(ground, float) + (1 - alpha[..., None]) * crop
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def save(im, path):
    im.save(path, "JPEG", quality=84, optimize=True)
    subprocess.run(["cwebp", "-quiet", "-q", "82", str(path), "-o", str(path.with_suffix(".webp"))], check=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem in NAMES:
        for light in (False, True):
            im = process(stem, light)
            theme = "light" if light else "dark"
            path = OUT / f"{stem}-{theme}.jpg"
            save(im, path)
            print(f"{path.relative_to(REPO)} {im.width}x{im.height}")


if __name__ == "__main__":
    sys.exit(main())
