import datetime
import http.client
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
API = "https://data.gheymatapp.com/v1"
LANGS = ("en", "fa", "de", "tr")
CODES = ("usd", "eur", "aed", "gram", "emami")
GUIDE = "dollar-rate-tehran"
AMOUNTS = (1, 10, 100, 1000)
HERO = {"usd": "toman", "eur": "toman", "aed": "toman", "gbp": "toman", "try": "toman", "gram": "toman", "emami": "toman", "btc": "usd", "eth": "toman"}
GUIDE_H1 = ("Dollar price in Tehran today", "قیمت دلار امروز در تهران", "Dollarkurs heute in Teheran", "Tahran'da bugün dolar kuru")
GUIDE_TITLE = ("Dollar price in Tehran today, chart | Gheymat AI", "قیمت دلار امروز، بازار آزاد تهران | قیمت", "Dollarkurs heute in Teheran | Gheymat AI", "Tahran'da bugün dolar kuru | Gheymat AI")
GUIDE_DESC = ("Today's free-market dollar price in toman with its time, 30-day high and low, chart and converter, and how buy and sell differ.", "قیمت امروز دلار بازار آزاد تهران به تومان همراه با ساعت، بالاترین و پایین‌ترین ۳۰ روز، نمودار و تبدیل‌گر.", "Dollarkurs heute auf dem freien Markt in Toman mit Uhrzeit, 30-Tage-Hoch und -Tief, Diagramm und Rechner.", "Bugünkü serbest piyasa dolar kuru (toman): saati, 30 günlük en yüksek ve en düşük, grafik ve çevirici.")

NAMES = {
    "usd": ("US dollar", "دلار آمریکا", "US-Dollar", "ABD doları"),
    "eur": ("Euro", "یورو", "Euro", "Euro"),
    "aed": ("UAE dirham", "درهم امارات", "VAE-Dirham", "BAE dirhemi"),
    "gram": ("18k gold, per gram", "طلای ۱۸ عیار (گرم)", "18-Karat-Gold je Gramm", "18 ayar altın (gram)"),
    "emami": ("Emami gold coin", "سکه امامی", "Emami-Goldmünze", "Emami altın sikkesi"),
}

