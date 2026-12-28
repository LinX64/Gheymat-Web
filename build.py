#!/usr/bin/env python3
import base64
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from html.parser import HTMLParser

import apidocs
import cards
import zoom
import hero
import rates

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(ROOT, "pages")
PUBLIC = os.path.join(ROOT, "public")
SITE = "https://gheymatapp.com"
APPSTORE = "https://apps.apple.com/app/id6823214886"
PLAY = "https://play.google.com/store/apps/details?id=com.gheymat.app"
LANGS = ["en", "fa", "de", "tr"]
VOID = {"meta", "link", "img", "input", "br", "hr", "area", "base", "col", "embed", "source", "track", "wbr"}
_IMG_HASH = {}


def light_variant(src):
    head, name = os.path.split(src)
    light = head + "/light/" + name
    return light if src.startswith("img/") and os.path.isfile(os.path.join(PUBLIC, light)) else None


def img_url(rel):
    if rel not in _IMG_HASH:
        with open(os.path.join(PUBLIC, rel), "rb") as f:
            _IMG_HASH[rel] = hashlib.sha256(f.read()).hexdigest()[:10]
    return "/%s?h=%s" % (rel, _IMG_HASH[rel])


def webp_srcset(webp, sizes, full):
    folder, stem = os.path.split(webp[:-5])
    found = [re.fullmatch(re.escape(stem) + r"\.(\d+)w\.webp", f) for f in os.listdir(os.path.join(PUBLIC, folder))]
    variants = sorted((int(m.group(1)), "%s/%s" % (folder, m.group(0))) for m in found if m)
    if not sizes or not variants:
        return ' srcset="%s"' % img_url(webp)
    cands = ["%s %dw" % (img_url(rel), w) for w, rel in variants] + ["%s %dw" % (img_url(webp), full)]
    return ' srcset="%s" sizes="%s"' % (", ".join(cands), sizes)


def minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r" ?([{};]) ?", r"\1", css)
    return css.replace(";}", "}").strip() + "\n"


WIDGET_IMAGES = ["img/wg-small.png", "img/wg-medium.png", "img/wg-lock-circle.png", "img/wg-lock-rect.png"]
FA_RE = re.compile(r"[؀-ۿ]")
LATIN_RE = re.compile(r"[A-Za-z]")

