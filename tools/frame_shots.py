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
LIGHT_RAW = Path("/Users/mohsen/Documents/gheymat-captures/site-light-2026-12-16")
V3_RAW = Path("/Users/mohsen/Documents/gheymat-captures/store-3.0.0")
V3_PHONE = Path("/Users/mohsen/Documents/gheymat-captures/site-3.0.0-build9")
V3_THEMES = (("dark", "", (242, 242, 245)), ("light", "light", (0, 0, 0)))
V3_SHOTS = {"02-markets": "markets", "03-detail": "detail", "04-convert": "convert", "05-insights": "insights", "06-ask": "ask", "07-alerts": "alerts", "09-favourites": "prices"}
V3_BANDS = {
    "02-markets": ("02-markets", 0.118, 0.468),
    "03-detail": ("03-detail", 0.12, 0.723),
    "04-convert": ("04-convert", 0.127, 0.708),
    "05-news": ("05-insights", 0.11, 0.752),
    "06-ask": ("06-ask", 0.12, 0.64),
    "07-alerts": ("07-alerts", 0.11, 0.652),
    "09-favourites": ("09-favourites", 0.637, 0.881),
}
V3_BANDS_FA = {
    **V3_BANDS,
    "02-markets": ("02-markets", 0.118, 0.48),
    "05-news": ("05-insights", 0.11, 0.79),
    "06-ask": ("06-ask", 0.12, 0.658),
    "07-alerts": ("07-alerts", 0.11, 0.672),
    "09-favourites": ("09-favourites", 0.637, 0.895),
}
V3_FX = {
    "alerts": ("alerts", (48, 918, 1272, 1878)),
    "ask": ("ask", (48, 2601, 1272, 2776)),
    "convert": ("convert", (46, 1041, 1274, 2043)),
    "favourites": ("prices", (0, 1870, 1320, 2360)),
    "history": ("detail", (0, 905, 1320, 2110)),
    "insights": ("insights", (46, 400, 1274, 826)),
    "markets": ("markets", (0, 340, 1320, 1328)),
}
V3_WHOLE_CARDS = {"alerts": 453, "convert": 476, "insights": 186}
V3_MAC_RADIUS = 38
V3_SCREENS = {"v2-markets": "markets", "v2-insights": "insights"}
V3_WATCH = {
    "watch-s01-favorites": "w01-favorites-dark",
    "watch-s02-detail-usd": "w02-detail-usd-dark",
    "watch-s03-detail-usd-year": "w03-detail-usd-year-dark",
    "watch-s05-complications": "w05-complications-dark",
}
BAR_SRC = EN_RAW / "v2-alerts-dark.png"
BAR_ROWS = (40, 150)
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
ANDROID_BAND = (0.05, 0.38)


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


def status_bar(raw, ink):
    top, bottom = BAR_ROWS
    raw = raw.copy()
    px = raw.load()
    for x in range(raw.width):
        start, end = px[x, top - 1], px[x, bottom]
        for y in range(top, bottom):
            mix = (y - top + 1) / (bottom - top + 1)
            px[x, y] = tuple(round(a + (b - a) * mix) for a, b in zip(start, end))
    glyphs = Image.open(BAR_SRC).convert("RGB").crop((0, top, raw.width, bottom))
    alpha = glyphs.point(lambda v: max(0, min(255, round((v - 12) * 255 / 243)))).convert("L", (1 / 3, 1 / 3, 1 / 3, 0))
    alpha = ImageChops.lighter(alpha, glyphs.split()[1].point(lambda v: max(0, min(255, round((v - 12) * 255 / 243)))))
    raw.paste(ink, (0, top), alpha)
    return raw


def iphone(raw_path, frame, screen):
    raw = raw_path if isinstance(raw_path, Image.Image) else Image.open(raw_path).convert("RGB")
    raw = fix_battery(raw)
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
    screen = Image.open(raw_path).convert("RGB")
    screen = screen.resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=screen_r, fill=255)
    canvas.paste(screen, (inset, inset), mask)
    return canvas.resize(size, Image.LANCZOS)


def window(raw_path, radius=MAC_RADIUS):
    im = Image.open(raw_path).convert("RGB")
    im = im.crop((MAC_EDGE, MAC_EDGE, im.width - MAC_EDGE, im.height - MAC_EDGE)).convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
    im.putalpha(mask)
    return im.resize((MAC_W, round(im.height * MAC_W / im.width)), Image.LANCZOS)


def save(im, stem, directory, exact=False):
    directory.mkdir(parents=True, exist_ok=True)
    png = directory / (stem + ".png")
    (im if exact else im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)).save(png, optimize=True)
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
    save(lighter(en), "10-android", OUT, exact=True)
    save(lighter(fa), "10-android", OUT / "fa", exact=True)
    save(lighter(band(en, *ANDROID_BAND)), "10-android-band", OUT, exact=True)
    save(lighter(band(fa, *ANDROID_BAND)), "10-android-band", OUT / "fa", exact=True)


