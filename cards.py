import re

import hero
import rates
from rates import label, numbers, sand, spans

MARKER = re.compile(r"<!--card:(\w+):(\d+)-->")
AMOUNTS = {"gram": (1, 5, 10, 50), "emami": (1, 2, 5, 10), "rial": (1000, 10000, 100000, 1000000)}
RIAL = ("Rial", "ریال", "Rial", "Rial")
FLAG = ' class="cv-flag"><img src="img/flags/%s.svg" alt="" width="300" height="157" loading="eager" fetchpriority="high">'
EXAMPLE = ("Example price", "قیمت نمونه", "Beispielpreis", "Örnek fiyat")
SWAP = ("Swap", "جابه‌جا کن", "Tauschen", "Değiştir")
TOMAN = ("Toman", "تومان", "Toman", "Toman")


def spark(points):
    low, high = min(points), max(points)
    step = max(1, len(points) // 90)
    points = points[::-1][::step][::-1]
    line = "L".join("%.1f %.1f" % (i / (len(points) - 1) * 600, 150 - (p - low) / ((high - low) or 1) * 130) for i, p in enumerate(points))
    return '<span class="cv-line">%s<svg viewBox="0 0 600 170" preserveAspectRatio="none" aria-hidden="true"><path d="M%s"/></svg></span>' % (sand(line, 600, 170), line)


def field(name, body):
    return '<label class="cv-f"><span>%s</span>%s</label>' % (spans(name), body)


def card(code, amount):
    data = rates.DATA or hero.sample()
    side = chart = ""
    if code == "rial":
        price, name = 0.1, RIAL
    else:
        if code not in data["rates"]:
            return ""
        price, flag, name = hero.value(data, code), *hero.ROWS[code][2:4]
        points = hero.daily(data["history"][code], hero.today(data) - hero.datetime.timedelta(days=1)) + [price]
        when = "%s %s (%s)" % (label("asof"), rates.clock(), label("tehran")) if rates.DATA else spans(EXAMPLE)
        side = '<div class="cv-now"><p%s</p><p class="cv-price"><b data-now>%s</b> %s</p><p class="cv-when">%s</p></div>' % ((FLAG % flag if flag else ">") + spans(name), numbers(price), label("toman"), when)
        chart = spark(points) if len(points) > 1 else ""
    chips = "".join('<button type="button" data-amount="%d">%s</button>' % (a, numbers(a)) for a in AMOUNTS.get(code, rates.AMOUNTS))
    form = ('<div class="cv-form">' + field(name, '<input type="text" inputmode="decimal" autocomplete="off" value="%d" data-from>' % amount)
            + '<button type="button" class="cv-swap"><svg class="lu" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4"/></svg><span class="sr">%s</span></button>' % spans(SWAP)
            + field(TOMAN, '<input type="text" inputmode="decimal" autocomplete="off" value="%s" data-to>' % ("%d" % round(amount * price)))
            + '<div class="cv-chips">%s</div></div>' % chips)
    return '<div class="cv paint paint-still cv-%s%s" data-code="%s" data-price="%r"%s>%s%s%s</div>' % (code, "" if side else " cv-one", code, price, " data-live" if rates.DATA and side else "", side, form, chart)


def fill(source):
    return MARKER.sub(lambda m: card(m.group(1), int(m.group(2))), source)
