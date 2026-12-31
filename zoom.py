import re

from rates import grain, numbers, sand, spans

def plot(grains, svg):
    return '<span class="zplot">%s%s</span>' % (grains, svg)


MARKER = re.compile(r"<!--zoom:(\w+)-->")
ICONS = {
    "spark": '<path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"/>',
    "up": '<path d="M7 17 17 7M8 7h9v9"/>',
    "down": '<path d="m7 7 10 10M17 8v9H8"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "bell": '<path d="M10.268 21a2 2 0 0 0 3.464 0"/><path d="M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326"/>',
    "gem": '<path d="M10.5 3 8 9l4 13 4-13-2.5-6M17 3a2 2 0 0 1 1.6.8l3 4a2 2 0 0 1 .013 2.382l-7.99 10.986a2 2 0 0 1-3.247 0l-7.99-10.986A2 2 0 0 1 2.4 7.8l2.998-3.997A2 2 0 0 1 7 3zM2 9h20"/>',
    "coin": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/>',
    "swap": '<path d="M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4"/>',
    "send": '<path d="M12 19V5M5 12l7-7 7 7"/>',
    "star": '<path d="m12 2.5 2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.3l-5.8 3.1 1.1-6.5-4.7-4.6 6.5-.9z"/>',
    "car": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
    "drop": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
}
USD = ("US dollar", "دلار آمریکا", "US-Dollar", "ABD doları")
EUR = ("Euro", "یورو", "Euro", "Euro")
AED = ("UAE dirham", "درهم امارات", "VAE-Dirham", "BAE dirhemi")
GBP = ("British pound", "پوند انگلیس", "Britisches Pfund", "İngiliz sterlini")
GRAM = ("Gold 18k", "طلای ۱۸ عیار", "Gold 18K", "18 ayar altın")
EMAMI = ("Emami coin", "سکهٔ امامی", "Emami-Münze", "Emami sikkesi")
TOMAN = ("toman", "تومان", "Toman", "toman")
TODAY = ("Today's brief", "خلاصه امروز", "Heutiger Überblick", "Günün özeti")
AI = ("AI", "هوش مصنوعی", "KI", "AI")
HEAD = ("Dollar firm on steady dealer demand.", "دلار با تقاضای پایدار صرافی‌ها قوی است.", "Dollar fest bei stabiler Händlernachfrage.", "Dolar, istikrarlı talep ile güçlü.")
TAIL = ("Gold and coins follow the dollar.", "طلا و سکه دنبال دلار می‌روند.", "Gold und Münzen folgen dem Dollar.", "Altın ve sikkeler doları izliyor.")
NEWS = ("News", "اخبار", "Nachrichten", "Haberler")
STORIES = (
    ("up", ("Dealer demand is firm", "تقاضای صرافی‌ها قوی است", "Händlernachfrage bleibt fest", "Döviz bürosu talebi güçlü"), ("Dollar up", "افزایش دلار", "Dollar steigt", "Dolar yükseldi")),
    ("down", ("Pound slips on Friday", "پوند جمعه افت کرد", "Pfund gibt am Freitag nach", "Sterlin cuma günü geriledi"), ("Pound down", "کاهش پوند", "Pfund fällt", "Sterlin düştü")),
    ("up", ("Gold follows the dollar", "طلا دنبال دلار می‌رود", "Gold folgt dem Dollar", "Altın doları izliyor"), ("Gold up", "افزایش طلا", "Gold steigt", "Altın yükseldi")),
)
WEEK = ("Next week", "هفته آینده", "Nächste Woche", "Gelecek hafta")
ESTIMATE = ("Estimate", "برآورد", "Schätzung", "Tahmin")
HIT = ("75% hit rate", "نرخ موفقیت ۷۵٪", "75 % Trefferquote", "%75 isabet oranı")
VERDICT = ("Forecast verdict", "نتیجه پیش‌بینی", "Prognose-Check", "Tahmin sonucu")
LANDED = ("Landed in range", "داخل بازه نشست", "In der Spanne gelandet", "Aralıkta kaldı")
LEFT = ("US dollar left its range", "دلار از بازه‌اش بیرون رفت", "US-Dollar hat die Spanne verlassen", "ABD doları aralığından çıktı")
ABOVE = ("272,300, above the likely range", "۲۷۲٬۳۰۰، بالاتر از بازه محتمل", "272.300, über der wahrscheinlichen Spanne", "272.300, olası aralığın üstünde")
QUESTION = ("Will the dollar go up this week?", "دلار این هفته بالا می‌رود؟", "Steigt der Dollar diese Woche?", "Dolar bu hafta yükselir mi?")
GOLD = ("How did gold do today?", "طلا امروز چطور بود؟", "Wie lief Gold heute?", "Altın bugün nasıldı?")
ASK = ("Ask about any rate", "درباره هر نرخی بپرس", "Frag nach einem Kurs", "Bir kur sorun")
CAD = ("Canadian dollar", "دلار کانادا", "Kanadischer Dollar", "Kanada doları")
COMPARE = ("Compare", "مقایسه", "Vergleichen", "Karşılaştır")
MAP = ("Market map", "نقشه بازار", "Marktkarte", "Piyasa haritası")
FAVOURITES = ("Favourites", "علاقه‌مندی‌ها", "Favoriten", "Favoriler")
OVER = ("Dollar above 270,000", "دلار بالاتر از ۲۷۰٬۰۰۰", "Dollar über 270.000", "Dolar 270.000 üstünde")
MOVES = ("Gold moves 2% today", "طلا امروز ۲٪ تغییر می‌کند", "Gold bewegt sich heute um 2 %", "Altın bugün %2 hareket ederse")
COIN = ("Emami above 265,000,000", "امامی بالاتر از ۲۶۵ میلیون", "Emami über 265.000.000", "Emami 265.000.000 üstünde")
AWAY = ("1.8% away", "۱٫۸٪ تا هدف", "noch 1,8 %", "%1,8 kaldı")
TOGO = ("1.2% to go", "۱٫۲٪ مانده", "noch 1,2 %", "%1,2 kaldı")
NEAR = ("1.9% away", "۱٫۹٪ تا هدف", "noch 1,9 %", "%1,9 kaldı")
CARS = ("Cars", "خودرو", "Autos", "Otomobiller")
IKCO = ("Iran Khodro", "ایران خودرو", "Iran Khodro", "Iran Khodro")
SAIPA = ("Saipa", "سایپا", "Saipa", "Saipa")
DENA = ("Dena Plus MT6", "دنا پلاس MT6", "Dena Plus MT6", "Dena Plus MT6")
SHAHIN = ("Shahin automatic G", "شاهین اتوماتیک G", "Shahin Automatik G", "Shahin otomatik G")
TARA = ("Tara automatic V4", "تارا اتوماتیک V4", "Tara Automatik V4", "Tara otomatik V4")
WORLD = ("World prices", "قیمت‌های جهانی", "Weltmarktpreise", "Dünya fiyatları")
SILVER = ("Silver", "نقره", "Silber", "Gümüş")
BRENT = ("Brent oil", "نفت برنت", "Brent-Öl", "Brent petrol")
GAS = ("Natural gas", "گاز طبیعی", "Erdgas", "Doğal gaz")
PRACTICE = ("Practice", "تمرین", "Üben", "Alıştırma")
NOT_REAL = ("Not real money", "پول واقعی نیست", "Kein echtes Geld", "Gerçek para değil")
TARGET = ("Target", "هدف", "Ziel", "Hedef")
WRONG = ("Wrong", "نادرست", "Falsch", "Geçersiz")
COUNT = ("4 rising, 1 falling", "۴ بالا، ۱ پایین", "4 steigend, 1 fallend", "4 yükselen, 1 düşen")
EXAMPLE = ("Example data", "دادهٔ نمونه", "Beispieldaten", "Örnek veri")
LINE = "M0 92 20 84 38 88 58 70 78 74 98 58 118 62 138 44 158 52 178 38 200 42"
RISE = "M0 128 24 118 46 122 70 100 96 104 122 82 150 86 176 58 204 64 232 36 262 42 290 18 320 22"