META = {
    "features": {
        "en": {"title": "Gheymat AI features: prices, charts and Pro AI", "desc": "Gheymat AI features: 36 currencies, gold and coins with the time of each rate, history since 2018, a converter and Pro AI. Free on iPhone and Android."},
        "fa": {"title": "امکانات «قیمت»: نرخ، نمودار و هوش مصنوعی پرو", "desc": "امکانات «قیمت»: ۳۶ ارز، طلا و سکه با ساعت هر نرخ، تاریخچه از ۱۳۹۷، مبدل و هوش مصنوعی پرو. رایگان برای آیفون و اندروید."},
    },
    "index": {
        "en": {
            "title": "Gheymat AI: Tehran dollar rate, gold and coin prices today",
            "desc": "Iran exchange rate app: Tehran dollar, gold and coin prices in toman or rial, with the time on every price. Free for iPhone and Android, works offline.",
            "ogt": "Gheymat AI",
            "ogd": "Dollar, gold and coin prices in Tehran. Always fresh, always with the time.",
        },
        "fa": {
            "title": "قیمت دلار، طلا و سکه امروز | Gheymat AI",
            "desc": "اپ قیمت: نرخ ارز و دلار آزاد تهران، طلا و سکه به تومان یا ریال، با ساعت هر نرخ. رایگان برای آیفون و اندروید، آفلاین هم کار می‌کند.",
            "ogt": "قیمت",
            "ogd": "قیمت دلار، طلا و سکه در تهران. همیشه به‌روز، هر قیمت با ساعتش.",
        },
    },
    "pro": {
        "en": {
            "title": "Gheymat AI Pro: price estimates, news and Pro tools",
            "desc": "Next-week estimates with a likely range, news that moves prices, Ask Gheymat and Pro tools like Records, Market map and Coin bubble.",
        },
        "fa": {
            "title": "قیمت پرو: پیش‌بینی قیمت دلار و حباب سکه",
            "desc": "برآورد هفتهٔ بعد با بازهٔ محتمل، خبرهایی که روی قیمت اثر می‌گذارند، رکوردها، نقشهٔ بازار و حباب سکه. همه در قیمت پرو، با اشتراک ماهانه یا سالانه.",
        },
    },
    "watch": {
        "en": {
            "title": "Gheymat AI for Apple Watch: rates on your wrist",
            "desc": "Your favourites, the rate and chart for any range up to a year, and complications on the watch face. The watch app is free.",
        },
        "fa": {
            "title": "قیمت ارز روی اپل واچ: نرخ‌ها روی مچت",
            "desc": "علاقه‌مندی‌هایت، نرخ و نمودار هر بازه تا یک سال و کامپلیکیشن صفحهٔ ساعت، همه روی مچت. اپ ساعت قیمت رایگان است و ساعت هر نرخ را هم نشان می‌دهد.",
        },
    },
    "about": {
        "en": {
            "title": "About Gheymat AI: Tehran dollar, gold and coin prices app",
            "desc": "Why Gheymat AI exists: an app for Tehran dollar, gold and coin prices with the time on every price, made by one independent developer. Read the story.",
        },
        "fa": {
            "title": "قیمت: درباره اپ قیمت دلار، طلا و سکه تهران",
            "desc": "چرا «قیمت» ساخته شد: اپ قیمت دلار، طلا و سکه تهران با ساعت کنار هر قیمت، ساختهٔ یک سازندهٔ مستقل. داستانش را بخوان.",
        },
    },
    "widgets": {
        "en": {
            "title": "Dollar price widget for iPhone and Android | Gheymat AI",
            "desc": "Put the Tehran dollar, gold and coin price on your iPhone Home Screen or Lock Screen, or on Android. Free widget, with the time of every price.",
        },
        "fa": {
            "title": "ویجت قیمت دلار روی صفحه گوشی، آیفون و اندروید | قیمت",
            "desc": "قیمت دلار، طلا و سکه را روی صفحه اصلی یا صفحه قفل آیفون و روی گوشی اندروید بیاور. ویجت رایگان با ساعت هر نرخ، برای مک و اپل واچ هم.",
        },
    },
    "privacy": {
        "en": {"title": "Gheymat AI Privacy Policy", "desc": "How Gheymat AI handles your data: what the app and this website collect, what stays on your device, and how to contact us with privacy questions."},
        "fa": {"title": "قیمت: سیاست حریم خصوصی", "desc": "اپ «قیمت» با داده‌های شما چطور رفتار می‌کند: اپ و این سایت چه چیزی جمع می‌کنند، چه چیزی روی دستگاه شما می‌ماند و چطور با ما تماس بگیرید."},
    },
    "api": {
        "en": {"title": "Gheymat data API: Iran rates, history, forecasts", "desc": "JSON API for 80+ rate codes: combined rates, cross-rates, daily history and next-week estimates, refreshed in Tehran market hours."},
        "fa": {"title": "API داده قیمت: نرخ‌ها، تاریخچه و پیش‌بینی", "desc": "API با خروجی JSON برای بیش از ۸۰ کد نرخ: نرخ‌های ترکیبی، متقاطع، تاریخچهٔ روزانه و برآورد هفتهٔ بعد، به‌روز در ساعت بازار تهران."},
    },
    "api-docs": {
        "en": {"title": "Gheymat data API docs: try it out (Swagger)", "desc": "Interactive Swagger UI for the Gheymat data API: browse every endpoint, add your key and send live requests from the page. OpenAPI 3.1."},
        "fa": {"title": "مستندات API داده قیمت: امتحان زنده (Swagger)", "desc": "Swagger UI تعاملی برای API داده «قیمت»: همهٔ نقاط دسترسی را ببینید، کلیدتان را بگذارید و درخواست زنده بفرستید. OpenAPI 3.1."},
    },
    "api-reference": {
        "en": {"title": "Gheymat data API reference (OpenAPI)", "desc": "Endpoints, fields, errors and rate limits of the Gheymat data API, with curl, Python and JavaScript examples and an OpenAPI 3.1 spec."},
        "fa": {"title": "مرجع API داده قیمت (OpenAPI)", "desc": "نقاط دسترسی، فیلدها، خطاها و سقف درخواست API داده «قیمت» با نمونه‌های curl، Python و JavaScript و مشخصات OpenAPI 3.1."},
    },
    "account": {
        "en": {"title": "Your Gheymat account", "desc": "Sign in to see your Gheymat data API key, usage, plan and allowed addresses."},
        "fa": {"title": "حساب شما | قیمت", "desc": "وارد شوید تا کلید API داده «قیمت»، مصرف، پلن و نشانی‌های مجازتان را ببینید."},
    },
    "api-success": {
        "en": {"title": "Your Gheymat API key", "desc": "Your payment is confirmed. Copy your Gheymat data API key now: it is shown only once."},
        "fa": {"title": "کلید API شما | قیمت", "desc": "پرداخت شما تأیید شد. کلید API داده «قیمت» را همین حالا کپی کنید؛ فقط یک بار نشان داده می‌شود."},
    },
    "terms": {
        "en": {"title": "Gheymat AI Terms of Use", "desc": "Terms of use for Gheymat AI and Gheymat Pro: how to use the app and its prices, subscriptions, limits of liability and how to contact us about the terms."},
        "fa": {"title": "قیمت: شرایط استفاده", "desc": "شرایط استفاده از اپ «قیمت» و قیمت پرو: نحوه استفاده از اپ و قیمت‌ها، اشتراک، محدودیت مسئولیت و راه تماس با ما درباره این شرایط."},
    },
    "download": {
        "en": {
            "title": "Download Gheymat AI for iPhone, iPad, Watch, Mac, Android",
            "desc": "Get Gheymat AI from the App Store or Google Play: iPhone, iPad, Apple Watch, Mac and Android. Tehran dollar, gold and coin prices, no ads.",
        },
        "fa": {
            "title": "دانلود قیمت برای آیفون، آیپد، ساعت، مک و اندروید",
            "desc": "«قیمت» را از اپ‌استور یا گوگل‌پلی بگیر: آیفون، آیپد، اپل واچ، مک و اندروید. نرخ دلار، طلا و سکه تهران، بدون تبلیغ.",
        },
    },
    "support": {
        "en": {"title": "Gheymat AI support: write to us", "desc": "Contact Gheymat AI support: send a question, feedback or a bug report about the app, widgets, the Apple Watch app or Gheymat Pro, and get a reply by email."},
        "fa": {"title": "قیمت: پشتیبانی و تماس", "desc": "تماس با پشتیبانی اپ «قیمت»: سؤال، پیشنهاد یا گزارش مشکل دربارهٔ اپ، ویجت، اپل واچ یا قیمت پرو را بفرست و جوابش را با ایمیل بگیر."},
    },
    "status": {
        "en": {"title": "Gheymat AI status: are the services working?", "desc": "Live status of Gheymat AI: app prices, data API, accounts, checkout and website, with 90 days of uptime and past incidents."},
        "fa": {"title": "وضعیت سرویس‌های قیمت", "desc": "وضعیت زندهٔ سرویس‌های «قیمت»: قیمت‌های اپ، API داده، حساب، پرداخت و سایت، با درصد دسترس‌پذیری ۹۰ روز و رخدادهای گذشته."},
    },
    "delete-account": {
        "en": {"title": "Delete your Gheymat AI account", "desc": "How to delete your Gheymat AI account and its data: in the app under Profile, or by a request on the web. What is deleted, what is kept and how long it takes."},
        "fa": {"title": "قیمت: حذف حساب کاربری", "desc": "راه حذف حساب «قیمت» و داده‌هایش: از داخل اپ در بخش پروفایل یا با درخواست در وب. چه چیزی پاک می‌شود، چه چیزی می‌ماند و چقدر طول می‌کشد."},
    },
    "faq": {
        "en": {"title": "Gheymat AI FAQ: questions and answers", "desc": "Answers to common questions about Gheymat AI: where prices come from, Gheymat Pro and subscriptions, deleting your account, widgets and the Apple Watch app."},
        "fa": {"title": "قیمت: سؤال‌های پرتکرار", "desc": "جواب سؤال‌های پرتکرار دربارهٔ اپ «قیمت»: منبع قیمت‌ها، قیمت پرو و اشتراک، حذف حساب، ویجت و اپل واچ. اگر جوابت نبود، برایمان بنویس."},
    },
    "toman-vs-rial": {
        "en": {"title": "Toman vs rial: what's the difference? | Gheymat AI", "desc": "Toman vs rial explained: 1 toman equals 10 rials. Learn how to convert in seconds, and switch between toman and rial in the free Gheymat AI app."},
        "fa": {"title": "تومان و ریال چه فرقی دارند؟ | قیمت", "desc": "فرق تومان و ریال به زبان ساده: ۱ تومان = ۱۰ ریال. یاد بگیر سریع تبدیل کنی و در اپ رایگان «قیمت» بین تومان و ریال جابه‌جا شوی."},
    },
    "dollar-rate-tehran": {
        "en": {"title": "Dollar rate in Tehran: free market vs official | Gheymat AI", "desc": "What the free-market dollar rate in Tehran is, buy vs sell price, why it differs from the official rate, and how Gheymat AI shows it with its time."},
        "fa": {"title": "قیمت دلار بازار آزاد تهران | قیمت", "desc": "نرخ دلار بازار آزاد تهران چیست؟ قیمت خرید و فروش، فرقش با نرخ رسمی و اینکه «قیمت» چطور دلار را با ساعت، نمودار و ویجت نشان می‌دهد."},
    },
    "free-market-vs-official-rate": {
        "en": {"title": "Free-market vs official rate in Iran | Gheymat AI", "desc": "Why Iran has a free-market rate and an official rate, which one families and traders abroad use, and which one Gheymat AI shows."},
        "fa": {"title": "نرخ بازار آزاد و نرخ رسمی ایران | قیمت", "desc": "چرا ایران هم نرخ بازار آزاد دارد هم نرخ رسمی، خانواده‌ها و تاجرهای خارج از ایران از کدام استفاده می‌کنند و «قیمت» کدام را نشان می‌دهد."},
    },
    "rial-to-aed": {
        "en": {"title": "Toman and rial to UAE dirham (AED) | Gheymat AI", "desc": "How to read toman and rial and convert to the UAE dirham (AED) for people and firms in Dubai, with a converter."},
        "fa": {"title": "تبدیل تومان و ریال به درهم امارات (AED) | قیمت", "desc": "چطور تومان و ریال را بخوانیم و به درهم امارات (AED) تبدیل کنیم، برای آدم‌ها و شرکت‌های دبی، همراه با تبدیل‌گر."},
    },
    "rial-to-try": {
        "en": {"title": "Toman and rial to Turkish lira (TRY) | Gheymat AI", "desc": "How to read toman and rial and convert to the Turkish lira (TRY) for people and firms in Istanbul, with a converter."},
        "fa": {"title": "تبدیل تومان و ریال به لیر ترکیه (TRY) | قیمت", "desc": "چطور تومان و ریال را بخوانیم و به لیر ترکیه (TRY) تبدیل کنیم، برای آدم‌ها و شرکت‌های استانبول، همراه با تبدیل‌گر."},
    },
    "compare": {
        "en": {"title": "Gheymat AI vs Mesghal, Alanchand and Chand | Compare", "desc": "Compare Iran price apps: Gheymat AI, Mesghal, Alanchand and Chand. AI estimates, ads, widgets, Apple Watch, history and price, side by side."},
        "fa": {"title": "مقایسه اپ «قیمت» با مثقال، الان‌چند و چند", "desc": "مقایسه اپ‌های قیمت ارز و طلا: قیمت، مثقال، الان‌چند و چند. برآورد هوش مصنوعی، تبلیغ، ویجت، اپل واچ، تاریخچه و قیمت، کنار هم."},
    },
    "mesghal-alternative": {
        "en": {"title": "Mesghal alternative with AI and no ads | Gheymat AI", "desc": "Looking for a Mesghal alternative? Gheymat AI adds AI price estimates, AI news and Ask Gheymat, with no ads. Compare the features side by side."},
        "fa": {"title": "جایگزین مثقال با هوش مصنوعی و بدون تبلیغ | قیمت", "desc": "دنبال جایگزین مثقال هستی؟ «قیمت» برآورد قیمت با هوش مصنوعی، خلاصهٔ خبر و «از قیمت بپرس» دارد، بدون تبلیغ. امکانات را کنار هم ببین."},
    },
    "blog": {
        "en": {"title": "Gheymat AI blog: reading Iran's prices", "desc": "Guides and notes from Gheymat AI: how to read the AI brief, the next-week estimate and Tehran's free-market prices."},
        "fa": {"title": "وبلاگ قیمت: خواندن قیمت‌های ایران", "desc": "راهنماها و یادداشت‌های «قیمت»: چطور خلاصهٔ هوش مصنوعی، برآورد هفتهٔ بعد و قیمت‌های بازار آزاد تهران را بخوانیم."},
    },
    "how-to-read-the-ai-brief": {
        "en": {"title": "How to read the AI brief and next-week estimate | Gheymat AI", "desc": "What Gheymat AI's brief, AI news lines, next-week range and hit rate mean, how to check past estimates, and how to use them without over-reading."},
        "fa": {"title": "خلاصهٔ هوش مصنوعی و برآورد هفتهٔ بعد را چطور بخوانیم | قیمت", "desc": "خلاصه، خبرهای یک‌خطی با هوش مصنوعی، بازهٔ هفتهٔ بعد و نرخ موفقیت در «قیمت» یعنی چه، چطور برآوردهای قبلی را چک کنیم و زیادی به آن‌ها تکیه نکنیم."},
    },
}
TRANSLATED_META = {
    "de": {
        "features": {"title": "Gheymat KI Funktionen: Preise, Diagramme und Pro-KI", "desc": "Funktionen von Gheymat KI: 36 Währungen, Gold und Münzen mit Uhrzeit jedes Kurses, Verlauf seit 2018, Umrechner und Pro-KI. Kostenlos auf iPhone und Android."},
        "index": {"title": "Gheymat KI: Dollar-, Gold- und Münzpreise in Teheran heute", "desc": "Dollarkurs in Teheran, Gold- und Münzpreise in Toman oder Rial, mit der Uhrzeit bei jedem Preis. Kostenlos für iPhone und Android, auch offline nutzbar.", "ogt": "Gheymat KI", "ogd": "Dollar-, Gold- und Münzpreise in Teheran. Immer aktuell, immer mit Uhrzeit."},
        "pro": {"title": "Gheymat Pro: Prognosen, Nachrichten und Pro-Tools", "desc": "Prognosen für die nächste Woche mit wahrscheinlicher Spanne, Nachrichten, die Preise bewegen, Ask Gheymat und Pro-Tools wie Rekorde und Market map."},
        "download": {"title": "Gheymat KI herunterladen: iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat KI im App Store oder bei Google Play laden: iPhone, iPad, Apple Watch, Mac und Android. Dollar-, Gold- und Münzpreise in Teheran, ohne Werbung."},
        "watch": {"title": "Gheymat KI für Apple Watch: Kurse am Handgelenk", "desc": "Deine Favoriten, Kurs und Diagramm für jeden Zeitraum bis zu einem Jahr und Komplikationen auf dem Ziffernblatt. Die Watch-App ist kostenlos."},
        "widgets": {"title": "Dollarkurs-Widget für iPhone und Android | Gheymat KI", "desc": "Dollar-, Gold- und Münzpreise aus Teheran auf iPhone-Startbildschirm, Sperrbildschirm oder Android-Handy. Kostenloses Widget mit Uhrzeit bei jedem Preis."},
        "about": {"title": "Über Gheymat KI: Dollar-, Gold- und Münzpreise in Teheran", "desc": "Warum es Gheymat KI gibt: Dollar-, Gold- und Münzpreise aus Teheran, mit Uhrzeit bei jedem Preis, von einem unabhängigen Entwickler. Lies die Geschichte."},
        "privacy": {"title": "Gheymat KI Datenschutzerklärung", "desc": "Wie Gheymat KI mit Ihren Daten umgeht: was die App und diese Website erfassen, was auf Ihrem Gerät bleibt und wie Sie uns bei Datenschutzfragen erreichen."},
        "api": {"title": "Gheymat Daten-API: Kurse, Verlauf, Prognosen", "desc": "JSON-API mit über 80 Kurscodes: kombinierte Kurse, Kreuzkurse, Tagesverlauf und Wochenprognosen, aktuell zu Teheraner Marktzeiten."},
        "api-docs": {"title": "Gheymat Daten-API: Doku zum Ausprobieren (Swagger)", "desc": "Interaktive Swagger UI für die Gheymat-Daten-API: alle Endpunkte ansehen, Schlüssel eintragen und Live-Anfragen von der Seite senden. OpenAPI 3.1."},
        "api-reference": {"title": "Gheymat Daten-API: Referenz (OpenAPI)", "desc": "Endpunkte, Felder, Fehler und Limits der Gheymat-Daten-API mit Beispielen in curl, Python und JavaScript sowie einer OpenAPI-3.1-Spezifikation."},
        "account": {"title": "Ihr Gheymat-Konto", "desc": "Melden Sie sich an, um Ihren Schlüssel der Gheymat-Daten-API, Nutzung, Tarif und erlaubte Adressen zu sehen."},
        "api-success": {"title": "Ihr Gheymat-API-Schlüssel", "desc": "Ihre Zahlung ist bestätigt. Kopieren Sie jetzt Ihren Schlüssel für die Gheymat-Daten-API: Er wird nur einmal angezeigt."},
        "terms": {"title": "Gheymat KI Nutzungsbedingungen", "desc": "Nutzungsbedingungen für Gheymat KI und Gheymat Pro: Nutzung der App und ihrer Preise, Abos, Haftungsbeschränkung und Kontakt bei Fragen zu diesen Bedingungen."},
        "support": {"title": "Gheymat KI Support: Hilfe, FAQ und Kontakt", "desc": "Hilfe zu Gheymat KI: Antworten auf häufige Fragen zu Preisen, Widgets, der Apple-Watch-App und Gheymat Pro sowie Kontakt zum Support."},
        "status": {"title": "Gheymat KI Status: Laufen die Dienste?", "desc": "Live-Status von Gheymat KI: App-Preise, Daten-API, Konten, Bezahlung und Website, mit Verfügbarkeit über 90 Tage und vergangenen Vorfällen."},
        "delete-account": {"title": "Gheymat KI-Konto löschen", "desc": "So löschen Sie Ihr Gheymat KI-Konto und seine Daten: in der App unter Profile oder per Anfrage im Web. Was gelöscht wird, was bleibt und wie lange es dauert."},
        "faq": {"title": "Gheymat KI FAQ: Fragen und Antworten", "desc": "Antworten auf häufige Fragen zu Gheymat KI: woher die Preise kommen, Gheymat Pro und Abos, Konto löschen, Widgets und die Apple-Watch-App."},
        "toman-vs-rial": {"title": "Toman und Rial: Was ist der Unterschied? | Gheymat KI", "desc": "Toman und Rial erklärt: 1 Toman sind 10 Rial. So rechnest du in Sekunden um und wechselst in der kostenlosen Gheymat KI-App zwischen Toman und Rial."},
        "dollar-rate-tehran": {"title": "Dollarkurs in Teheran: freier Markt und offiziell", "desc": "Was der Dollarkurs auf dem freien Markt in Teheran ist, Kauf- und Verkaufspreis, warum er vom offiziellen Kurs abweicht und wie Gheymat KI ihn zeigt."},
        "free-market-vs-official-rate": {"title": "Freier Markt und offizieller Kurs im Iran | Gheymat KI", "desc": "Warum der Iran einen freien Marktkurs und einen offiziellen Kurs hat, welchen Familien und Händler im Ausland nutzen und welchen Gheymat KI zeigt."},
        "rial-to-aed": {"title": "Toman und Rial in VAE-Dirham (AED) | Gheymat KI", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Dubai in VAE-Dirham (AED) um, auch in der kostenlosen Gheymat KI-App."},
        "rial-to-try": {"title": "Toman und Rial in türkische Lira (TRY) | Gheymat KI", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Istanbul in türkische Lira (TRY) um, auch in der kostenlosen Gheymat KI-App."},
        "compare": {"title": "Gheymat KI vs Mesghal, Alanchand, Chand | Vergleich", "desc": "Iran-Preis-Apps im Vergleich: Gheymat KI, Mesghal, Alanchand und Chand. KI-Prognosen, Werbung, Widgets, Apple Watch, Verlauf und Preis."},
        "mesghal-alternative": {"title": "Mesghal-Alternative mit KI und ohne Werbung | Gheymat KI", "desc": "Du suchst eine Mesghal-Alternative? Gheymat KI bietet KI-Prognosen, KI-Nachrichten und Ask Gheymat, ohne Werbung. Direkt im Vergleich."},
        "blog": {"title": "Gheymat KI Blog: Irans Preise lesen", "desc": "Ratgeber und Notizen von Gheymat KI: den KI-Tagesbrief, die Prognose für die nächste Woche und Teherans freie Marktkurse lesen."},
        "how-to-read-the-ai-brief": {"title": "KI-Brief und Wochenprognose lesen | Gheymat KI", "desc": "Was Brief, KI-Nachrichtenzeilen, Spanne für nächste Woche und Trefferquote von Gheymat KI bedeuten, wie du Prognosen prüfst und sie richtig nutzt."},
    },
    "tr": {
        "features": {"title": "Gheymat AI özellikleri: fiyat, grafik ve Pro AI", "desc": "Gheymat AI özellikleri: 36 para birimi, altın ve sikke, her kurun saatiyle; 2018'den beri geçmiş, çevirici ve Pro AI. iPhone ve Android'de ücretsiz."},
        "index": {"title": "Gheymat AI: bugün Tahran'da dolar, altın ve sikke fiyatları", "desc": "Tahran'da dolar kuru, altın ve sikke fiyatları toman veya rial olarak, her fiyatın saatiyle. iPhone ve Android için ücretsiz, çevrimdışı da çalışır.", "ogt": "Gheymat AI", "ogd": "Tahran'da dolar, altın ve sikke fiyatları. Her zaman güncel, her zaman saatiyle."},
        "pro": {"title": "Gheymat Pro: fiyat tahminleri, haberler ve Pro araçları", "desc": "Fiyatları etkileyen haberler, olası aralıkla gelecek hafta tahminleri, Ask Gheymat ve Rekorlar, Market map ve Coin bubble gibi Pro araçları."},
        "download": {"title": "Gheymat AI'ı indirin: iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat AI'ı App Store veya Google Play'den edinin: iPhone, iPad, Apple Watch, Mac ve Android. Tahran dolar, altın ve sikke fiyatları, reklamsız."},
        "watch": {"title": "Gheymat AI Apple Watch için: kurlar bileğinizde", "desc": "Favorileriniz, bir yıla kadar her aralık için kur ve grafik, saat yüzünde komplikasyonlar. Saat uygulaması ücretsiz, fiyatlar bileğinizde bir bakışta."},
        "widgets": {"title": "Dolar kuru widget'ı: iPhone ve Android | Gheymat AI", "desc": "Tahran dolar, altın ve sikke fiyatını iPhone Ana Ekranı'na, Kilit Ekranı'na veya Android telefonunuza ekleyin. Ücretsiz widget, her fiyat saatiyle."},
        "about": {"title": "Gheymat AI hakkında: Tahran dolar, altın ve sikke fiyatları", "desc": "Gheymat AI neden var: her fiyatın saatiyle Tahran dolar, altın ve sikke fiyatları, bağımsız bir geliştiricinin yaptığı uygulama. Hikayeyi okuyun."},
        "privacy": {"title": "Gheymat AI Gizlilik Politikası", "desc": "Gheymat AI verilerinizle nasıl ilgilenir: uygulama ve bu web sitesi neleri toplar, neler cihazınızda kalır ve gizlilik soruları için bize nasıl ulaşırsınız."},
        "api": {"title": "Gheymat veri API'si: kurlar, geçmiş, tahminler", "desc": "80+ kur kodu için JSON API: birleşik kurlar, çapraz kurlar, günlük geçmiş ve gelecek hafta tahminleri, Tahran piyasa saatlerinde güncel."},
        "api-docs": {"title": "Gheymat veri API belgeleri: canlı deneme (Swagger)", "desc": "Gheymat veri API için etkileşimli Swagger UI: tüm uç noktalara göz atın, anahtarınızı girin ve sayfadan canlı istek gönderin. OpenAPI 3.1."},
        "api-reference": {"title": "Gheymat veri API'si başvurusu (OpenAPI)", "desc": "Gheymat veri API'sinin uç noktaları, alanları, hataları ve istek sınırları; curl, Python ve JavaScript örnekleri ile OpenAPI 3.1 şartnamesi."},
        "account": {"title": "Gheymat hesabınız", "desc": "Gheymat veri API anahtarınızı, kullanımınızı, planınızı ve izinli adreslerinizi görmek için giriş yapın."},
        "api-success": {"title": "Gheymat API anahtarınız", "desc": "Ödemeniz onaylandı. Gheymat veri API anahtarınızı şimdi kopyalayın: yalnızca bir kez gösterilir."},
        "terms": {"title": "Gheymat AI Kullanım Koşulları", "desc": "Gheymat AI ve Gheymat Pro kullanım koşulları: uygulama ve fiyatların kullanımı, abonelikler, sorumluluk sınırları ve bu koşullara dair iletişim."},
        "support": {"title": "Gheymat AI destek: yardım, SSS ve iletişim", "desc": "Gheymat AI yardımı: fiyatlar, widget'lar, Apple Watch uygulaması ve Gheymat Pro hakkında sık sorulan soruların yanıtları ve destek iletişimi."},
        "status": {"title": "Gheymat AI durumu: hizmetler çalışıyor mu?", "desc": "Gheymat AI canlı durumu: uygulama fiyatları, veri API'si, hesaplar, ödeme ve web sitesi; 90 günlük erişilebilirlik ve geçmiş olaylar."},
        "delete-account": {"title": "Gheymat AI hesabınızı silin", "desc": "Gheymat AI hesabınızı ve verilerini silme: uygulamada Profile bölümünden ya da web üzerinden talep ederek. Nelerin silindiği, nelerin kaldığı ve süre."},
        "faq": {"title": "Gheymat AI SSS: sorular ve yanıtlar", "desc": "Gheymat AI hakkında sık sorulan soruların yanıtları: fiyatlar nereden geliyor, Gheymat Pro ve abonelikler, hesabı silme, widget'lar ve Apple Watch uygulaması."},
        "toman-vs-rial": {"title": "İran tümeni (toman) ve riyal: fark nedir? | Gheymat AI", "desc": "Tümen (toman) ve riyal açıklaması: 1 tümen 10 riyaldir. Nasıl çevrilir öğrenin, ücretsiz Gheymat AI uygulamasında ikisi arasında geçin."},
        "dollar-rate-tehran": {"title": "Tahran'da dolar kuru: serbest piyasa ve resmi", "desc": "Tahran serbest piyasa dolar kuru nedir, alış ve satış fiyatı, resmi kurdan neden farklı olduğu ve Gheymat AI'ın doları saatiyle nasıl gösterdiği."},
        "free-market-vs-official-rate": {"title": "İran'da serbest piyasa ve resmi kur | Gheymat AI", "desc": "İran'ın neden hem serbest piyasa hem resmi kuru olduğu, yurt dışındaki aileler ve tüccarların hangisini kullandığı ve Gheymat AI'ın hangisini gösterdiği."},
        "rial-to-aed": {"title": "Toman ve rial'den BAE dirhemi (AED) | Gheymat AI", "desc": "Dubai'deki kişi ve firmalar için toman ve rial nasıl okunur, BAE dirhemi (AED) karşılığına nasıl çevrilir; çeviriciyle birlikte."},
        "rial-to-try": {"title": "1 TL kaç tümen? İran parası çeviricisi | Gheymat AI", "desc": "1 Türk lirası kaç İran tümeni (toman) eder, İran tümeni kaç TL? Tahran serbest piyasa kuru ve iki yönlü çevirici."},
        "compare": {"title": "Gheymat AI, Mesghal, Alanchand ve Chand karşılaştırması", "desc": "İran fiyat uygulamalarını karşılaştırın: Gheymat AI, Mesghal, Alanchand ve Chand. Yapay zeka tahmini, reklam, widget, Apple Watch, geçmiş ve fiyat."},
        "mesghal-alternative": {"title": "Yapay zekalı, reklamsız Mesghal alternatifi | Gheymat AI", "desc": "Mesghal alternatifi mi arıyorsunuz? Gheymat AI; yapay zeka tahmini, yapay zeka haberleri ve Ask Gheymat sunar, reklamsızdır. Özellikleri karşılaştırın."},
        "blog": {"title": "Gheymat AI blogu: İran fiyatlarını okumak", "desc": "Gheymat AI'dan rehberler ve notlar: yapay zeka özetini, gelecek hafta tahminini ve Tahran serbest piyasa fiyatlarını nasıl okursunuz."},
        "how-to-read-the-ai-brief": {"title": "Yapay zeka özeti ve tahmin nasıl okunur | Gheymat AI", "desc": "Gheymat AI'ın özetinin, yapay zeka haber satırlarının, gelecek hafta aralığının ve isabet oranının ne anlama geldiği ve bunların nasıl kullanılacağı."},
    },
}
for _code, _pages in TRANSLATED_META.items():
    for _p, _m in _pages.items():
        META[_p][_code] = _m

for _p in ("account", "api", "api-docs", "api-reference", "api-success", "features", "pro", "watch", "download", "widgets", "about", "privacy", "terms", "support", "status", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "compare", "mesghal-alternative", "blog", "how-to-read-the-ai-brief"):
    for _l in LANGS:
        META[_p][_l]["ogt"] = META[_p][_l]["title"]
        META[_p][_l]["ogd"] = META[_p][_l]["desc"]

for _l in LANGS:
    META["index"][_l]["ogt"] = META["index"][_l]["title"]

OG_ALT = {
    "en": "Gheymat AI app showing Tehran dollar, gold and coin prices",
    "fa": "اپ قیمت با نرخ دلار، طلا و سکه در تهران",
    "de": "Gheymat KI-App mit Dollar-, Gold- und Münzpreisen in Teheran",
    "tr": "Tahran dolar, altın ve sikke fiyatlarını gösteren Gheymat AI uygulaması",
}
APP_DESC = {
    "en": "Tehran free-market rates for currencies, gold, coins and 7 cryptocurrencies, each with the time it is from.",
    "fa": "نرخ بازار آزاد تهران برای ارز، طلا، سکه و ۷ رمزارز، کنار هرکدوم ساعتش.",
    "de": "Freie Marktkurse aus Teheran für Währungen, Gold, Münzen und 7 Kryptowährungen, jeweils mit der Uhrzeit des Kurses.",
    "tr": "Tahran serbest piyasa kurları: para birimleri, altın, sikkeler ve 7 kripto para, her birinde verinin saatiyle.",
}
LANG_NAME = {
    "en": "English",
    "fa": "فارسی",
    "de": "Deutsch",
    "tr": "Türkçe",
}

FA_ATTR = {
    "Interactive app preview": "پیش‌نمایش زندهٔ اپ",
    "Markets": "بازارها",
    "Price history chart": "نمودار تاریخچهٔ قیمت",
    "Questions": "سؤال‌ها",
    "Today around the world card with a world map and market stats": "کارت «امروز در جهان» با نقشهٔ جهان و آمار بازار",
    "Favourites list with EUR and AED rates and sparklines": "فهرست علاقه‌مندی‌ها با نرخ یورو و درهم و نمودارهای کوچک",
    "US dollar chart with range tabs from 1D to All": "نمودار دلار با برگه‌های بازه از ۱ روز تا همه",
    "Converter card turning US dollars into toman": "مبدلی که دلار آمریکا را به تومان تبدیل می‌کند",
    "Today's brief card with an AI badge": "کارت خلاصهٔ امروز با نشان هوش مصنوعی",
    "Ask about any rate input bar with a send button": "نوار ورودی «از هر نرخ بپرس» با دکمهٔ ارسال",
    "Price alerts list with four rules: dollar, gram 18k, Emami and Bitcoin": "فهرست هشدارهای قیمت با چهار قاعده: دلار، گرم ۱۸ عیار، امامی و بیت‌کوین",
    "Persian theme price block over the pattern background": "بلوک قیمت با تم فارسی روی پس‌زمینهٔ نقش‌دار",
    "Close": "بستن",
    "Main": "اصلی",
    "Footer": "پایین صفحه",
    "Theme": "ظاهر",
    "Language": "زبان",
    "Prices screen": "صفحه قیمت‌ها",
    "QR code for the App Store listing": "کد کیوآر برای فروشگاه اپ‌استور",
    "QR code for Google Play listing": "کد کیوآر برای گوگل‌پلی",
    "Scrollable prices screen preview": "پیش‌نمایش اسکرول‌پذیر صفحه قیمت‌ها",
    "Gheymat AI on Mac": "قیمت روی مک",
    "Gheymat AI on Android": "قیمت روی اندروید",
    "Price app on Apple Watch": "اپ قیمت روی اپل واچ",
    "Gheymat AI on Apple Watch": "قیمت روی اپل واچ",
    "Gheymat AI prices screen": "صفحه قیمت‌ها در اپ قیمت",
    "Pro estimate screen": "صفحه برآورد پرو",
    "Converter screen": "صفحه مبدل",
    "Gold gram detail": "جزئیات قیمت گرم طلا",
    "Persian converter": "مبدل فارسی",
    "Holdings screen": "صفحه دارایی‌ها",
    "Prices on the unfolded iPhone Duo": "قیمت‌ها روی آیفون دوئو",
    "List layout": "نمای فهرست",
    "Favourites on Apple Watch": "علاقه‌مندی‌ها روی اپل واچ",
    "Dollar detail on Apple Watch": "جزئیات دلار روی اپل واچ",
    "One-year range on Apple Watch": "بازه یک‌ساله روی اپل واچ",
    "Watch face complications": "کامپلیکیشن‌های صفحه ساعت",
    "Home Screen widgets": "ویجت‌های صفحه اصلی",
    "Medium widget": "ویجت متوسط",
    "Lock Screen widgets": "ویجت‌های صفحه قفل",
    "Lock Screen widget": "ویجت صفحه قفل",
    "Gheymat AI price list": "فهرست قیمت‌ها در اپ قیمت",
    "Dollar detail screen": "جزئیات قیمت دلار",
    "Pro news screen": "صفحه خبر پرو",
    "Screenshots": "تصویرهایی از اپ",
    "Markets list with dollar, euro and dirham rates in toman": "فهرست بازارها با نرخ دلار، یورو و درهم به تومان",
    "Insights with a daily brief, news mood and a next-week estimate range": "بینش‌ها با خلاصهٔ امروز، حال‌وهوای خبرها و بازهٔ برآورد هفتهٔ بعد",
    "AI brief card with the next-week estimate": "کارت خلاصهٔ امروز با برآورد هفتهٔ بعد",
    "US dollar price with an interactive chart": "قیمت دلار آمریکا با نمودار تعاملی",
    "Insights screen with the daily AI brief": "بینش‌ها با خلاصهٔ روزانهٔ هوش مصنوعی",
    "Ask Gheymat answering a price question": "پاسخ «از قیمت بپرس» به یک سؤال قیمتی",
    "Price alert set on a currency": "هشدار قیمت تنظیم‌شده برای یک ارز",
    "Holdings screen with values in toman": "بخش دارایی‌ها با ارزش به تومان",
    "Dollar price chart with daily history since 2018": "نمودار قیمت دلار با تاریخچهٔ روزانه از ۱۳۹۷",
    "Markets list with currencies, gold and coins": "فهرست بازارها با ارز، طلا و سکه",
    "Converter screen with amounts in two currencies": "صفحهٔ مبدل با مبلغ در دو ارز",
    "Favourites list with pinned prices": "فهرست علاقه‌مندی‌ها با قیمت‌های سنجاق‌شده",
    "Features": "ویژگی‌ها",
    "Alert when a rate crosses your level": "هشدار وقتی نرخ به عددی که تعیین کرده‌ای می‌رسد",
    "Prices with an AI brief and a dollar chart": "قیمت‌ها با خلاصهٔ هوش مصنوعی و نمودار دلار",
    "Holdings valued at today's rates, with a total value": "دارایی‌ها با ارزش کل به نرخ امروز",
    "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "جواب «از قیمت بپرس» به این سؤال که دلار این هفته بالا می‌رود یا نه، با بازهٔ هفتهٔ بعد",
}

ATTRS = {
    "fa": FA_ATTR,
    "de": {
        "Interactive app preview": "Interaktive App-Vorschau",
        "Markets": "Märkte",
        "Price history chart": "Preisverlauf als Diagramm",
        "Questions": "Fragen",
        "Today around the world card with a world map and market stats": "Karte „Heute weltweit“ mit Weltkarte und Marktwerten",
        "Favourites list with EUR and AED rates and sparklines": "Favoriten-Liste mit EUR- und AED-Kursen und Minikurven",
        "US dollar chart with range tabs from 1D to All": "Dollar-Diagramm mit Zeitraumtabs von 1T bis Alle",
        "Converter card turning US dollars into toman": "Umrechner, der US-Dollar in Toman umrechnet",
        "Today's brief card with an AI badge": "Heutiges Briefing mit KI-Kennzeichnung",
        "Ask about any rate input bar with a send button": "Eingabezeile „Zu jedem Kurs fragen“ mit Senden-Taste",
        "Price alerts list with four rules: dollar, gram 18k, Emami and Bitcoin": "Liste der Preiswarnungen mit vier Regeln: Dollar, Gramm 18k, Emami und Bitcoin",
        "Persian theme price block over the pattern background": "Preisblock im persischen Thema über dem Musterhintergrund",
        "Close": "Schließen",
        "Main": "Hauptnavigation",
        "Theme": "Darstellung",
        "Language": "Sprache",
        "Footer": "Fußzeile",
        "Gheymat AI prices screen": "Preisbildschirm von Gheymat KI",
        "Gheymat AI on Apple Watch": "Gheymat KI auf der Apple Watch",
        "Converter screen": "Umrechner-Bildschirm",
        "Persian converter": "Persischer Umrechner",
        "Holdings screen": "Bestände-Bildschirm",
        "Pro estimate screen": "Bildschirm Pro-Prognose",
        "Favourites on Apple Watch": "Favoriten auf der Apple Watch",
        "Dollar detail on Apple Watch": "Dollar-Details auf der Apple Watch",
        "One-year range on Apple Watch": "Einjahresspanne auf der Apple Watch",
        "Watch face complications": "Komplikationen des Ziffernblatts",
        "Medium widget": "Mittleres Widget",
        "Home Screen widgets": "Widgets für den Startbildschirm",
        "Lock Screen widgets": "Widgets für den Sperrbildschirm",
        "Lock Screen widget": "Widget für den Sperrbildschirm",
        "Gheymat AI price list": "Preisliste in Gheymat KI",
        "Dollar detail screen": "Dollar-Detailbildschirm",
        "Prices screen": "Preisbildschirm",
        "QR code for the App Store listing": "QR-Code für den App Store",
        "QR code for Google Play listing": "QR-Code für Google Play",
        "Scrollable prices screen preview": "Scrollbare Vorschau des Preisbildschirms",
        "Gheymat AI on Mac": "Gheymat KI auf dem Mac",
        "Gheymat AI on Android": "Gheymat KI auf Android",
        "Markets list with dollar, euro and dirham rates in toman": "Märkteliste mit Dollar-, Euro- und Dirham-Kursen in Toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Insights mit Tagesbrief, Nachrichtenstimmung und Spanne für nächste Woche",
        "AI brief card with the next-week estimate": "Tagesbrief-Karte mit der Prognose für nächste Woche",
        "US dollar price with an interactive chart": "US-Dollar-Preis mit interaktivem Diagramm",
        "Insights screen with the daily AI brief": "Analysen-Bildschirm mit dem täglichen KI-Briefing",
        "Ask Gheymat answering a price question": "Ask Gheymat beantwortet eine Preisfrage",
        "Price alert set on a currency": "Preisalarm für eine Währung eingestellt",
        "Holdings screen with values in toman": "Bestände mit Werten in Toman",
        "Dollar price chart with daily history since 2018": "Dollarkurs-Diagramm mit täglichem Verlauf seit 2018",
        "Markets list with currencies, gold and coins": "Marktliste mit Währungen, Gold und Münzen",
        "Converter screen with amounts in two currencies": "Umrechner mit Beträgen in zwei Währungen",
        "Favourites list with pinned prices": "Favoritenliste mit angehefteten Preisen",
        "Features": "Funktionen",
        "Alert when a rate crosses your level": "Warnung, wenn ein Kurs deine Schwelle erreicht",
        "Prices with an AI brief and a dollar chart": "Preise mit KI-Brief und Dollar-Diagramm",
        "Holdings valued at today's rates, with a total value": "Bestände zu heutigen Kursen mit Gesamtwert",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat beantwortet, ob der Dollar diese Woche steigt, mit Spanne für nächste Woche",
        "Screenshots": "Bildschirmfotos aus der App",
    },
    "tr": {
        "Interactive app preview": "Etkileşimli uygulama önizlemesi",
        "Markets": "Piyasalar",
        "Price history chart": "Fiyat geçmişi grafiği",
        "Questions": "Sorular",
        "Today around the world card with a world map and market stats": "Dünya genelinde bugün kartı, dünya haritası ve piyasa verileriyle",
        "Favourites list with EUR and AED rates and sparklines": "EUR ve AED kurlu favoriler listesi ve mini grafikler",
        "US dollar chart with range tabs from 1D to All": "1G'den Tümü'ne dönem sekmeli dolar grafiği",
        "Converter card turning US dollars into toman": "ABD dolarını tomana çeviren çevirici",
        "Today's brief card with an AI badge": "Yapay zeka rozetli günün özeti kartı",
        "Ask about any rate input bar with a send button": "Herhangi bir kur hakkında sorma alanı ve gönder düğmesi",
        "Price alerts list with four rules: dollar, gram 18k, Emami and Bitcoin": "Dört kuralı olan fiyat uyarıları listesi: dolar, gram 18k, Emami ve bitcoin",
        "Persian theme price block over the pattern background": "Desen arka planının üzerinde Pers temalı fiyat bloğu",
        "Close": "Kapat",
        "Main": "Ana gezinme",
        "Theme": "Görünüm",
        "Language": "Dil",
        "Footer": "Alt bilgi",
        "Gheymat AI prices screen": "Gheymat fiyatlar ekranı",
        "Gheymat AI on Apple Watch": "Apple Watch'ta Gheymat",
        "Converter screen": "Çevirici ekranı",
        "Persian converter": "Farsça çevirici",
        "Holdings screen": "Varlıklar ekranı",
        "Pro estimate screen": "Pro tahmin ekranı",
        "Favourites on Apple Watch": "Apple Watch'ta favoriler",
        "Dollar detail on Apple Watch": "Apple Watch'ta dolar detayı",
        "One-year range on Apple Watch": "Apple Watch'ta bir yıllık aralık",
        "Watch face complications": "Saat yüzü komplikasyonları",
        "Medium widget": "Orta boy widget",
        "Home Screen widgets": "Ana Ekran widget'ları",
        "Lock Screen widgets": "Kilit Ekranı widget'ları",
        "Lock Screen widget": "Kilit Ekranı widget'ı",
        "Gheymat AI price list": "Gheymat fiyat listesi",
        "Dollar detail screen": "Dolar detay ekranı",
        "Prices screen": "Fiyatlar ekranı",
        "QR code for the App Store listing": "App Store için QR kodu",
        "QR code for Google Play listing": "Google Play için QR kodu",
        "Scrollable prices screen preview": "Kaydırılabilir fiyat ekranı önizlemesi",
        "Gheymat AI on Mac": "Mac'te Gheymat",
        "Gheymat AI on Android": "Android'de Gheymat",
        "Markets list with dollar, euro and dirham rates in toman": "Dolar, euro ve dirhem kurlarını toman olarak gösteren piyasa listesi",
        "Insights with a daily brief, news mood and a next-week estimate range": "Günlük özet, haber havası ve gelecek hafta aralığı olan analizler",
        "AI brief card with the next-week estimate": "Gelecek hafta tahminini içeren günlük özet kartı",
        "US dollar price with an interactive chart": "Etkileşimli grafikle ABD doları fiyatı",
        "Insights screen with the daily AI brief": "Günlük YZ özetli analizler ekranı",
        "Ask Gheymat answering a price question": "Gheymat'e Sor bir fiyat sorusunu yanıtlıyor",
        "Price alert set on a currency": "Bir para birimi için kurulmuş fiyat uyarısı",
        "Holdings screen with values in toman": "Toman cinsinden değerli varlıklar ekranı",
        "Dollar price chart with daily history since 2018": "2018'den beri günlük geçmişli dolar grafiği",
        "Markets list with currencies, gold and coins": "Döviz, altın ve sikke içeren piyasa listesi",
        "Converter screen with amounts in two currencies": "İki para biriminde tutarlı çevirici ekranı",
        "Favourites list with pinned prices": "Sabitlenmiş fiyatlı favoriler listesi",
        "Features": "Özellikler",
        "Alert when a rate crosses your level": "Bir kur seviyenize ulaştığında bildirim",
        "Prices with an AI brief and a dollar chart": "Yapay zekâ özeti ve dolar grafiğiyle fiyatlar",
        "Holdings valued at today's rates, with a total value": "Bugünkü kurlarla değerlenmiş varlıklar ve toplam değer",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat, doların bu hafta yükselip yükselmeyeceğini gelecek hafta aralığıyla yanıtlıyor",
        "Screenshots": "Uygulamadan ekran görüntüleri",
    },
}

def page_path(lang, page):
    page = ROUTES.get(page, page)
    if lang == "en":
        return "/" if page == "index" else "/" + page
    return "/%s/" % lang if page == "index" else "/%s/%s" % (lang, page)


def page_url(lang, page):
    return SITE + page_path(lang, page)


def out_file(lang, page):
    return ("" if lang == "en" else lang + "/") + ROUTES.get(page, page) + ".html"


with open(os.path.join(ROOT, "partials", "langs.html"), encoding="utf-8") as _f:
    LANG_MENU = _f.read().strip()


def read(path):
    return zoom.fill(cards.fill(source(path))).replace("<!--langs-->", LANG_MENU)


def source(path):
    if path == "api-docs.html":
        return apidocs.swagger_page(read("api.html"))
    if path == "api-reference.html":
        return apidocs.page(read("api.html"))
    if rates.DATA and path[:-5] in rates.PAGES:
        return rates.article(path[:-5], read("rial-to-aed.html").replace("web-rial-to-aed", "web-" + path[:-5]))
    with open(os.path.join(PAGES_DIR, path), encoding="utf-8", newline="") as f:
        source = rates.footer(f.read(), path[:-5])
    if path == "index.html":
        return home(source)
    if path == "account.html":
        return checkout(source)
    return rates.guide(source) if rates.DATA and path == rates.GUIDE + ".html" else source


def checkout(source):
    api = read("api.html")
    plans = re.search(r'<div class="tiercards">.*?</article></div>', api, re.S).group(0)
    dialogs = re.findall(r'<dialog class="mdlg pglass tdlg".*?</dialog>', api, re.S)
    assert len(dialogs) == 2, len(dialogs)
    return source.replace("<!--plans-->", plans.replace('href="/support"', 'href="/support" target="_blank" rel="noopener"')).replace("<!--checkout-->", "\n      ".join(dialogs).replace('href="/privacy"', 'href="/privacy" target="_blank" rel="noopener"'))


def home(source):
    return source.replace("<!--home-prices-->", hero.prices(rates.DATA)).replace("<!--home-data-->", hero.store(rates.DATA, img_url))


def image_size(path):
    with open(os.path.join(PUBLIC, path), "rb") as f:
        b = f.read()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
                i += 2
                continue
            n = struct.unpack(">H", b[i + 2:i + 4])[0]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + n
    raise ValueError("unknown image format: " + path)


def have_widgets():
    return all(os.path.exists(os.path.join(PUBLIC, p)) for p in WIDGET_IMAGES)


PAGES = ["index", "pro", "api", "api-docs", "api-reference", "api-success", "account", "watch", "features"] + (["widgets"] if have_widgets() else []) + ["about", "privacy", "terms", "support", "status", "download", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "compare", "mesghal-alternative", "blog", "how-to-read-the-ai-brief"] + (list(rates.PAGES) if rates.DATA else [])
if rates.DATA:
    for _slug, _page in rates.PAGES.items():
        META[_slug] = {l: {"title": t, "desc": d, "ogt": t.split(" | ")[0], "ogd": d} for l, t, d in zip(LANGS, _page["title"], _page["desc"])}
    META[rates.GUIDE] = {l: {"title": t, "desc": d, "ogt": t.split(" | ")[0], "ogd": d} for l, t, d in zip(LANGS, rates.GUIDE_TITLE, rates.GUIDE_DESC)}
POST = "how-to-read-the-ai-brief"
NOINDEX = ("api-success", "account")
ROUTES = {"api-success": "api/success", "api-docs": "api/docs", "api-reference": "api/reference"}
FIREBASE_WEB_KEY = "AIzaSyCftKL_6kq-27dSrSFIRjV9gUS-fBLBA6g"
GOOGLE_CLIENT_ID = "445417248416-88onk8ic9o7v5ir0v4s1ebm1ab04bddf.apps.googleusercontent.com"
INDEXED = [p for p in PAGES if p not in NOINDEX]
FAQ_PAGES = ("api", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "how-to-read-the-ai-brief", "widgets", *rates.FAQ)


def build_tag(name, attrs, selfclose=False):
    parts = []
    for k, v in attrs:
        parts.append(" " + k if v is None else ' %s="%s"' % (k, html.escape(v, quote=True)))
    return "<" + name + "".join(parts) + (" /" if selfclose else "") + ">"


def class_tokens(d):
    return (d.get("class") or "").split()


class Rewriter(HTMLParser):
    def __init__(self, lang, page, widgets):
        super().__init__(convert_charrefs=False)
        self.lang, self.page, self.widgets = lang, page, widgets
        self.out = []
        self.stack = []
        self.in_head = False
        self.marker_skip = False
        self.hero_done = False
        self.faq = []
        self.cap = None

    def dropping(self):
        return self.marker_skip or any(e[1] == "drop" for e in self.stack)

    def emit(self, s):
        if not self.in_head and not self.dropping():
            self.out.append(s)

    def fix_href(self, href):
        if href == "#main":
            return href
        if href.startswith(("https://", "http://")):
            return href
        path, sep, frag = href.partition("#")
        if path == "":
            return page_path(self.lang, self.page) + "#" + frag
        if path == "/":
            return page_path(self.lang, "index") + sep + frag
        name = path.lstrip("/")
        name = {v: k for k, v in ROUTES.items()}.get(name, name)
        if path.startswith("/") and name in PAGES and name != "index":
            return page_path(self.lang, name) + sep + frag
        raise ValueError("unhandled href " + href)

    def fa_attr(self, v):
        if self.lang == "en":
            return v
        if v == "":
            return v
        if v not in ATTRS[self.lang]:
            raise KeyError("no Persian text for attribute value: " + v)
        return ATTRS[self.lang][v]

    def fa_feat(self, v):
        return re.sub(r"img/feat/(?!fa/)([^\s,?]+)", lambda m: "img/feat/fa/" + m.group(1) if os.path.isfile(os.path.join(PUBLIC, "img/feat/fa/" + m.group(1))) else m.group(0), v)

    def rewrite(self, tag, attrs, raw, selfclose):
        if self.lang == "fa":
            attrs = [(k, self.fa_feat(v) if k in ("src", "srcset") else v) for k, v in attrs]
        d = dict(attrs)
        light = light_variant(d.get("src", "")) if tag == "img" and not {"on-dark", "on-light"} & set(class_tokens(d)) else None
        if light:
            def themed(src, cls):
                own = [(k, v) for k, v in attrs if k not in ("src", "class", "height") and not (k == "fetchpriority" and cls == "on-dark")]
                return [("class", (d.get("class", "") + " " + cls).strip()), ("src", src)] + own
            return self.rewrite(tag, themed(light, "on-light"), raw, selfclose) + self.rewrite(tag, themed(d["src"], "on-dark"), raw, selfclose)
        new = []
        changed = False
        for k, v in attrs:
            nv = v
            if tag == "a" and k == "href":
                nv = self.fix_href(v)
            elif tag == "img" and k == "src":
                if v.startswith("img/"):
                    nv = img_url(v)
            elif k in ("alt", "aria-label") and v:
                nv = self.fa_attr(v)
            if nv != v:
                changed = True
            new.append((k, nv))
        if tag == "img":
            src = d["src"]
            w, h = (int(d["width"]), int(d["height"])) if src.endswith(".svg") else image_size(src)
            width = int(d["width"]) if "width" in d else w
            height = str(round(width * h / w))
            keys = [k for k, _ in new]
            if "width" not in keys:
                new.append(("width", str(width)))
            if "height" not in keys:
                new.append(("height", height))
            else:
                new = [(k, height if k == "height" else v) for k, v in new]
            if not self.hero_done and "fetchpriority" not in keys and "lazy" not in [v for k, v in new if k == "loading"] and any("phone" in class_tokens(e[3]) for e in self.stack if e[3]):
                new.append(("fetchpriority", "high"))
                self.hero_done = True
            changed = True
            webp = os.path.splitext(src)[0] + ".webp"
            if src.startswith("img/") and os.path.isfile(os.path.join(PUBLIC, webp)):
                lazy = d.get("loading") == "lazy"
                source = webp_srcset(webp, d.get("sizes") or ("(max-width: %dpx) 100vw, %dpx" % (width, width) if lazy else None), w)
                new = [(k, v) for k, v in new if k != "sizes"]
                return '<picture><source type="image/webp"%s>%s</picture>' % (source, build_tag(tag, new, selfclose))
        return build_tag(tag, new, selfclose) if changed else raw

    def _start(self, tag, attrs, selfclose):
        raw = self.get_starttag_text()
        d = dict(attrs)
        if tag == "html":
            self.out.append('<html lang="%s" dir="%s" data-lang="%s">' % (self.lang, "rtl" if self.lang == "fa" else "ltr", self.lang))
            self.stack.append((tag, "keep", None, None))
            return
        if tag == "head":
            self.out.append("<head>\n@@HEAD@@</head>")
            self.in_head = True
            return
        if self.in_head:
            return
        push = not (selfclose or tag in VOID)
        mode, role, cls = "keep", None, None
        text = raw
        if "data-l" in d:
            assert tag == "span" and len(d) == 1, raw
            mode = "unwrap" if d["data-l"] == self.lang else "drop"
            text = None
        elif tag == "button" and "data-lang-set" in d:
            target = d["data-lang-set"]
            mode = "swap"
            link = [
                ("href", page_path(target, self.page)),
                ("hreflang", target),
                ("lang", target),
            ]
            if target == self.lang:
                link.append(("aria-current", "true"))
            text = build_tag("a", link)
        else:
            if tag == "div" and "faq" in class_tokens(d):
                role = "faq"
            elif tag == "summary" and any(e[2] == "faq" for e in self.stack):
                role = "q"
            elif tag == "p" and any(e[2] == "faq" for e in self.stack):
                role = "a"
            if tag == "div":
                cls = d
            text = raw if self.dropping() else self.rewrite(tag, attrs, raw, selfclose)
        if push:
            self.stack.append((tag, mode, role, cls))
            if role in ("q", "a"):
                self.cap = []
        if text is not None and not self.dropping():
            self.out.append(text)
        if d.get("id") == "langCur" and not self.dropping():
            self.out.append(self.lang.upper())

    def handle_starttag(self, tag, attrs):
        self._start(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self._start(tag, attrs, True)

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
            return
        if self.in_head:
            return
        if tag in VOID:
            return
        while self.stack and self.stack[-1][0] != tag:
            raise ValueError("unbalanced </%s> near %r" % (tag, self.stack[-1][0]))
        if not self.stack:
            raise ValueError("stray </%s>" % tag)
        _, mode, role, _ = self.stack.pop()
        if role in ("q", "a") and self.cap is not None:
            text = " ".join(html.unescape("".join(self.cap)).split())
            if role == "q":
                self.faq.append([text, None])
            else:
                self.faq[-1][1] = text
            self.cap = None
        if mode == "keep":
            self.emit("</%s>" % tag)
        elif mode == "swap":
            self.emit("</a>")

    def _text(self, s):
        if self.in_head or self.dropping():
            return
        self.out.append(s)
        if self.cap is not None:
            self.cap.append(s)

    def handle_data(self, data):
        self._text(data)

    def handle_entityref(self, name):
        self._text("&%s;" % name)

    def handle_charref(self, name):
        self._text("&#%s;" % name)

    def handle_comment(self, data):
        if data == "widgets":
            self.marker_skip = not self.widgets
        elif data == "/widgets":
            self.marker_skip = False
        else:
            self.emit("<!--%s-->" % data)

    def handle_decl(self, decl):
        self.out.append("<!%s>" % decl)


APP_FEATURES = "Tehran dollar, gold and coin prices; toman or rial; time on every price; interactive charts; converter; price alerts; Markets; offline; widgets; Apple Watch; themes and app icons"
APP_SHOTS_IOS = ["img/feat/09-favourites.png", "img/feat/02-markets.png", "img/feat/03-detail.png", "img/feat/04-convert.png"]
APP_SHOTS = ["img/feat/09-favourites.png", "img/feat/03-detail.png", "img/feat/02-markets.png", "img/feat/04-convert.png"]


def app_node(lang, os_name, store, shots=APP_SHOTS):
    return {"@type": "MobileApplication", "name": "Gheymat AI", "operatingSystem": os_name,
            "applicationCategory": "FinanceApplication", "applicationSubCategory": "Currency exchange rates",
            "url": store, "downloadUrl": store, "image": SITE + img_url("img/icon.png"),
            "screenshot": [SITE + img_url(x) for x in shots],
            "featureList": APP_FEATURES if "watchOS" in os_name else APP_FEATURES.replace("; Apple Watch", ""), "description": APP_DESC[lang], "inLanguage": list(LANGS),
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock"}}


with open(os.path.join(PUBLIC, "theme.js"), encoding="utf-8") as _f:
    THEME = _f.read().strip()
THEME_HASH = "'sha256-%s'" % base64.b64encode(hashlib.sha256(THEME.encode()).digest()).decode()
FONTS = {"tr": ("lexend-latin-ext",), "fa": ("vazirmatn-arabic", "vazirmatn-latin")}
CSS_GROUP = re.compile(r"\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)")


def stylesheet(name):
    with open(os.path.join(PUBLIC, name + ".css"), encoding="utf-8") as f:
        css = re.sub(r"url\(/(fonts/[^)]+\.woff2)\)", lambda m: "url(%s)" % img_url(m.group(1)), f.read())
    return minify_css(css + stylesheet("pages") if name == "api" else css)


def css_rules(css):
    depth = start = 0
    for m in re.finditer("[{}]", css):
        depth += 1 if m.group() == "{" else -1
        if not depth:
            yield css[start:m.end()].strip()
            start = m.end()


def used_css(css, words):
    prefixes = tuple(w for w in words if w.endswith("-"))
    out = []
    for rule in css_rules(css):
        head, body = rule.split("{", 1)
        if head.startswith(("@media", "@supports")):
            inner = used_css(body[:-1], words)
            out.append(head + "{" + inner + "}" if inner else "")
        elif head.startswith("@"):
            out.append(rule)
        else:
            groups = iter(CSS_GROUP.findall(head))
            kept = []
            for part in CSS_GROUP.sub("\0", head).split(","):
                selector = re.sub("\0", lambda _: next(groups), part)
                if all(t in words or t.startswith(prefixes) for t in re.findall(r"[.#]([\w-]+)", part)):
                    kept.append(selector)
            out.append(",".join(kept) + "{" + body if kept else "")
    return "".join(out)


def inline_css(out, page):
    sheets = [stylesheet("styles"), stylesheet("home" if page == "index" else "api" if page.startswith("api") else "pages")]
    text = out
    for name in re.findall(r'<script src="/([\w-]+\.js)', out):
        with open(os.path.join(PUBLIC, name), encoding="utf-8") as f:
            text += f.read()
    return out.replace("@@CSS@@", "<style>%s</style>" % used_css("".join(sheets), set(re.findall(r"[\w-]+", text))), 1)


def ld_json(lang, page, faq):
    org = {"@id": SITE + "/#org"}
    site = {"@id": SITE + "/#site"}
    if page == "index":
        graph = [
            {"@type": "Organization", "@id": SITE + "/#org", "name": "Gheymat AI", "alternateName": ["Gheymat", "قیمت", "Gheimat", "Gheymat app"],
             "url": SITE + "/", "logo": SITE + img_url("img/icon.png"),
             "sameAs": [APPSTORE, PLAY, "https://www.instagram.com/gheymat.app/", "https://t.me/gheymat_app_ai", "https://x.com/GheymatAI"]},
            {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Gheymat AI", "inLanguage": LANGS,
             "publisher": org},
            app_node(lang, "iOS 17, iPadOS, macOS, watchOS", APPSTORE, APP_SHOTS_IOS),
            app_node(lang, "Android", PLAY),
        ]
    else:
        u = page_url(lang, page)
        m = META[page][lang]
        if page in FAQ_PAGES:
            main = {"@type": "FAQPage", "@id": u + "#faq", "url": u, "name": m["title"], "inLanguage": lang,
                    "isPartOf": site, "publisher": org,
                    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
        else:
            main = {"@type": "AboutPage" if page == "about" else "WebPage", "@id": u, "url": u, "name": m["title"],
                    "description": m["desc"], "inLanguage": lang, "isPartOf": site}
        crumbs = {"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Gheymat AI", "item": page_url(lang, "index")},
            {"@type": "ListItem", "position": 2, "name": m["title"].split(" | ")[0], "item": u}]}
        graph = [main, crumbs]
        if page == POST:
            graph.insert(1, {"@type": "BlogPosting", "@id": u + "#post", "headline": m["title"].split(" | ")[0], "datePublished": "2026-12-15",
                             "dateModified": lastmod("pages/" + page + ".html"), "inLanguage": lang,
                             "author": {"@type": "Organization", "name": "Gheymat AI", "url": SITE + "/"},
                             "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "Gheymat AI",
                                           "logo": {"@type": "ImageObject", "url": SITE + img_url("img/icon.png")}},
                             "image": SITE + img_url("img/og.jpg"), "mainEntityOfPage": u})
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return s.replace("</", "<\\/")


def head_html(lang, page, faq):
    m = META[page][lang]
    e = html.escape
    u = page_url(lang, page)
    loc = {"en": "en_US", "fa": "fa_IR", "de": "de_DE", "tr": "tr_TR"}
    L = []
    a = L.append
    a('<meta charset="utf-8">')
    a('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
    a("<script>%s</script>" % THEME)
    a("<title>%s</title>" % e(m["title"]))
    a('<meta name="description" content="%s">' % e(m["desc"], quote=True))
    a('<meta property="og:title" content="%s">' % e(m["ogt"], quote=True))
    a('<meta property="og:description" content="%s">' % e(m["ogd"], quote=True))
    a('<meta property="og:type" content="%s">' % ("article" if page == POST else "website"))
    a('<meta property="og:url" content="%s">' % u)
    a('<meta property="og:image" content="%s%s">' % (SITE, img_url("img/og.jpg")))
    a('<meta property="og:image:width" content="1200">')
    a('<meta property="og:image:height" content="630">')
    a('<meta property="og:image:alt" content="%s">' % e(OG_ALT[lang], quote=True))
    a('<meta property="og:site_name" content="Gheymat AI">')
    a('<meta name="application-name" content="Gheymat AI">')
    a('<meta name="apple-mobile-web-app-title" content="Gheymat AI">')
    a('<meta property="og:locale" content="%s">' % loc[lang])
    for _l in LANGS:
        if _l != lang:
            a('<meta property="og:locale:alternate" content="%s">' % loc[_l])
    a('<meta name="twitter:card" content="summary_large_image">')
    a('<meta name="twitter:title" content="%s">' % e(m["ogt"], quote=True))
    a('<meta name="twitter:description" content="%s">' % e(m["ogd"], quote=True))
    a('<meta name="twitter:image" content="%s%s">' % (SITE, img_url("img/og.jpg")))
    a('<meta name="twitter:image:alt" content="%s">' % e(OG_ALT[lang], quote=True))
    a('<link rel="canonical" href="%s">' % u)
    for _l in LANGS:
        a('<link rel="alternate" hreflang="%s" href="%s">' % (_l, page_url(_l, page)))
    a('<link rel="alternate" hreflang="x-default" href="%s">' % page_url("en", page))
    a('<meta name="robots" content="%s">' % ("index, follow, max-image-preview:large" if page == "index" else "noindex, nofollow" if page in NOINDEX else "index, follow"))
    a('<script type="application/ld+json">%s</script>' % ld_json(lang, page, faq))
    a('<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">')
    a('<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0a0a0b">')
    a('<meta name="apple-itunes-app" content="app-id=6823214886">')
    a('<link rel="icon" href="/favicon.ico" sizes="32x32">')
    a('<link rel="icon" href="%s" type="image/png">' % img_url("img/favicon.png"))
    a('<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
    a('<link rel="manifest" href="/manifest.webmanifest">')
    a('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' % img_url("fonts/lexend-latin.woff2"))
    for font in FONTS.get(lang, ()):
        a('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' % img_url("fonts/%s.woff2" % font))
    if page in NOINDEX:
        a('<link rel="stylesheet" href="/styles.css?v=168">')
        a('<link rel="stylesheet" href="/api.css?v=27">')
    else:
        a("@@CSS@@")
    if page == "account" or page.startswith("api"):
        a('<meta name="gheymat-firebase-web-key" content="%s">' % e(FIREBASE_WEB_KEY, quote=True))
    if page == "account":
        a('<meta name="gheymat-google-client-id" content="%s">' % e(GOOGLE_CLIENT_ID, quote=True))
    if page == "api-docs":
        a('<link rel="stylesheet" href="/vendor/swagger-ui/%s/swagger-ui.css">' % apidocs.SWAGGER_VERSION)
        a('<link rel="stylesheet" href="/swagger-theme.css?v=5">')
    return "\n".join(L) + "\n"


CODE_BLOCK = re.compile(r'(<pre dir="ltr"><code>)([^<]+)(</code></pre>)')
CODE_TOKEN = re.compile(r'("(?:[^"\\\n]|\\.)*")(\s*:)?|(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?(?![\w.])|\b(?:true|false|null)\b')


def colour_code(m):
    text = html.unescape(m.group(2))
    is_json = text.lstrip().startswith(("{", "["))
    out = []
    pos = 0
    for t in CODE_TOKEN.finditer(text):
        if t.group(1):
            cls, end = ("tk" if is_json and t.group(2) else "ts"), t.end(1)
        elif not is_json:
            continue
        else:
            cls, end = "tn", t.end()
        out.append(html.escape(text[pos:t.start()]))
        out.append('<span class="%s">%s</span>' % (cls, html.escape(text[t.start():end])))
        pos = end
    out.append(html.escape(text[pos:]))
    return m.group(1) + "".join(out) + m.group(3)


def ribbon():
    points = [(-0.08, 0.9), (0.16, 0.93), (0.36, 0.84), (0.52, 0.9), (0.68, 0.55), (0.82, 0.62), (1.1, 0.12)]
    points = [(x * 1440, 330 + (y - 0.93) * 420) for x, y in points]
    path = "M%.0f %.0f" % points[0]
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        path += "C%.0f %.0f %.0f %.0f %.0f %.0f" % (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
    bands = "".join('<path d="%s" transform="translate(0 %d)"/>' % (path, i * 33) for i in range(5))
    return '<div class="rib" aria-hidden="true"><svg viewBox="0 0 1440 560" preserveAspectRatio="none">%s</svg></div>\n' % bands


def finish(page):
    return page.replace("<body>", '<body class="gh in">', 1).replace("<footer", ribbon() + "<footer", 1)


def render(lang, page, widgets):
    p = Rewriter(lang, page, widgets)
    src = CODE_BLOCK.sub(colour_code, read(page + ".html"))
    p.hero_done = "fetchpriority" in src
    p.feed(src)
    p.close()
    if p.stack:
        raise ValueError("%s: unclosed %r" % (page, p.stack[-1][0]))
    if page in FAQ_PAGES and not p.faq:
        raise ValueError("no FAQ found")
    out = "".join(p.out).replace("@@HEAD@@", head_html(lang, page, p.faq), 1)
    if page != "index":
        out = finish(out)
        if 'class="cv ' in out:
            out = out.replace("</body>", '<script src="/pages.js?v=4" defer></script>\n</body>', 1)
    return inline_css(out, page)


def lastmod(path):
    if rates.DATA and path[len("pages/"):-len(".html")] in list(rates.PAGES) + [rates.GUIDE]:
        return rates.DATA["updatedAt"][:10]
    if path in ("pages/api-docs.html", "pages/api-reference.html"):
        try:
            r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "apidocs.py", "public/openapi.json", "pages/api.html", "public/swagger-init.js"], cwd=ROOT, capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip()
        except OSError:
            pass
        return datetime.date.today().isoformat()
    try:
        r = subprocess.run(["git", "log", "-1", "-L", "/<main/,/<\\/main>/:" + path, "--format=%cs", "-s"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except OSError:
        pass
    return datetime.date.fromtimestamp(os.path.getmtime(os.path.join(ROOT, path))).isoformat()


def sitemap():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in LANGS:
        for page in INDEXED:
            L.append("  <url>")
            L.append("    <loc>%s</loc>" % page_url(lang, page))
            L.append("    <lastmod>%s</lastmod>" % lastmod("pages/" + page + ".html"))
            for _l in LANGS:
                L.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (_l, page_url(_l, page)))
            L.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % page_url("en", page))
            L.append("  </url>")
    L.append("</urlset>")
    return "\n".join(L) + "\n"


def dedent(path):
    with open(path, encoding="utf-8") as f:
        code = f.read()
    if "`" in code or "\\\n" in code:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("".join(line.lstrip() for line in code.splitlines(True)))


def build(out):
    out = os.path.abspath(out)
    if out == ROOT or ROOT.startswith(out + os.sep):
        raise SystemExit("refusing to use %s as output" % out)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    for _l in LANGS[1:]:
        os.makedirs(os.path.join(out, _l))
    for _l in LANGS:
        os.makedirs(os.path.join(out, "" if _l == "en" else _l, "api"))
    widgets = have_widgets()
    for lang in LANGS:
        for page in PAGES:
            with open(os.path.join(out, out_file(lang, page)), "w", encoding="utf-8", newline="") as f:
                f.write(render(lang, page, widgets))
        account = os.path.join(out, out_file(lang, "account"))
        shutil.copy(account, os.path.join(os.path.dirname(account), "login.html"))
    for name in ("site.js", "home.js", "pages.js", "status.js", "api.js", "account.js", "qr.js", "swagger-init.js", "swagger-theme.css", "openapi.json", "theme.js", "_redirects", "robots.txt", "llms.txt", "favicon.ico", "apple-touch-icon.png", "manifest.webmanifest", "fe45005bf86cd602f4d2011ae7089699.txt"):
        shutil.copy(os.path.join(PUBLIC, name), os.path.join(out, name))
    dedent(os.path.join(out, "home.js"))
    with open(os.path.join(PUBLIC, "_headers"), encoding="utf-8") as f:
        headers = f.read().replace("script-src 'self'", "script-src 'self' " + THEME_HASH)
    with open(os.path.join(out, "_headers"), "w", encoding="utf-8", newline="") as f:
        f.write(headers)
    for name in ("styles", "home", "pages", "api"):
        with open(os.path.join(out, name + ".css"), "w", encoding="utf-8", newline="") as f:
            f.write(stylesheet(name))
    with open(os.path.join(PUBLIC, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = f.read()
    for rel in ("img/icon-192.png", "img/icon-512.png"):
        manifest = manifest.replace('"/%s"' % rel, '"%s"' % img_url(rel))
    with open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8", newline="") as f:
        f.write(manifest)
    with open(os.path.join(PAGES_DIR, "404.html"), encoding="utf-8") as f:
        notfound = f.read().replace('="/img/favicon.png"', '="%s"' % img_url("img/favicon.png")).replace('="/img/icon-96.png"', '="%s"' % img_url("img/icon-96.png"))
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8", newline="") as f:
        f.write(notfound)
    shutil.copytree(os.path.join(PUBLIC, "img"), os.path.join(out, "img"))
    shutil.copytree(os.path.join(PUBLIC, "fonts"), os.path.join(out, "fonts"))
    shutil.copytree(os.path.join(PUBLIC, "vendor"), os.path.join(out, "vendor"))
    shutil.copytree(os.path.join(PUBLIC, ".well-known"), os.path.join(out, ".well-known"))
    shutil.copytree(os.path.join(PUBLIC, "social"), os.path.join(out, "social"))
    if rates.DATA:
        os.makedirs(os.path.join(out, "live"))
        with open(os.path.join(out, "live", "rates.json"), "w", encoding="utf-8") as f:
            json.dump(hero.feed(rates.DATA), f, separators=(",", ":"))
        os.makedirs(os.path.join(out, "embed"))
        for lang in LANGS:
            with open(os.path.join(out, "embed", "dollar%s.html" % ("" if lang == "en" else "-" + lang)), "w", encoding="utf-8", newline="") as f:
                f.write(rates.widget(lang))
    with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8", newline="") as f:
        f.write(sitemap())
    print("built %d pages%s into %s" % (len(LANGS) * len(PAGES), " (with widgets)" if widgets else "", out))


class Text(HTMLParser):
    def __init__(self, lang=None, widgets=True):
        super().__init__(convert_charrefs=True)
        self.lang, self.widgets = lang, widgets
        self.stack = []
        self.parts = []
        self.attrs = []
        self.in_body = False
        self.marker_skip = False
        self.lds = []
        self.imgs = []
        self.links = []
        self._ld = None

    def ignoring(self):
        return self.marker_skip or any(e[1] for e in self.stack)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "body":
            self.in_body = True
        if tag == "script" and d.get("type") == "application/ld+json":
            self._ld = []
        for k in ("href", "src"):
            if k in d and tag != "html":
                self.links.append((tag, k, d[k]))
        for c in d.get("srcset", "").split(","):
            if c.strip():
                self.links.append((tag, "srcset", c.split()[0]))
        if tag == "img":
            self.imgs.append(d)
        if tag in VOID:
            if self.in_body and not self.ignoring():
                self.collect_attrs(d)
            return
        ignore = (
            tag in ("script", "style", "title")
            or (self.lang is not None and d.get("data-l") not in (None, self.lang))
            or d.get("id") in ("langCur",)
            or "data-lang-set" in d
            or "hreflang" in d
        )
        if self.in_body and not self.ignoring() and not ignore:
            self.collect_attrs(d)
        self.stack.append((tag, ignore))

    def collect_attrs(self, d):
        for k in ("alt", "aria-label"):
            if d.get(k):
                self.attrs.append(d[k])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack and self.stack[-1][0] != tag:
            self.stack.pop()
        if self.stack:
            self.stack.pop()
        if tag == "script" and self._ld is not None:
            self.lds.append("".join(self._ld))
            self._ld = None

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
        elif self.in_body and not self.ignoring():
            self.parts.append(data)

    def handle_comment(self, data):
        if self.lang is not None:
            if data == "widgets":
                self.marker_skip = not self.widgets
            elif data == "/widgets":
                self.marker_skip = False

    def text(self):
        return " ".join("".join(self.parts).split())


def parse(s, lang=None, widgets=True):
    t = Text(lang, widgets)
    t.feed(s)
    t.close()
    return t


def resolves(out, path):
    path = path.split("#")[0].split("?")[0]
    rel = path.lstrip("/")
    cands = [rel, rel + ".html", os.path.join(rel, "index.html")] if rel else ["index.html"]
    return any(os.path.isfile(os.path.join(out, c)) for c in cands)


def check(out):
    out = os.path.abspath(out)
    errs = []
    widgets = have_widgets()
    n = 0
    aasa = os.path.join(out, ".well-known", "apple-app-site-association")
    try:
        with open(aasa, encoding="utf-8") as fh:
            if not json.load(fh).get("webcredentials", {}).get("apps"):
                errs.append("apple-app-site-association: webcredentials.apps is empty")
    except (OSError, ValueError) as e:
        errs.append("apple-app-site-association: %s" % e)
    for lang in LANGS:
        for page in PAGES:
            name = "%s [%s]" % (page, lang)
            f = os.path.join(out, out_file(lang, page))
            if not os.path.isfile(f):
                errs.append(name + ": missing output")
                continue
            with open(f, encoding="utf-8") as fh:
                s = fh.read()
            n += 1
            if page == "api-docs" and any(x not in s for x in ("swagger-ui-bundle.js", "swagger-init.js", "swagger-ui.css")):
                errs.append(name + ": Swagger assets missing")
            if re.search(r"\bdata-l\s*=", s) or "data-lang-set" in s:
                errs.append(name + ": data-l or data-lang-set remains")
            exp = '<html lang="%s" dir="%s" data-lang="%s">' % (lang, "rtl" if lang == "fa" else "ltr", lang)
            if exp not in s:
                errs.append(name + ": wrong html attributes")
            if "fonts.googleapis.com" in s or "fonts.gstatic.com" in s:
                errs.append(name + ": references Google Fonts")
            t = parse(s)
            for mt in re.finditer(r"<([a-zA-Z][a-zA-Z0-9]*)((?:\s+[^\s<>=/\"']+(?:=(?:\"[^\"]*\"|'[^']*'|[^\s>\"']+))?)*)\s*/?>", s):
                names = re.findall(r"\s([^\s<>=/\"']+)(?:=(?:\"[^\"]*\"|'[^']*'|[^\s>\"']+))?", mt.group(2))
                dup = sorted({x for x in names if names.count(x) > 1})
                if dup:
                    errs.append("%s: duplicate attribute %s on <%s>" % (name, ", ".join(dup), mt.group(1)))
            body_s = re.sub(r"<script.*?</script>|<!--.*?-->", "", s, flags=re.S)
            ids = re.findall(r"<[a-zA-Z][^<>]*?\sid=\"([^\"]+)\"", body_s)
            twice = sorted({x for x in ids if ids.count(x) > 1})
            if twice:
                errs.append("%s: id used more than once: %s" % (name, ", ".join(twice)))
            levels = [int(x) for x in re.findall(r"<h([1-6])[\s>]", body_s)]
            if levels.count(1) != 1:
                errs.append("%s: expected exactly one h1, found %d" % (name, levels.count(1)))
            for prev, cur in zip(levels, levels[1:]):
                if cur > prev + 1:
                    errs.append("%s: heading level skipped (h%d followed by h%d)" % (name, prev, cur))
            if not re.search(r"<a[^>]*\shref=\"#main\"", s):
                errs.append(name + ": skip link to #main missing")
            if not re.search(r"\sid=\"main\"", s):
                errs.append(name + ": element with id=main missing")
            for img in t.imgs:
                if "lazy" == img.get("loading") and "fetchpriority" in img:
                    errs.append("%s: img %s has both loading=lazy and fetchpriority" % (name, img.get("src")))
            md = re.search(r'<meta name="description" content="([^"]*)">', s)
            if md and len(html.unescape(md.group(1))) > 160:
                errs.append("%s: meta description is %d chars, max 160" % (name, len(html.unescape(md.group(1)))))
            for img in t.imgs:
                if not re.fullmatch(r"\d+", img.get("width", "")) or not re.fullmatch(r"\d+", img.get("height", "")):
                    errs.append("%s: img %s lacks numeric width/height" % (name, img.get("src")))
            for tag, k, v in t.links:
                if not (v.startswith("/") and not v.startswith("//")) and not v.startswith("https://") and v != "#main":
                    errs.append("%s: relative or odd %s=%r on <%s>" % (name, k, v, tag))
                elif v.startswith("/") and not resolves(out, v):
                    errs.append("%s: %s=%r does not resolve to a file" % (name, k, v))
            if len(t.lds) != 1:
                errs.append("%s: expected 1 JSON-LD block, found %d" % (name, len(t.lds)))
            for raw in t.lds:
                try:
                    j = json.loads(raw)
                except ValueError as ex:
                    errs.append("%s: JSON-LD does not parse: %s" % (name, ex))
                    continue
                if "aggregateRating" in raw or '"review"' in raw.lower() or "Review" in raw:
                    errs.append(name + ": JSON-LD has rating/review data")
                types = [g.get("@type") for g in j["@graph"]]
                if page == "index":
                    want_t = ["Organization", "WebSite", "MobileApplication", "MobileApplication"]
                elif page in FAQ_PAGES:
                    want_t = ["FAQPage", "BreadcrumbList"]
                    if page == POST:
                        want_t.insert(1, "BlogPosting")
                else:
                    want_t = ["AboutPage" if page == "about" else "WebPage", "BreadcrumbList"]
                if types != want_t:
                    errs.append("%s: unexpected JSON-LD types %r" % (name, types))
            hre = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', s)
            want = [(_l, page_url(_l, page)) for _l in LANGS] + [("x-default", page_url("en", page))]
            if hre != want:
                errs.append("%s: hreflang set %r != %r" % (name, hre, want))
            can = re.findall(r'<link rel="canonical" href="([^"]+)">', s)
            if can != [page_url(lang, page)]:
                errs.append("%s: canonical %r != %s" % (name, can, page_url(lang, page)))
            if '<meta name="apple-itunes-app"' not in s:
                errs.append(name + ": apple-itunes-app missing")
            src = parse(read(page + ".html"), lang, widgets)
            if t.text() != src.text():
                a, b = t.text(), src.text()
                i = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
                errs.append("%s: visible text differs from source at %d: out=%r src=%r" % (name, i, a[i:i + 50], b[i:i + 50]))
            body_text = t.text() + " " + " ".join(t.attrs)
            if lang != "fa":
                if FA_RE.search(body_text.replace("قیمت", "").replace("فارسی", "")):
                    errs.append(name + ": Persian letters outside Persian pages")
            else:
                for v in t.attrs:
                    if LATIN_RE.search(v):
                        errs.append("%s: Latin text in alt/aria-label %r" % (name, v))
    sm = os.path.join(out, "sitemap.xml")
    if os.path.isfile(sm):
        x = open(sm, encoding="utf-8").read()
        if x.count("<loc>") != len(LANGS) * len(INDEXED) or x.count("<xhtml:link") != len(LANGS) * (len(LANGS) + 1) * len(INDEXED):
            errs.append("sitemap.xml: expected %d urls with alternates" % (len(LANGS) * len(INDEXED)))
        for lang in LANGS:
            for page in INDEXED:
                if "<loc>%s</loc>" % page_url(lang, page) not in x:
                    errs.append("sitemap.xml: missing " + page_url(lang, page))
    else:
        errs.append("sitemap.xml missing")
    for name in ("styles.css", "home.css", "pages.css", "api.css", "site.js", "home.js", "pages.js", "status.js", "api.js", "account.js", "qr.js", "swagger-init.js", "swagger-theme.css", "openapi.json", "theme.js", "_headers", "_redirects", "robots.txt", "llms.txt", "404.html", "favicon.ico", "apple-touch-icon.png", "manifest.webmanifest", "fe45005bf86cd602f4d2011ae7089699.txt"):
        if not os.path.isfile(os.path.join(out, name)):
            errs.append(name + " missing from output")
    versions = {}
    for root, _, files in os.walk(out):
        for fn in files:
            if fn.endswith(".html"):
                with open(os.path.join(root, fn), encoding="utf-8") as fh:
                    for path, v in re.findall(r'"(/[\w./-]+\.(?:css|js))\?v=(\d+)"', fh.read()):
                        versions.setdefault(path, set()).add(v)
    for path, vs in sorted(versions.items()):
        if len(vs) > 1:
            errs.append("%s: loaded under more than one version (%s)" % (path, ", ".join(sorted(vs))))
    if errs:
        print("CHECK FAILED (%d):" % len(errs))
        for e in errs:
            print("  - " + e)
        return 1
    print("check ok: %d pages, widgets section %s" % (n, "on" if widgets else "off"))
    return 0


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    out = args[0] if args else "out"
    if "--check" not in argv:
        build(out)
    return check(out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
