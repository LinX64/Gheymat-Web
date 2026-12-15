#!/usr/bin/env python3
"""Persian feature shots: phone frame + connected dots, no headline, no chips.

Input: Android v2 Persian captures (1080x2340, Android status bar on top,
3-button nav bar at the bottom). Output: 720x1000 JPG + WebP per theme on the
site ground colour (#0a0a0b dark, #ffffff light).

Usage: python3 tools/fa_feature_shots.py [capture_dir] [out_dir]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
DEFAULT_SRC = Path("/Users/mohsen/StudioProjects/Gheymat-Android/docs/play/graphics/raw/fa")
DEFAULT_OUT = REPO / "public/img/feat/fa"

# (output name, capture file)
SHOTS = [
    ("02-markets", "02_markets"),
    ("03-detail", "03_detail_usd"),
    ("04-convert", "04_convert"),
    ("05-insights", "05_insights"),
    ("06-ask", "06_ask"),
    ("07-alerts", "07_alerts"),
    ("08-holdings", "08_holdings"),
    ("09-favourites", "01_hero"),
]

# Measured on the captures: status bar text ends by y=75, system nav bar
# starts at y=2200 (its icons sit at ~2245-2290; FABs end at ~2195).
CROP_TOP = 90
CROP_BOTTOM = 2200
SRC_W = 1080

CANVAS_W, CANVAS_H = 720, 1000
SS = 2  # supersampling factor for antialiased shapes

SCREEN_W = 504
BEZEL = 10
RIM = 8
PHONE_OUTER_W = SCREEN_W + 2 * (BEZEL + RIM)  # 540
PHONE_TOP = 50
RIM_RADIUS = 62
BEZEL_RADIUS = 54
SCREEN_RADIUS = 46

THEMES = {
    "dark": {
        "ground": (10, 10, 11),
        "rim": (30, 30, 35),
        "rim_edge": (60, 60, 68),
        "bezel": (5, 5, 6),
        "button": (40, 40, 46),
        "dot": (96, 96, 104),
        "shadow_alpha": 0,
    },
    "light": {
        "ground": (255, 255, 255),
        "rim": (30, 30, 35),
        "rim_edge": (60, 60, 68),
        "bezel": (5, 5, 6),
        "button": (40, 40, 46),
        "dot": (184, 184, 192),
        "shadow_alpha": 46,
    },
}

# Dotted connectors in 720-wide canvas units: (P0, P1, P2, P3, end-dot-radius).
CONNECTORS = [
    ((86, 300), (40, 255), (30, 150), (44, 70)),
    ((634, 620), (690, 660), (708, 760), (676, 860)),
]
DOT_SPACING = 11
DOT_RADIUS = 2.3
NODE_RADIUS = 4.5


def s(v):
    return round(v * SS)


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
    return x, y


def dotted_path(draw, p0, p1, p2, p3, colour):
    pts = [cubic(p0, p1, p2, p3, i / 2000) for i in range(2001)]
    length = 0.0
    next_at = 0.0
    prev = pts[0]
    for pt in pts[1:]:
        length += ((pt[0] - prev[0]) ** 2 + (pt[1] - prev[1]) ** 2) ** 0.5
        prev = pt
        while length >= next_at:
            r = DOT_RADIUS * SS
            cx, cy = s(pt[0]), s(pt[1])
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
            next_at += DOT_SPACING
    for end in (p0, p3):
        r = NODE_RADIUS * SS
        cx, cy = s(end[0]), s(end[1])
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def render(src_path, theme):
    cfg = THEMES[theme]
    shot = Image.open(src_path).convert("RGB")
    shot = shot.crop((0, CROP_TOP, SRC_W, CROP_BOTTOM))
    sw = s(SCREEN_W)
    sh = round(shot.height * sw / shot.width)
    screen = shot.resize((sw, sh), Image.LANCZOS)

    W, H = s(CANVAS_W), s(CANVAS_H)
    outer_w = s(PHONE_OUTER_W)
    outer_h = sh + 2 * s(BEZEL + RIM)
    x0 = (W - outer_w) // 2
    y0 = s(PHONE_TOP)

    canvas = Image.new("RGB", (W, H), cfg["ground"])

    if cfg["shadow_alpha"]:
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [x0, y0 + s(14), x0 + outer_w, y0 + outer_h + s(14)],
            radius=s(RIM_RADIUS),
            fill=cfg["shadow_alpha"],
        )
        mask = mask.filter(ImageFilter.GaussianBlur(s(20)))
        canvas.paste((0, 0, 0), (0, 0), mask)

    draw = ImageDraw.Draw(canvas)
    for dy in (s(150), s(230)):
        draw.rounded_rectangle(
            [x0 - s(4), y0 + dy, x0 + s(1), y0 + dy + s(70)], radius=s(2), fill=cfg["button"]
        )
    draw.rounded_rectangle(
        [x0 + outer_w - s(1), y0 + s(200), x0 + outer_w + s(4), y0 + s(300)],
        radius=s(2),
        fill=cfg["button"],
    )

    draw.rounded_rectangle(
        [x0, y0, x0 + outer_w, y0 + outer_h],
        radius=s(RIM_RADIUS),
        fill=cfg["rim"],
        outline=cfg["rim_edge"],
        width=s(1),
    )
    inset = s(RIM)
    draw.rounded_rectangle(
        [x0 + inset, y0 + inset, x0 + outer_w - inset, y0 + outer_h - inset],
        radius=s(BEZEL_RADIUS),
        fill=cfg["bezel"],
    )

    sx = x0 + s(RIM + BEZEL)
    sy = y0 + s(RIM + BEZEL)
    screen_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(screen_mask).rounded_rectangle(
        [0, 0, sw - 1, sh - 1], radius=s(SCREEN_RADIUS), fill=255
    )
    canvas.paste(screen, (sx, sy), screen_mask)

    for p0, p1, p2, p3 in CONNECTORS:
        dotted_path(draw, p0, p1, p2, p3, cfg["dot"])

    return canvas.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)


def main():
    src_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, capture in SHOTS:
        for theme in THEMES:
            img = render(src_dir / f"{capture}.png", theme)
            base = out_dir / f"{name}-{theme}"
            img.save(base.with_suffix(".jpg"), "JPEG", quality=90, optimize=True, subsampling=0)
            img.save(base.with_suffix(".webp"), "WEBP", quality=88, method=6)
            print(base.with_suffix(".jpg"), img.size)


if __name__ == "__main__":
    main()
