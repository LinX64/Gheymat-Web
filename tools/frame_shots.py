#!/usr/bin/env python3
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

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
V3_SILENT_ICON = (300, 64, 356, 134)
V3_EN = {"02-markets": "markets", "03-detail": "detail", "04-convert": "convert", "05-insights": "insights", "06-ask": "ask", "09-favourites": "prices"}
V3_FA = {"02-markets": "markets", "03-detail": "detail", "04-convert": "convert", "05-insights": "insights", "07-alerts": "alerts", "09-favourites": "prices"}
V3_BANDS = {
    "02-markets": ("02-markets", 0.10, 0.49),
    "03-detail": ("03-detail", 0.12, 0.64),
    "04-convert": ("04-convert", 0.28, 0.656),
    "05-news": ("05-insights", 0.11, 0.56),
    "06-ask": ("06-ask", 0.12, 0.56),
    "07-alerts": ("07-alerts", 0.11, 0.4993),
    "09-favourites": ("09-favourites", 0.60, 0.88),
}
V3_BANDS_FA = {**V3_BANDS, "09-favourites": ("09-favourites", 0.62, 0.795)}
V3_FX = {
    "ask": ("ask", (48, 2601, 1272, 2776)),
    "convert": ("convert", (46, 868, 1274, 1902)),
    "favourites": ("prices", (0, 1880, 1320, 2369)),
    "insights": ("insights", (46, 385, 1272, 840)),
    "markets": ("markets", (0, 340, 1320, 1328)),
}
V3_WHOLE_CARDS = {"convert": 476, "insights": 186}
V3_DUO_ALERTS = (48, 636, 1098, 1596)
V3_DUO_ALERTS_HEIGHT = 453
V3_DUO_HISTORY = (0, 780, 1212, 1984)
V3_DUO_HISTORY_MARGIN = 36
V3_MAC_RADIUS = 38
V3_SCREENS = {"v2-prices-dark": "prices", "v2-markets-dark": "markets", "v2-insights-dark": "insights"}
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


def light_bar(raw):
    top, bottom = BAR_ROWS
    raw = raw.copy()
    px = raw.load()
    for x in range(raw.width):
        fill = px[x, top - 1]
        for y in range(top, bottom):
            px[x, y] = fill
    glyphs = Image.open(BAR_SRC).convert("RGB").crop((0, top, raw.width, bottom))
    alpha = glyphs.point(lambda v: max(0, min(255, round((v - 12) * 255 / 243)))).convert("L", (1 / 3, 1 / 3, 1 / 3, 0))
    alpha = ImageChops.lighter(alpha, glyphs.split()[1].point(lambda v: max(0, min(255, round((v - 12) * 255 / 243)))))
    raw.paste((0, 0, 0), (0, top), alpha)
    return raw


def iphone(raw_path, frame, screen, light=False):
    raw = raw_path if isinstance(raw_path, Image.Image) else Image.open(raw_path).convert("RGB")
    raw = light_bar(raw) if light else fix_battery(raw)
    canvas = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    canvas.paste(raw.crop((0, 0, screen.width, screen.height)), BEZEL_HOLE[:2], screen)
    canvas.alpha_composite(frame)
    return canvas.crop(canvas.getbbox())


def neutral(raw_path, size, light=False):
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
    screen = (light_bar(screen) if light else screen).resize((sw, sh), Image.LANCZOS)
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


