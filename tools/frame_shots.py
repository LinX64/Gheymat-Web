#!/usr/bin/env python3
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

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
BAND_FADE = 12
BANDS = {
    "05-news": ("05-insights", 0.13, 0.58),
    "05-estimate": ("05-insights", 0.73, 0.90),
    "06-ask": ("06-ask", 0.12, 0.56),
    "07-alerts": ("07-alerts", 0.13, 0.52),
    "08-holdings": ("08-holdings", 0.13, 0.52),
    "03-detail": ("03-detail", 0.12, 0.64),
    "02-markets": ("02-markets", 0.18, 0.57),
    "04-convert": ("04-convert", 0.125, 0.50),
    "09-favourites": ("09-favourites", 0.60, 0.88),
}
BANDS_FA = {
    "05-news": ("05-insights", 0.13, 0.58),
    "06-ask": ("06-ask", 0.12, 0.56),
    "07-alerts": ("07-alerts", 0.13, 0.52),
    "08-holdings": ("08-holdings", 0.13, 0.52),
    "03-detail": ("03-detail", 0.12, 0.64),
    "02-markets": ("02-markets", 0.18, 0.57),
    "04-convert": ("04-convert", 0.125, 0.50),
    "09-favourites": ("02-markets", 0.665, 0.84),
}
ANDROID_BAND = (0.07, 0.40)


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


def band(im, top, bottom):
    cut = im.crop((0, round(im.height * top), im.width, round(im.height * bottom)))
    fade = Image.new("L", cut.size, 255)
    px = fade.load()
    for y in range(BAND_FADE):
        value = round(255 * y / BAND_FADE)
        for x in range(cut.width):
            px[x, y] = value
            px[x, cut.height - 1 - y] = value
    cut.putalpha(ImageChops.multiply(cut.getchannel("A"), fade))
    return cut


def bands():
    frame, screen = bezel()
    size = None
    for source in EN:
        stems = [stem for stem, spec in BANDS.items() if spec[0] == source]
        if not stems:
            continue
        im = iphone(EN_RAW / (EN[source] + ".png"), frame, screen)
        im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
        size = im.size
        for stem in stems:
            save(band(im, *BANDS[stem][1:]), stem + "-band", OUT)
    for source in FA:
        raw = neutral(FA_RAW / (FA[source] + ".png"), size)
        for stem, spec in BANDS_FA.items():
            if spec[0] == source:
                save(band(raw, *spec[1:]), stem + "-band", OUT / "fa")


def android():
    frame, screen = bezel()
    im = iphone(EN_RAW / (EN["02-markets"] + ".png"), frame, screen)
    size = (OUT_W, round(im.height * OUT_W / im.width))
    en = neutral(AND_RAW / "01_hero.png", size)
    fa = neutral(FA_RAW / "01_hero.png", size)
    save(en, "10-android", OUT)
    save(fa, "10-android", OUT / "fa")
    save(band(en, *ANDROID_BAND), "10-android-band", OUT)
    save(band(fa, *ANDROID_BAND), "10-android-band", OUT / "fa")


FX_RADIUS = 96
FX = {
    "themes": ("theme-persian-dark", (0, 340, 1320, 860)),
    "favourites": ("theme-persian-dark", (0, 2110, 1320, 2600)),
    "history": ("v2-detail-usd-dark", (0, 790, 1320, 2280)),
    "alerts": ("v2-alerts-dark", (48, 582, 1272, 1352)),
}


def fx(raw_path, box):
    im = Image.open(raw_path).convert("RGBA").crop(box)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=FX_RADIUS, fill=255)
    im.putalpha(mask)
    return im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS)


def fxs():
    for stem, (name, box) in FX.items():
        save(fx(EN_RAW / (name + ".png"), box), stem, REPO / "public/img/fx")


def main():
    if sys.argv[1:] == ["band"]:
        return bands()
    if sys.argv[1:] == ["android"]:
        return android()
    if sys.argv[1:] == ["fx"]:
        return fxs()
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