def icon(name, cls="zi"):
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (cls, ICONS[name])


def flag(code):
    return '<img class="zf" src="img/flags/%s.png" alt="" width="40" height="40" loading="lazy">' % code


def change(value, way="up"):
    mark = "▲" if way == "up" else "▼"
    return '<em class="z-%s"><bdi>%s %s</bdi></em>' % (way, mark, spans(("%s%%" % value, "%s٪" % value.translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")), "%s %%" % value.replace(".", ","), "%%%s" % value.replace(".", ","))))


def head(title, end="", lead=""):
    return '<div class="zh">%s<b>%s</b>%s</div>' % (lead, spans(title), end)


def row(lead, title, sub="", end=""):
    return '<div class="zr">%s<span class="zt"><b>%s</b>%s</span>%s</div>' % (lead, spans(title), "<small>%s</small>" % sub if sub else "", end)


def price(value, move):
    return '<span class="ze"><b>%s</b>%s</span>' % (numbers(value), move)


def span_range():
    return '<p class="zv"><mark>%s – %s</mark></p>' % (numbers(262000), numbers(271000))


def example():
    return '<small class="zx">%s</small>' % spans(EXAMPLE)


def brief():
    return '<div class="z paint paint-gold">%s<p>%s<br>%s</p></div>' % (head(TODAY, "<em>%s</em>" % spans(AI), icon("spark")), spans(HEAD), spans(TAIL))


def news():
    return '<div class="z">%s%s</div>' % (head(NEWS), "".join(row('<i class="zc z-%s">%s</i>' % (way, icon(way)), title, end='<em class="z-%s">%s</em>' % (way, spans(tag))) for way, title, tag in STORIES))


def week():
    return ('<div class="z paint paint-indigo">%s%s<small>%s</small>%s%s</div>'
            % (head(WEEK, "<em>%s</em>" % spans(ESTIMATE)), span_range(), spans(HIT), plot(sand(LINE, 400, 130) + grain([(200, 42), (400, 8), (400, 84)], 400, 130, "sand sand-cone"), '<svg class="zl" viewBox="0 0 400 130" aria-hidden="true"><path class="draw" pathLength="1" d="%s"/><path class="mid" d="M200 42 400 46"/><circle class="dot" cx="200" cy="42" r="6"/></svg>' % LINE), example()))


def verdict():
    return ('<div class="z">%s<p class="zv">%s <small>%s</small></p><div class="zg"><i></i></div><div class="zs"><span>%s</span><span>%s</span></div>%s</div>'
            % (head(VERDICT, '<em class="z-up">%s%s</em>' % (icon("check"), spans(LANDED))), numbers(265200), spans(TOMAN), numbers(262000), numbers(271000), example()))


def note():
    return '<div class="z z-note">%s%s</div>' % (row('<i class="zc z-bell">%s</i>' % icon("bell"), LEFT, spans(ABOVE)), example())


def ask():
    return '<div class="z z-ask"><i class="orb"></i><span class="zq">%s%s</span><span class="zq">%s%s</span><span class="zb">%s<i>%s</i></span></div>' % (icon("spark"), spans(QUESTION), icon("spark"), spans(GOLD), spans(ASK), icon("send"))


DOLLAR_ALERT = ("Dollar alert", "هشدار دلار", "Dollar-Warnung", "Dolar uyarısı")
LEFT = ("4,800 to go", "۴٬۸۰۰ مانده", "noch 4.800", "4.800 kaldı")
NOW_AT = ("Now", "اکنون", "Jetzt", "Şimdi")
GOAL = ("Target", "هدف", "Ziel", "Hedef")


def alerts():
    return '<div class="z">%s%s%s%s</div>' % (row(flag("us"), OVER, spans(AWAY), icon("bell")), row('<i class="zc z-au">%s</i>' % icon("gem"), MOVES, spans(TOGO), icon("bell")), row('<i class="zc z-au">%s</i>' % icon("coin"), COIN, spans(NEAR), icon("bell")), example())


def nearest():
    return ('<div class="z paint paint-coral">%s<p class="zv"><mark>%s</mark></p><span class="zplot">%s<svg class="zl" viewBox="0 0 320 140" aria-hidden="true"><path class="draw" pathLength="1" d="M0 112 24 106 48 110 72 98 96 102 120 90 144 94 168 78 192 74"/><path class="zto" d="M192 74 288 28"/><circle cx="192" cy="74" r="6"/><circle class="zring" cx="288" cy="28" r="9"/><circle cx="288" cy="28" r="3"/></svg></span><div class="zs"><span>%s %s</span><span>%s %s</span></div>%s</div>'
            % (head(DOLLAR_ALERT, "", icon("bell")), spans(LEFT), sand("M0 112 24 106 48 110 72 98 96 102 120 90 144 94 168 78 192 74", 320, 140), spans(NOW_AT), numbers(265200), spans(GOAL), numbers(270000), example()))


def compare():
    return ('<div class="z paint paint-violet">%s<span class="zplot">%s<svg class="zl" viewBox="0 0 320 140" aria-hidden="true"><path class="draw" pathLength="1" d="%s"/><path class="draw two" pathLength="1" d="M0 112 28 116 54 98 82 106 110 92 138 98 168 78 198 84 226 66 256 74 288 56 320 60"/></svg></span><div class="zs"><span><i class="k"></i>%s</span><span><i class="k two"></i>%s</span></div></div>'
            % (head(COMPARE), sand(RISE, 320, 140), RISE, spans(USD), spans(EUR)))


def tiles():
    cells = ((USD, "0.9", "up"), (CAD, "0.8", "up"), (EUR, "0.5", "up"), (AED, "0.6", "up"), (GBP, "0.1", "down"))
    return '<div class="z">%s<div class="zm">%s</div><p class="zcount z-violet">%s</p>%s</div>' % (head(MAP), "".join('<span class="t-%s"><b>%s</b>%s</span>' % (way, spans(name), change(move, way)) for name, move, way in cells), spans(COUNT), example())


def chart():
    return ('<div class="z paint paint-teal paint-still">%s<p class="zv"><mark>%s</mark> <small>%s</small></p>%s<span class="zplot">%s<svg class="zl" viewBox="0 0 320 140" aria-hidden="true"><path class="draw" pathLength="1" d="%s"/></svg></span>%s</div>'
            % (head(USD, "", flag("us")), numbers(265200), spans(TOMAN), change("0.9"), sand(RISE, 320, 140), RISE, example()))


def markets():
    return '<div class="z">%s%s%s%s%s</div>' % (
        row(flag("us"), USD, end=price(265200, change("0.9"))), row(flag("eu"), EUR, end=price(294800, change("0.5"))),
        row(flag("ae"), AED, end=price(72200, change("0.6"))), row('<i class="zc z-au">%s</i>' % icon("gem"), GRAM, end=price(26136940, change("0.8"))), example())


def convert():
    return '<div class="z z-conv paint paint-indigo">%s<i class="zc">%s</i>%s%s</div>' % (
        '<div class="zres">%s</div>' % row(flag("us"), USD, end='<span class="ze"><b>%s</b></span>' % numbers(100)), icon("swap"),
        '<div class="zres">%s</div>' % row(flag("ir"), TOMAN, end='<span class="ze"><mark>%s</mark></span>' % numbers(26520000)), example())


def favourites():
    return '<div class="z">%s%s%s%s%s</div>' % (head(FAVOURITES, icon("star", "zi z-star")), row(flag("us"), USD, end=price(265200, change("0.9"))), row(flag("eu"), EUR, end=price(294800, change("0.5"))), row(flag("ae"), AED, end=price(72200, change("0.6"))), example())


def cars():
    listed = ((DENA, IKCO, 3290000000), (SHAHIN, SAIPA, 3565000000), (TARA, IKCO, 3720000000))
    return '<div class="z">%s%s%s</div>' % (head(CARS, lead=icon("car")), "".join(row("", name, spans(maker), price(value, "<small>%s</small>" % spans(TOMAN))) for name, maker, value in listed), example())


def world():
    listed = (("coin", SILVER, "0.6", "down"), ("drop", BRENT, "1.6", "down"), ("flame", GAS, "3.2", "up"))
    return '<div class="z">%s%s%s</div>' % (head(WORLD), "".join(row('<i class="zc">%s</i>' % icon(mark), name, end=change(move, way)) for mark, name, move, way in listed), example())


def practice():
    return ('<div class="z paint paint-violet">%s<span class="zplot">%s<svg class="zl" viewBox="0 0 280 110" aria-hidden="true"><path class="mid" d="M0 12H280"/><path class="mid lo" d="M0 104H280"/><path class="draw" pathLength="1" d="%s"/></svg></span><div class="zs"><span class="z-up">%s</span><span class="z-down">%s</span></div></div>'
            % (head(PRACTICE, "<em>%s</em>" % spans(NOT_REAL)), sand(LINE, 280, 110), LINE, spans(TARGET), spans(WRONG)))


PERIODS = (("1W", "۱ه", "1W", "1H"), ("1M", "۱م", "1M", "1A"), ("3M", "۳م", "3M", "3A"), ("1Y", "۱س", "1J", "1Y"))
YEAR = "M0 168 22 160 40 164 62 150 84 156 104 138 124 142 146 146 168 120 190 126 212 112 234 118 256 92 278 98 300 84 322 88 344 58 366 64 388 40 410 48 432 26 454 34 480 30"


def history():
    return ('<div class="z z-bare"><p class="zv">%s <small>%s</small></p><span class="zplot">%s<svg class="zl" viewBox="0 0 480 190" aria-hidden="true"><path class="draw" pathLength="1" d="%s"/><circle class="dot" cx="480" cy="30" r="6"/></svg></span><div class="zper">%s</div>%s</div>'
            % (numbers(265200), spans(TOMAN), sand(YEAR, 480, 190), YEAR, "".join("<span%s>%s</span>" % (' class="on"' if i == 3 else "", spans(p)) for i, p in enumerate(PERIODS)), example()))


def exchange():
    side = '<div class="zside"><span>%s%s</span><b>%s</b></div>'
    return '<div class="z z-bare z-swap">%s<i class="zc">%s</i>%s%s</div>' % (side % (flag("eu"), spans(EUR), numbers(100)), icon("swap"), side % (flag("ir"), spans(TOMAN), numbers(29480000)), example())


CARDS = {"history": history, "exchange": exchange, "brief": brief, "news": news, "week": week, "verdict": verdict, "note": note, "ask": ask, "alerts": alerts, "nearest": nearest, "compare": compare, "map": tiles, "chart": chart, "markets": markets, "convert": convert, "favourites": favourites, "cars": cars, "world": world, "practice": practice}


def fill(source):
    return MARKER.sub(lambda m: '<div class="zoom reveal" aria-hidden="true">%s</div>' % CARDS[m.group(1)](), source)
