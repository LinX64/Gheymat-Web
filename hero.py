import datetime
import json
import math

import rates
from rates import LANGS, spans

ROWS = {
    "usd": ("currencies", "USD", "us", ("US dollar", "دلار آمریکا", "US-Dollar", "ABD doları")),
    "eur": ("currencies", "EUR", "eu", ("Euro", "یورو", "Euro", "Euro")),
    "aed": ("currencies", "AED", "ae", ("UAE dirham", "درهم امارات", "VAE-Dirham", "BAE dirhemi")),
    "gbp": ("currencies", "GBP", "gb", ("British pound", "پوند انگلیس", "Britisches Pfund", "İngiliz sterlini")),
    "try": ("currencies", "TRY", "tr", ("Turkish lira", "لیر ترکیه", "Türkische Lira", "Türk lirası")),
    "gram": ("gold", "18K", None, ("Gold 18k", "طلای ۱۸ عیار", "Gold 18 Karat", "18 ayar altın")),
    "emami": ("coins", "EMAMI", None, ("Emami coin", "سکه امامی", "Emami-Münze", "Emami sikkesi")),
    "btc": ("crypto", "BTC", None, ("Bitcoin", "بیت‌کوین", "Bitcoin", "Bitcoin")),
    "eth": ("crypto", "ETH", None, ("Ethereum", "اتریوم", "Ethereum", "Ethereum")),
}


def sample():
    base = {"usd": (265200, 0.9, 191000), "eur": (294800, 0.5, 236000), "aed": (72200, 0.6, 52000), "gbp": (341600, -0.3, 270000), "try": (7520, -0.8, 7900), "gram": (26136940, 0.4, 15400000), "emami": (261000000, 0.7, 160000000), "btc": (98400, 0.7, 61000), "eth": (600379000, 1.6, 420000000)}
    end = datetime.date(2026, 12, 15)
    data = {"updatedAt": "2026-12-15T12:00:00Z", "rates": {}, "history": {}}
    for code, (price, change, start) in base.items():
        points = []
        for i in range(364, 0, -1):
            f = 1 - i / 364
            points.append([(end - datetime.timedelta(days=i)).isoformat(), round(start * (price / (1 + change / 100) / start) ** f * (1 + (0.025 * math.sin(i / 7) + 0.008 * math.sin(i / 2.3)) * min(1, i / 60)))])
        points[-1][1] = round(price / (1 + change / 100))
        data["rates"][code] = {"buy": None, "sell": price, "price": None}
        data["history"][code] = points
    return data


def value(data, code):
    row = data["rates"][code]
    return row["sell"] if row.get("sell") is not None else row["price"]


def today(data):
    utc = datetime.datetime.strptime(data["updatedAt"], "%Y-%m-%dT%H:%M:%SZ")
    return (utc + datetime.timedelta(hours=3, minutes=30)).date()


def daily(points, last):
    known = {d: p for d, p in points if d <= last.isoformat()}
    if not known:
        return []
    first = max(datetime.date.fromisoformat(min(known)), last - datetime.timedelta(days=364))
    current = known[max(d for d in known if d <= first.isoformat())]
    out = []
    for i in range((last - first).days + 1):
        current = known.get((first + datetime.timedelta(days=i)).isoformat(), current)
        out.append(current)
    return out


def feed(data):
    return {"updatedAt": data["updatedAt"], "rates": {code: value(data, code) for code in data["rates"]},
            "buy": {code: row["buy"] for code, row in data["rates"].items() if row.get("buy") is not None and row.get("sell") is not None}}


def store(data, image):
    real = data is not None
    data = data or sample()
    last = today(data) - datetime.timedelta(days=1)
    body = dict(feed(data), example=not real, last=last.isoformat(),
                history={code: daily(points, last) for code, points in data["history"].items()},
                flags={flag: image("img/flags/%s.png" % flag) for flag in sorted({row[2] for row in ROWS.values() if row[2]} | {"ir"})})
    return '<script type="application/json" id="homeData">%s</script>' % json.dumps(body, separators=(",", ":")).replace("</", "<\\/")


def prices(data):
    if not data:
        return ""
    unit = {"toman": rates.LABELS["toman"], "usd": ("US dollars", "دلار آمریکا", "US-Dollar", "ABD doları")}
    items = "".join("<li>%s: %s %s</li>" % (spans(ROWS[code][3]), rates.numbers(value(data, code)), spans(unit[rates.HERO[code]])) for code in ROWS if code in data["rates"])
    return '<ul class="h-static">%s</ul>' % items