FX_RADIUS = 96
FX = {
    "themes": ("theme-persian-dark", (0, 340, 1320, 860)),
    "favourites": ("theme-persian-dark", (0, 2110, 1320, 2600)),
    "history": ("v2-detail-usd-dark", (0, 800, 1320, 2110)),
    "alerts": ("v2-alerts-dark", (48, 582, 1272, 1352)),
}


FX_LIGHT = {"themes": ("v2-prices-light", (0, 340, 1320, 860))}


def fx(raw_path, box):
    source = raw_path if isinstance(raw_path, Image.Image) else Image.open(raw_path)
    im = source.convert("RGBA").crop(box)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=FX_RADIUS, fill=255)
    im.putalpha(mask)
    return im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS)


def fxs():
    for stem, (name, box) in FX.items():
        save(fx(EN_RAW / (name + ".png"), box), stem, REPO / "public/img/fx")


def light():
    frame, screen = bezel()
    im = iphone(EN_RAW / (EN["02-markets"] + ".png"), frame, screen)
    size = (OUT_W, round(im.height * OUT_W / im.width))
    for lang, directory in (("en", OUT / "light"), ("fa", OUT / "fa" / "light")):
        raw = neutral(LIGHT_RAW / "android" / ("01_hero_" + lang + ".png"), size)
        save(raw, "10-android", directory)
        save(band(raw, *ANDROID_BAND), "10-android-band", directory)
    for stem, (name, box) in FX_LIGHT.items():
        save(fx(LIGHT_RAW / (name + ".png"), box), stem, REPO / "public/img/fx/light")


WIDGETS = {"wg-small": ("widgets-small", (48, 303, 522, 769)), "wg-medium": ("widgets-medium", (48, 303, 1062, 769))}
WIDGET_RADIUS = 66


def widget(raw_path, box):
    im = Image.open(raw_path).convert("RGBA").crop(box)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=WIDGET_RADIUS, fill=255)
    im.putalpha(mask)
    return im


def widgets():
    for stem, (name, box) in WIDGETS.items():
        save(widget(EN_RAW / (name + "-dark.png"), box), stem, REPO / "public/img", exact=True)
        save(widget(LIGHT_RAW / "widgets" / (name + "-light.png"), box), stem, REPO / "public/img/light", exact=True)


def v3_raw(theme, ink, name):
    return status_bar(Image.open(V3_PHONE / theme / (name + ".png")).convert("RGB"), ink)


def lighter(im):
    return Image.merge("RGBA", [channel.point(lambda v: v & 252) for channel in im.split()[:3]] + [im.getchannel("A")])


def whole_card(im, height):
    card = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    canvas = Image.new("RGBA", (720, height), (0, 0, 0, 0))
    canvas.paste(card, ((720 - card.width) // 2, 0))
    return canvas


def v3():
    frame, screen = bezel()
    for theme, sub, ink in V3_THEMES:
        for lang, bands_of, directory in (("en", V3_BANDS, OUT / sub), ("fa", V3_BANDS_FA, OUT / "fa" / sub)):
            for stem, name in V3_SHOTS.items():
                im = iphone(v3_raw(theme, ink, lang + "-" + name), frame, screen)
                im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
                if name != "prices":
                    save(lighter(im), stem, directory, exact=True)
                for band_stem, spec in bands_of.items():
                    if spec[0] == stem:
                        save(lighter(band(im, *spec[1:])), band_stem + "-band", directory, exact=True)
                if lang == "en" and stem == "02-markets":
                    save(lighter(im), "dl-iphone", REPO / "public/img" / sub, exact=True)
        for stem, (name, box) in V3_FX.items():
            im = fx(v3_raw(theme, ink, "en-" + name), box)
            if stem in V3_WHOLE_CARDS:
                im = whole_card(im, V3_WHOLE_CARDS[stem])
            save(lighter(im), stem, REPO / "public/img/fx" / sub, exact=True)
        for stem, name in V3_SCREENS.items():
            im = v3_raw(theme, ink, "en-" + name).resize((560, 1217), Image.LANCZOS)
            im.save(REPO / "public/img" / (stem + "-" + theme + ".jpg"), quality=86, optimize=True, progressive=True)
            im.save(REPO / "public/img" / (stem + "-" + theme + ".webp"), "WEBP", quality=82, method=6)
    save(lighter(window(V3_RAW / "mac/mac-01-prices-dark.png", V3_MAC_RADIUS)), "mac-prices-dark", REPO / "public/img", exact=True)
    android()
    for stem, name in V3_WATCH.items():
        raw = Image.open(V3_RAW / "watch" / (name + ".png")).convert("RGB")
        canvas = Image.new("RGB", (300, 367), (0, 0, 0))
        canvas.paste(raw.resize((300, 358), Image.LANCZOS), (0, 4))
        save(canvas, stem, REPO / "public/img", exact=True)


def main():
    if sys.argv[1:] == ["v3"]:
        return v3()
    if sys.argv[1:] == ["widgets"]:
        return widgets()
    if sys.argv[1:] == ["light"]:
        return light()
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