PAGES = {
    "dirham-price": {
        "code": "aed", "amount": 100, "days": 30,
        "h1": ("UAE dirham price in toman today", "قیمت درهم امارات امروز", "Dirhamkurs heute in Toman", "Bugün dirhem kuru (toman)"),
        "title": ("UAE dirham price today, in toman | Gheymat AI", "قیمت درهم امروز، بازار آزاد | قیمت", "Dirhamkurs heute in Toman | Gheymat AI", "Bugün dirhem kuru (toman) | Gheymat AI"),
        "desc": ("Today's free-market UAE dirham price in toman with the time it is from, 30-day high and low, chart and converter.", "قیمت امروز درهم امارات در بازار آزاد همراه با ساعت، بالاترین و پایین‌ترین ۳۰ روز، نمودار و تبدیل به تومان.", "Aktueller Dirhamkurs auf dem freien Markt in Toman mit Uhrzeit, 30-Tage-Hoch und -Tief, Diagramm und Rechner.", "Serbest piyasada güncel BAE dirhemi kuru: saati, 30 günlük en yüksek ve en düşük, grafik ve çevirici."),
    },
    "gold-18k-price": {
        "code": "gram", "amount": 10, "days": 30,
        "h1": ("18k gold price per gram today", "قیمت طلای ۱۸ عیار امروز", "18-Karat-Goldpreis heute je Gramm", "Bugün 18 ayar altın gram fiyatı"),
        "title": ("18k gold price per gram in Tehran | Gheymat AI", "قیمت طلای ۱۸ عیار امروز، هر گرم | قیمت", "18-Karat-Goldpreis in Teheran | Gheymat AI", "Tahran'da 18 ayar altın gramı | Gheymat AI"),
        "desc": ("Today's price of one gram of 18k gold in Tehran, in toman, with its time, 30-day high and low, chart and calculator.", "قیمت امروز هر گرم طلای ۱۸ عیار در تهران به تومان، همراه با ساعت، بالاترین و پایین‌ترین ۳۰ روز، نمودار و ماشین‌حساب.", "Aktueller Preis für ein Gramm 18-Karat-Gold in Teheran in Toman mit Uhrzeit, 30-Tage-Spanne, Diagramm und Rechner.", "Tahran'da 18 ayar altının güncel gram fiyatı: toman, saat, 30 günlük aralık, grafik ve hesaplayıcı."),
    },
    "emami-coin-price": {
        "code": "emami", "amount": 1, "days": 30,
        "h1": ("Emami gold coin price today", "قیمت سکه امامی امروز", "Preis der Emami-Goldmünze heute", "Bugün Emami altın sikkesi fiyatı"),
        "title": ("Emami coin price today, in toman | Gheymat AI", "قیمت سکه امامی امروز | قیمت", "Emami-Münze: Preis heute in Toman | Gheymat AI", "Bugün Emami sikkesi fiyatı (toman) | Gheymat AI"),
        "desc": ("Today's Emami gold coin price in Tehran, in toman, with its time, 30-day high and low, chart and calculator.", "قیمت امروز سکه امامی در بازار تهران به تومان، همراه با ساعت، بالاترین و پایین‌ترین ۳۰ روز، نمودار و ماشین‌حساب.", "Aktueller Preis der Emami-Goldmünze in Teheran in Toman mit Uhrzeit, 30-Tage-Spanne, Diagramm und Rechner.", "Tahran'da güncel Emami altın sikkesi fiyatı: toman, saat, 30 günlük aralık, grafik ve hesaplayıcı."),
    },
    "100-dollars-to-toman": {
        "code": "usd", "amount": 100, "days": 30,
        "h1": ("100 dollars in toman today", "۱۰۰ دلار چند تومان است؟", "100 Dollar in Toman heute", "100 dolar kaç toman?"),
        "title": ("100 dollars to toman today | Gheymat AI", "۱۰۰ دلار چند تومان؟ قیمت امروز | قیمت", "100 Dollar in Toman heute | Gheymat AI", "100 dolar kaç toman? Güncel | Gheymat AI"),
        "desc": ("How much 100 US dollars is in toman at today's Tehran free-market rate, with the time, a table and a converter.", "۱۰۰ دلار با نرخ امروز بازار آزاد تهران چند تومان می‌شود؟ همراه با ساعت قیمت، جدول و تبدیل‌گر.", "Wie viel 100 US-Dollar zum heutigen Teheraner Freimarktkurs in Toman sind, mit Uhrzeit, Tabelle und Rechner.", "100 ABD doları bugünkü Tahran serbest piyasa kuruyla kaç toman eder: saat, tablo ve çevirici."),
    },
    "dollar-to-toman-history": {
        "code": "usd", "amount": 1, "days": 365,
        "h1": ("Dollar to toman: the past year", "تاریخچه قیمت دلار در یک سال گذشته", "Dollar in Toman: das letzte Jahr", "Dolar–toman: son bir yıl"),
        "title": ("Dollar to toman history chart, 1 year | Gheymat AI", "نمودار تاریخچه قیمت دلار، یک ساله | قیمت", "Dollar-Toman-Verlauf, 1 Jahr | Gheymat AI", "Dolar–toman geçmiş grafiği, 1 yıl | Gheymat AI"),
        "desc": ("One year of the Tehran free-market dollar rate in toman: chart, high, low and month-end values.", "نرخ دلار بازار آزاد تهران در یک سال گذشته به تومان: نمودار، بالاترین، پایین‌ترین و قیمت پایان هر ماه.", "Ein Jahr Teheraner Freimarktkurs des Dollars in Toman: Diagramm, Hoch, Tief und Monatsendwerte.", "Tahran serbest piyasa dolar kurunun son bir yılı: grafik, en yüksek, en düşük ve ay sonu değerleri."),
    },
}

