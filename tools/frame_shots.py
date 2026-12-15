#!/usr/bin/env python3
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "public/img/feat"
BEZEL_PNG = Path("/Users/mohsen/StudioProjects/Gheymat/scripts/assets/iphone18promax-black.png")
EN_RAW = Path("/Users/mohsen/Documents/gheymat-captures/store-2.0.0-coin")
FA_RAW = Path("/Users/mohsen/StudioProjects/Gheymat-Android/docs/play/graphics/raw/fa")
AND_RAW = Path("/Users/mohsen/StudioProjects/Gheymat-Android/docs/play/graphics/raw/en-US")
BEZEL_HOLE = (75, 66, 1395, 2934)
OUT_W = 600
MAC_RAW = Path("/Users/mohsen/StudioProjects/Gheymat/build/raw-mac-1.9.1")
MAC = {"mac-prices-dark": "08-prices-dark", "mac-prices-light": "01-prices-light"}
MAC_EDGE = 4
MAC_RADIUS = 26
MAC_W = 720

EN = {
    "02-markets": "v2-markets-dark",
    "03-detail": "v2-detail-usd-dark",
    "04-convert": "v2-convert-dark",
    "05-insights": "v2-insights-dark",
    "06-ask": "v2-ask-dark",
    "07-alerts": "v2-alerts-dark",
    "08-holdings": "v2-holdings-dark",
    "09-favourites": "v2-prices-dark",
    "10-themes": "theme-persian-dark",
}
FA = {
    "02-markets": "02_markets",
    "03-detail": "03_detail_usd",
    "04-convert": "04_convert",
    "05-insights": "05_insights",
    "06-ask": "06_ask",
    "07-alerts": "07_alerts",
    "08-holdings": "08_holdings",
    "09-favourites": "01_hero",
}
CROP_W = 720
CROPS = {
    "05-insights": (0.135, 0.46),
    "06-ask": (0.12, 0.56),
    "07-alerts": (0.13, 0.52),
    "08-holdings": (0.13, 0.52),
    "03-detail": (0.12, 0.64),
    "02-markets": (0.18, 0.57),
    "04-convert": (0.125, 0.50),
    "09-favourites": (0.60, 0.88),
}


def bezel():
    frame = Image.open(BEZEL_PNG).convert("RGBA")
    hole = Image.new("L", frame.size, 0)
    hole.paste(255, (0, 0), frame.getchannel("A").point(lambda v: 255 if v == 0 else 0))
    ImageDraw.floodfill(hole, (frame.width // 2, frame.height // 2), 128)
    screen = hole.point(lambda v: 255 if v == 128 else 0).crop(BEZEL_HOLE).filter(ImageFilter.MaxFilter(5))
    return frame, screen


def fix_battery(raw):
    raw = raw.copy()
    px = raw.load()
    for y in range(60, 135):
        for x in range(1100, 1215):
            r, g, b = px[x, y]
            if g > 150 and r < 120 and b < 140:
                px[x, y] = (242, 242, 245)
    return raw


def iphone(raw_path, frame, screen):
    raw = fix_battery(Image.open(raw_path).convert("RGB"))
    canvas = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    canvas.paste(raw.crop((0, 0, screen.width, screen.height)), BEZEL_HOLE[:2], screen)
    canvas.alpha_composite(frame)
    return canvas.crop(canvas.getbbox())


def neutral(raw_path, size):
    ss = 3
    w, h = size[0] * ss, size[1] * ss
    body_r = round(w * 0.125)
    edge = round(w * 0.012)
    bezel_w = round(w * 0.022)
    screen_r = body_r - edge - bezel_w
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=body_r, fill=(74, 74, 78, 255))
    d.rounded_rectangle((edge, edge, w - 1 - edge, h - 1 - edge), radius=body_r - edge, fill=(10, 10, 11, 255))
    inset = edge + bezel_w
    sw, sh = w - 2 * inset, h - 2 * inset
    screen = Image.open(raw_path).convert("RGB").resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=screen_r, fill=255)
    canvas.paste(screen, (inset, inset), mask)
    return canvas.resize(size, Image.LANCZOS)


def window(raw_path):
    im = Image.open(raw_path).convert("RGB")
    im = im.crop((MAC_EDGE, MAC_EDGE, im.width - MAC_EDGE, im.height - MAC_EDGE)).convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=MAC_RADIUS, fill=255)
    im.putalpha(mask)
    return im.resize((MAC_W, round(im.height * MAC_W / im.width)), Image.LANCZOS)


def save(im, stem, directory):
    directory.mkdir(parents=True, exist_ok=True)
    png = directory / (stem + ".png")
    im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(png, optimize=True)
    im.save(png.with_suffix(".webp"), "WEBP", quality=82, method=6)
    print(png.relative_to(REPO), im.width, im.height, png.stat().st_size // 1024, png.with_suffix(".webp").stat().st_size // 1024)


def band(im, stem):
    top, bottom = CROPS[stem]
    inset = round(im.width * 0.05)
    return im.crop((inset, round(im.height * top), im.width - inset, round(im.height * bottom)))


def crops():
    frame, screen = bezel()
    size = None
    for stem, name in EN.items():
        if stem not in CROPS:
            continue
        im = iphone(EN_RAW / (name + ".png"), frame, screen)
        im = im.resize((CROP_W, round(im.height * CROP_W / im.width)), Image.LANCZOS)
        size = im.size
        save(band(im, stem), stem + "-crop", OUT)
    for stem, name in FA.items():
        save(band(neutral(FA_RAW / (name + ".png"), size), stem), stem + "-crop", OUT / "fa")


def android():
    frame, screen = bezel()
    im = iphone(EN_RAW / (EN["02-markets"] + ".png"), frame, screen)
    size = (OUT_W, round(im.height * OUT_W / im.width))
    save(neutral(AND_RAW / "01_hero.png", size), "10-android", OUT)
    save(neutral(FA_RAW / "01_hero.png", size), "10-android", OUT / "fa")


def main():
    if sys.argv[1:] == ["crop"]:
        return crops()
    if sys.argv[1:] == ["android"]:
        return android()
    frame, screen = bezel()
    size = None
    for stem, name in EN.items():
        im = iphone(EN_RAW / (name + ".png"), frame, screen)
        im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
        size = im.size
        save(im, stem, OUT)
    for stem, name in FA.items():
        save(neutral(FA_RAW / (name + ".png"), size), stem, OUT / "fa")
    for stem, name in MAC.items():
        save(window(MAC_RAW / (name + ".png")), stem, REPO / "public/img")


if __name__ == "__main__":
    sys.exit(main())