FX_LIGHT = {
    "themes": ("v2-prices-light", (0, 340, 1320, 860)),
    "favourites": ("v2-prices-light", (0, 2030, 1320, 2520)),
    "history": ("v2-detail-usd-light", (0, 800, 1320, 2190)),
    "alerts": ("v2-alerts-light", (48, 582, 1272, 1352)),
    "markets": ("v2-markets-light", (48, 488, 1272, 1402)),
    "convert": ("v2-convert-light", (48, 350, 1272, 1159)),
    "ask": ("v2-ask-light", (48, 2600, 1272, 2775)),
    "insights": ("v2-insights-light", (48, 356, 1272, 672)),
}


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
    names = {stem: name.replace("-dark", "-light") for stem, name in EN.items()}
    size = None
    for stem, name in names.items():
        im = iphone(LIGHT_RAW / (name + ".png"), frame, screen, light=True)
        im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
        size = im.size
        if stem != "09-favourites":
            save(im, stem, OUT / "light")
        for band_stem, spec in BANDS.items():
            if spec[0] == stem:
                save(band(im, *spec[1:]), band_stem + "-band", OUT / "light")
    for stem, name in names.items():
        raw = neutral(LIGHT_RAW / "fa" / (name + ".png"), size, light=True)
        if stem != "09-favourites":
            save(raw, stem, OUT / "fa" / "light")
        for band_stem, spec in BANDS_FA.items():
            if spec[0] == stem:
                save(band(raw, *spec[1:]), band_stem + "-band", OUT / "fa" / "light")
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


def v3_raw(name):
    im = Image.open(V3_RAW / (name + ".png")).convert("RGB")
    x0, y0, x1, y1 = V3_SILENT_ICON
    im.paste(im.crop((x1 + 4, y0, 2 * x1 + 4 - x0, y1)), (x0, y0))
    return im


def lighter(im):
    return Image.merge("RGBA", [channel.point(lambda v: v & 252) for channel in im.split()[:3]] + [im.getchannel("A")])


def whole_card(im, height):
    card = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    canvas = Image.new("RGBA", (720, height), (0, 0, 0, 0))
    canvas.paste(card, ((720 - card.width) // 2, 0))
    return canvas


def v3():
    frame, screen = bezel()
    for lang, names, bands_of, directory in (("en", V3_EN, V3_BANDS, OUT), ("fa", V3_FA, V3_BANDS_FA, OUT / "fa")):
        for stem, name in names.items():
            im = iphone(v3_raw(lang + "-" + name), frame, screen)
            im = im.resize((OUT_W, round(im.height * OUT_W / im.width)), Image.LANCZOS)
            save(lighter(im), stem, directory, exact=True)
            for band_stem, spec in bands_of.items():
                if spec[0] == stem:
                    save(lighter(band(im, *spec[1:])), band_stem + "-band", directory, exact=True)
            if lang == "en" and stem == "02-markets":
                save(lighter(im), "dl-iphone", REPO / "public/img", exact=True)
    for stem, (name, box) in V3_FX.items():
        im = fx(v3_raw("en-" + name), box)
        if stem in V3_WHOLE_CARDS:
            im = whole_card(im, V3_WHOLE_CARDS[stem])
        save(lighter(im), stem, REPO / "public/img/fx", exact=True)
    alerts = fx(V3_RAW / "duo/alerts.png", V3_DUO_ALERTS)
    save(lighter(whole_card(alerts, V3_DUO_ALERTS_HEIGHT)), "alerts", REPO / "public/img/fx", exact=True)
    detail = Image.open(V3_RAW / "duo/detail.png").convert("RGB")
    detail = ImageOps.expand(detail, (V3_DUO_HISTORY_MARGIN, 0, 0, 0), detail.getpixel((0, V3_DUO_HISTORY[1])))
    save(lighter(fx(detail, V3_DUO_HISTORY)), "history", REPO / "public/img/fx", exact=True)
    save(lighter(window(V3_RAW / "mac/mac-01-prices-dark.png", V3_MAC_RADIUS)), "mac-prices-dark", REPO / "public/img", exact=True)
    android()
    for stem, name in V3_SCREENS.items():
        im = v3_raw("en-" + name).resize((560, 1217), Image.LANCZOS)
        im.save(REPO / "public/img" / (stem + ".jpg"), quality=86, optimize=True, progressive=True)
        im.save(REPO / "public/img" / (stem + ".webp"), "WEBP", quality=82, method=6)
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