LABELS = {
    "kicker": ("Today's price", "قیمت روز", "Tagespreis", "Günün fiyatı"),
    "per1": ("Per 1 dollar", "برای هر ۱ دلار", "Je 1 Dollar", "1 dolar için"),
    "toman": ("toman", "تومان", "Toman", "toman"),
    "asof": ("As of", "به‌روز در", "Stand", "Güncelleme"),
    "tehran": ("Tehran time", "به وقت تهران", "Teheraner Zeit", "Tahran saati"),
    "buy": ("Buy", "خرید", "Ankauf", "Alış"),
    "sell": ("Sell", "فروش", "Verkauf", "Satış"),
    "high30": ("30-day high", "بالاترین ۳۰ روز", "30-Tage-Hoch", "30 günlük en yüksek"),
    "low30": ("30-day low", "پایین‌ترین ۳۰ روز", "30-Tage-Tief", "30 günlük en düşük"),
    "high365": ("1-year high", "بالاترین یک سال", "Jahreshoch", "1 yıllık en yüksek"),
    "low365": ("1-year low", "پایین‌ترین یک سال", "Jahrestief", "1 yıllık en düşük"),
    "chart30": ("Past 30 days", "۳۰ روز گذشته", "Letzte 30 Tage", "Son 30 gün"),
    "chart365": ("Past year", "یک سال گذشته", "Letztes Jahr", "Son bir yıl"),
    "conv": ("Converter", "تبدیل", "Rechner", "Çevirici"),
    "amount": ("Amount", "مقدار", "Menge", "Miktar"),
    "table": ("At the current price", "با قیمت فعلی", "Zum aktuellen Preis", "Güncel fiyatla"),
    "months": ("Month by month", "ماه به ماه", "Monat für Monat", "Ay ay"),
    "more": ("More prices", "قیمت‌های دیگر", "Weitere Preise", "Diğer fiyatlar"),
    "note": ("A reference price, not an offer to trade. This page is rebuilt during the day, so check the time above.", "این قیمت فقط مرجع است، نه پیشنهاد معامله. این صفحه در طول روز بازسازی می‌شود؛ ساعت بالا را ببینید.", "Ein Referenzpreis, kein Handelsangebot. Die Seite wird tagsüber neu erstellt; beachten Sie die Uhrzeit oben.", "Referans fiyattır, işlem teklifi değildir. Sayfa gün içinde yenilenir; yukarıdaki saate bakın."),
    "embed": ("Show this price on your site", "این قیمت را در سایت خود نشان دهید", "Diesen Preis auf Ihrer Seite zeigen", "Bu fiyatı sitenizde gösterin"),
}

GREGORIAN = {
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
    "de": ("Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."),
    "tr": ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"),
}
JALALI = ("فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند")
FA_DIGITS = str.maketrans("0123456789,.", "۰۱۲۳۴۵۶۷۸۹٬٫")


def path():
    return os.environ.get("RATES_JSON") or os.path.join(ROOT, "data", "rates.json")


def load():
    if not os.path.isfile(path()):
        return None
    with open(path(), encoding="utf-8") as f:
        return json.load(f)


DATA = load()


def spans(values):
    return "".join('<span data-l="%s">%s</span>' % (lang, v) for lang, v in zip(LANGS, values))


def label(key):
    return spans(LABELS[key])


def number(value, lang):
    s = format(round(value), ",")
    return s.translate(FA_DIGITS) if lang == "fa" else s.replace(",", ".") if lang in ("de", "tr") else s


def numbers(value):
    return spans([number(value, lang) for lang in LANGS])


def jalali(year, month, day):
    offsets = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    leap = year + 1 if month > 2 else year
    days = 355666 + 365 * year + (leap + 3) // 4 - (leap + 99) // 100 + (leap + 399) // 400 + day + offsets[month - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def date(value, lang):
    if lang == "fa":
        y, m, d = jalali(value.year, value.month, value.day)
        return "%s %s %s" % (str(d).translate(FA_DIGITS), JALALI[m - 1], str(y).translate(FA_DIGITS))
    return "%d %s %d" % (value.day, GREGORIAN[lang][value.month - 1], value.year)


def dates(value):
    return spans([date(value, lang) for lang in LANGS])


def updated():
    utc = datetime.datetime.strptime(DATA["updatedAt"], "%Y-%m-%dT%H:%M:%SZ")
    return utc + datetime.timedelta(hours=3, minutes=30)


def clock():
    t = updated()
    stamp = "%02d:%02d" % (t.hour, t.minute)
    values = ["%s، %s" % (date(t, lang), stamp.translate(FA_DIGITS)) if lang == "fa" else "%s, %s" % (date(t, lang), stamp) for lang in LANGS]
    return '<time datetime="%s">%s</time>' % (DATA["updatedAt"], spans(values))


def current(code):
    row = DATA["rates"][code]
    return row["sell"] if row.get("sell") is not None else row["price"]


def series(code, days):
    since = updated().date() - datetime.timedelta(days=days)
    return [(datetime.date.fromisoformat(d), p) for d, p in DATA["history"][code] if datetime.date.fromisoformat(d) > since]


def chart(points):
    values = [p for _, p in points]
    low, high = min(values), max(values)
    span = high - low or 1
    line = " ".join("%.1f,%.1f" % (i * 600 / max(len(values) - 1, 1), 190 - (v - low) * 180 / span) for i, v in enumerate(values))
    return ('<svg class="rchart" viewBox="0 0 600 200" preserveAspectRatio="none" aria-hidden="true" dir="ltr"><polyline points="%s"/></svg>' % line
            + '<p class="raxis" dir="ltr"><bdi>%s</bdi><bdi>%s</bdi></p>' % (dates(points[0][0]), dates(points[-1][0])))


def stat(key, value):
    return "<div><dt>%s</dt><dd>%s</dd></div>" % (label(key), numbers(value))


def row(head, value):
    return '<tr><th scope="row">%s</th><td>%s</td></tr>' % (head, numbers(value))


def stats(code, days):
    values = [p for _, p in series(code, days)] + [current(code)]
    kind = "30" if days == 30 else "365"
    rate = DATA["rates"][code]
    split = "".join(stat(k, rate[k]) for k in ("buy", "sell") if rate.get(k) is not None)
    return '<dl class="rstats">%s%s%s</dl>' % (split, stat("high" + kind, max(values)), stat("low" + kind, min(values)))


def converter(code, amount):
    price = current(code)
    return ('<div class="rconv" data-rate="%r"><label><span>%s</span><input type="number" min="0" step="any" inputmode="decimal" value="%d"></label>' % (price, label("amount"), amount)
            + '<p><output>%s</output> %s</p></div>' % (numbers(amount * price), label("toman")))


def amounts(code, amount):
    price = current(code)
    values = sorted(set(AMOUNTS) | {amount})
    body = "".join(row(numbers(a), a * price) for a in values)
    return '<table class="rtable"><tbody>%s</tbody></table>' % body


def monthly(code):
    tables = []
    for lang in LANGS:
        last = {}
        for d, p in series(code, 365):
            last[jalali(d.year, d.month, d.day)[:2] if lang == "fa" else (d.year, d.month)] = (d, p)
        body = "".join(row(dates(d), p) for d, p in reversed(list(last.values())))
        tables.append('<table class="rtable"><tbody>%s</tbody></table>' % body)
    return spans(tables)


def section(key, inner):
    return '<div class="sec"><h2>%s</h2>%s</div>' % (label(key), inner)


def links(skip):
    items = [('/' + slug, p["h1"]) for slug, p in PAGES.items() if slug != skip]
    if skip != GUIDE:
        items.append(("/" + GUIDE, ("Dollar rate in Tehran", "قیمت دلار تهران", "Dollarkurs in Teheran", "Tahran'da dolar kuru")))
    return '<ul class="rlinks">%s</ul>' % "".join('<li><a href="%s">%s</a></li>' % (href, spans(name)) for href, name in items)


def block(slug, code, amount, days):
    price = current(code)
    parts = [
        '<p class="rprice"><b>%s</b> %s</p>' % (numbers(price * amount if slug == "100-dollars-to-toman" else price), label("toman")),
        '<p class="rtime">%s %s (%s)</p>' % (label("asof"), clock(), label("tehran")),
        ('<p class="rtime">%s</p>' % label("per1") if slug == "100-dollars-to-toman" else "") + stats(code, days),
        section("chart30" if days == 30 else "chart365", chart(series(code, days))),
        section("conv", converter(code, amount)),
        section("table", amounts(code, amount)),
    ]
    if days == 365:
        parts.append(section("months", monthly(code)))
    parts.append('<p class="rnote">%s</p>' % label("note"))
    return '<div class="rate">%s</div>' % "".join(parts)


def snippet():
    urls = ["https://gheymatapp.com/embed/dollar%s" % ("" if lang == "en" else "-" + lang) for lang in LANGS]
    code = '&lt;iframe src="%s" width="320" height="170" loading="lazy" title="Gheymat AI"&gt;&lt;/iframe&gt;'
    code = [code % url + '\n&lt;a href="https://gheymatapp.com%s/%s"&gt;Gheymat AI&lt;/a&gt;' % ("" if lang == "en" else "/" + lang, GUIDE) for lang, url in zip(LANGS, urls)]
    return '<pre class="rembed" dir="ltr"><code>%s</code></pre>' % spans(code)


def article(slug, template):
    page = PAGES[slug]
    main = ('<main id="main">\n<section class="pg"><div class="wrap"><div class="kicker">%s</div><h1>%s</h1>' % (label("kicker"), spans(page["h1"]))
            + block(slug, page["code"], page["amount"], page["days"])
            + section("more", links(slug))
            + "</div></section>\n</main>")
    final = re.search(r'<section class="final">.*?</section>', template, flags=re.S).group(0)
    main = main.replace("</main>", final + "\n</main>")
    out = re.sub(r'<main id="main">.*</main>', lambda _: main, template, flags=re.S)
    return out


def guide(template):
    inner = block(GUIDE, "usd", 100, 30) + section("more", links(GUIDE)) + section("embed", snippet())
    head = '<h1>%s</h1>' % spans(GUIDE_H1)
    template = re.sub(r'<div class="kicker">.*?</div>', lambda _: '<div class="kicker">%s</div>' % label("kicker"), template, count=1, flags=re.S)
    return re.sub(r"<h1>.*?</h1>", lambda _: head + inner, template, count=1, flags=re.S)


def widget(lang):
    i = LANGS.index(lang)
    name = NAMES["usd"][i]
    t = updated()
    stamp = "%s, %02d:%02d" % (date(t, lang), t.hour, t.minute)
    stamp = stamp.replace(",", "،").translate(FA_DIGITS) if lang == "fa" else stamp
    stamp = "%s (%s)" % (stamp, LABELS["tehran"][i])
    home = "https://gheymatapp.com/%s" % ("" if lang == "en" else lang + "/")
    return ('<!DOCTYPE html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>%s</title>'
            "<style>:root{color-scheme:light dark}body{margin:0;padding:16px;font:16px system-ui,sans-serif;text-align:center}b{font-size:32px}p{margin:4px 0}a{color:inherit}</style></head>"
            '<body><p>%s</p><p><b>%s</b> %s</p><p>%s</p><p><a href="%s" target="_blank" rel="noopener">%s</a></p></body></html>'
            % (lang, "rtl" if lang == "fa" else "ltr", name, name, number(current("usd"), lang), LABELS["toman"][i], stamp, home, "قیمت" if lang == "fa" else "Gheymat AI"))


def clean(points):
    return [[datetime.date.fromisoformat(p["date"]).isoformat(), p["price"]] for p in points if positive(p.get("price"))]


def positive(value):
    return type(value) in (int, float) and 0 < value < float("inf")


def get(url, key):
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": "gheymat-site-build"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch(key):
    latest = get(API + "/rates", key)
    by_code = {r["code"]: r for r in latest["rates"]}
    if any(by_code[c]["quote"] != "toman" or by_code[c]["unit"] not in (None, 1) for c in CODES):
        raise SystemExit("unexpected quote or unit, refusing to publish")
    data = {
        "updatedAt": latest["updatedAt"],
        "rates": {c: {k: by_code[c].get(k) if positive(by_code[c].get(k)) else None for k in ("buy", "sell", "price")} for c in CODES},
        "history": {c: clean(get("%s/history/%s?days=365" % (API, c), key)["points"]) for c in CODES},
    }
    oldest = (datetime.date.fromisoformat(data["updatedAt"][:10]) - datetime.timedelta(days=20)).isoformat()
    for code, quote in HERO.items():
        row = by_code.get(code)
        if code in CODES or not row or row.get("quote") != quote or row.get("unit") not in (None, 1):
            continue
        if not positive(row.get("sell") if row.get("sell") is not None else row.get("price")):
            continue
        try:
            points = clean(get("%s/history/%s?days=365" % (API, code), key)["points"])
        except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
            continue
        if points and points[0][0] < data["updatedAt"][:10] and points[-1][0] >= oldest:
            data["rates"][code] = {k: row.get(k) if positive(row.get(k)) else None for k in ("buy", "sell", "price")}
            data["history"][code] = points
    datetime.datetime.strptime(data["updatedAt"], "%Y-%m-%dT%H:%M:%SZ")
    if not all(data["history"][c] and positive(data["rates"][c]["sell"] or data["rates"][c]["price"]) for c in CODES):
        raise SystemExit("missing price or history, refusing to publish")
    os.makedirs(os.path.dirname(path()), exist_ok=True)
    with open(path(), "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("fetched %d codes, updated %s" % (len(data["rates"]), data["updatedAt"]))


if __name__ == "__main__":
    fetch(os.environ["GHEYMAT_API_KEY"])
