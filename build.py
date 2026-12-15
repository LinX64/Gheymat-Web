#!/usr/bin/env python3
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

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(ROOT, "pages")
PUBLIC = os.path.join(ROOT, "public")
SITE = "https://gheymatapp.com"
APPSTORE = "https://apps.apple.com/app/id6823214886"
PLAY = "https://play.google.com/store/apps/details?id=com.gheymat.app"
LANGS = ["en", "fa"] + ["de", "fr", "es", "it", "nl", "tr"]
VOID = {"meta", "link", "img", "input", "br", "hr", "area", "base", "col", "embed", "source", "track", "wbr"}
_IMG_HASH = {}


def img_url(rel):
    if rel not in _IMG_HASH:
        with open(os.path.join(PUBLIC, rel), "rb") as f:
            _IMG_HASH[rel] = hashlib.sha256(f.read()).hexdigest()[:10]
    return "/%s?h=%s" % (rel, _IMG_HASH[rel])


WIDGET_IMAGES = ["img/wg-small.png", "img/wg-medium.png", "img/wg-lock-circle.png", "img/wg-lock-rect.png"]
FA_RE = re.compile(r"[؀-ۿ]")
LATIN_RE = re.compile(r"[A-Za-z]")

META = {
    "features": {
        "en": {"title": "Gheymat AI features: prices, charts and Pro AI", "desc": "Gheymat AI features: 36 currencies, gold and coins with the time of each rate, history since 2018, a converter and Pro AI. Free on iPhone and Android."},
        "fa": {"title": "امکانات «قیمت»: نرخ، نمودار و هوش مصنوعی پرو", "desc": "امکانات «قیمت»: ۳۶ ارز، طلا و سکه با ساعت هر نرخ، تاریخچه از ۲۰۱۸، مبدل و هوش مصنوعی پرو. رایگان برای آیفون و اندروید."},
    },
    "index": {
        "en": {
            "title": "Gheymat AI: Tehran dollar rate, gold and coin prices today",
            "desc": "Iran exchange rate app: Tehran dollar, gold and coin prices in toman or rial, with the time on every price. Free for iPhone and Android, works offline.",
            "ogt": "Gheymat AI",
            "ogd": "Dollar, gold and coin prices in Tehran. Always fresh, always with the time.",
        },
        "fa": {
            "title": "قیمت دلار، طلا و سکه امروز | اپ قیمت",
            "desc": "اپ قیمت: نرخ ارز و دلار آزاد تهران، طلا و سکه به تومان یا ریال، با ساعت هر نرخ. رایگان برای آیفون و اندروید، آفلاین هم کار می‌کنه.",
            "ogt": "قیمت",
            "ogd": "قیمت دلار، طلا و سکه در تهران. همیشه جدید، با ساعت آپدیت.",
        },
    },
    "pro": {
        "en": {
            "title": "Gheymat AI Pro: price estimates, news and Pro tools",
            "desc": "Next-week estimates with a likely range, news that moves prices, Ask Gheymat and Pro tools like Holdings, Market map and Coin bubble.",
        },
        "fa": {
            "title": "قیمت پرو: پیش‌بینی قیمت دلار و حباب سکه",
            "desc": "برآورد هفته بعد با بازه محتمل، خبرهایی که روی قیمت اثر دارن، دارایی‌ها، نقشه بازار و حباب سکه. همه‌ش تو قیمت پرو، با اشتراک ماهانه یا سالانه.",
        },
    },
    "watch": {
        "en": {
            "title": "Gheymat AI for Apple Watch: rates on your wrist",
            "desc": "Your favourites, the rate and chart for any range up to a year, and complications on the watch face. The watch app is free.",
        },
        "fa": {
            "title": "قیمت ارز روی اپل واچ: نرخ‌ها رو مچت",
            "desc": "علاقه‌مندی‌هات، نرخ و نمودار هر بازه تا یک سال و کامپلیکیشن صفحه ساعت، همه روی مچت. اپ ساعت قیمت رایگانه و ساعت هر نرخ رو هم نشون می‌ده.",
        },
    },
    "about": {
        "en": {
            "title": "About Gheymat AI: Tehran dollar, gold and coin prices app",
            "desc": "Why Gheymat AI exists: an app for Tehran dollar, gold and coin prices with the time on every price, made by one independent developer. Read the story.",
        },
        "fa": {
            "title": "قیمت: درباره اپ قیمت دلار، طلا و سکه تهران",
            "desc": "چرا «قیمت» ساخته شد: اپ قیمت دلار، طلا و سکه تهران با ساعت کنار هر قیمت، ساخته یه سازنده مستقل. داستانش رو بخون.",
        },
    },
    "widgets": {
        "en": {
            "title": "Gheymat AI: Home Screen and Lock Screen widgets",
            "desc": "Prices at a glance on the Home Screen, Lock Screen and StandBy, with a short guide to add a widget and fix one that is not updating.",
        },
        "fa": {
            "title": "قیمت: ویجت قیمت دلار برای آیفون، اندروید، مک و اپل واچ",
            "desc": "ویجت قیمت ارز برای آیفون، آیپد، مک، اپل واچ و اندروید، با ساعت هر نرخ. راهنمای اضافه کردن ویجت و رفع مشکل آپدیت هم هست.",
        },
    },
    "privacy": {
        "en": {"title": "Gheymat AI Privacy Policy", "desc": "How Gheymat AI handles your data: what the app and this website collect, what stays on your device, and how to contact us with privacy questions."},
        "fa": {"title": "قیمت: سیاست حریم خصوصی", "desc": "اپ «قیمت» با داده‌های شما چطور رفتار می‌کند: اپ و این سایت چه چیزی جمع می‌کنند، چه چیزی روی دستگاه شما می‌ماند و چطور با ما تماس بگیرید."},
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
            "desc": "قیمت رو از اپ استور یا گوگل پلی بگیر: آیفون، آیپد، اپل واچ، مک و اندروید. نرخ دلار، طلا و سکه تهران، بدون تبلیغ.",
        },
    },
    "support": {
        "en": {"title": "Gheymat AI support: write to us", "desc": "Contact Gheymat AI support: send a question, feedback or a bug report about the app, widgets, the Apple Watch app or Gheymat Pro, and get a reply by email."},
        "fa": {"title": "قیمت: پشتیبانی و تماس", "desc": "تماس با پشتیبانی اپ «قیمت»: سوال، پیشنهاد یا گزارش مشکل درباره اپ، ویجت، اپل واچ یا قیمت پرو رو بفرست و جوابش رو با ایمیل بگیر."},
    },
    "delete-account": {
        "en": {"title": "Delete your Gheymat AI account", "desc": "How to delete your Gheymat AI account and its data: in the app under Profile, or by a request on the web. What is deleted, what is kept and how long it takes."},
        "fa": {"title": "قیمت: حذف حساب کاربری", "desc": "راه حذف حساب «قیمت» و داده‌هایش: از داخل اپ در بخش پروفایل یا با درخواست در وب. چه چیزی پاک می‌شود، چه چیزی می‌ماند و چقدر طول می‌کشد."},
    },
    "faq": {
        "en": {"title": "Gheymat AI FAQ: questions and answers", "desc": "Answers to common questions about Gheymat AI: where prices come from, Gheymat Pro and subscriptions, deleting your account, widgets and the Apple Watch app."},
        "fa": {"title": "قیمت: سوال‌های پرتکرار", "desc": "جواب سوال‌های پرتکرار درباره اپ «قیمت»: منبع قیمت‌ها، قیمت پرو و اشتراک، حذف حساب، ویجت و اپل واچ. اگه جوابت نبود، برامون بنویس."},
    },
    "toman-vs-rial": {
        "en": {"title": "Toman vs rial: what's the difference? | Gheymat AI", "desc": "Toman vs rial explained: 1 toman equals 10 rials. Learn how to convert in seconds, and switch between toman and rial in the free Gheymat AI app."},
        "fa": {"title": "تومان و ریال چه فرقی دارن؟ | قیمت", "desc": "فرق تومان و ریال رو ساده بدون: ۱ تومان = ۱۰ ریال. یاد بگیر سریع تبدیل کنی و تو اپ رایگان «قیمت» بین تومان و ریال جابه‌جا شی."},
    },
    "dollar-rate-tehran": {
        "en": {"title": "Dollar rate in Tehran: free market vs official | Gheymat AI", "desc": "What the free-market dollar rate in Tehran is, buy vs sell price, why it differs from the official rate, and how Gheymat AI shows it with its time."},
        "fa": {"title": "قیمت دلار بازار آزاد تهران | قیمت", "desc": "نرخ دلار بازار آزاد تهران چیه؟ قیمت خرید و فروش، فرقش با نرخ رسمی و اینکه «قیمت» چطور دلار رو با ساعتش، نمودار و ویجت نشون می‌ده."},
    },
    "free-market-vs-official-rate": {
        "en": {"title": "Free-market vs official rate in Iran | Gheymat AI", "desc": "Why Iran has a free-market rate and an official rate, which one families and traders abroad use, and where Gheymat AI's numbers come from."},
        "fa": {"title": "نرخ بازار آزاد و نرخ رسمی ایران | قیمت", "desc": "چرا ایران هم نرخ بازار آزاد داره هم نرخ رسمی، خانواده‌ها و تاجرهای خارج از ایران کدوم رو استفاده می‌کنن و عددهای «قیمت» از کجا میان."},
    },
    "rial-to-aed": {
        "en": {"title": "Toman and rial to UAE dirham (AED) | Gheymat AI", "desc": "How to read toman and rial and convert to the UAE dirham (AED) for people and firms in Dubai, and how to do it in the free Gheymat AI app."},
        "fa": {"title": "تبدیل تومان و ریال به درهم امارات (AED) | قیمت", "desc": "چطور تومان و ریال رو بخونیم و به درهم امارات (AED) تبدیل کنیم، مخصوص آدم‌ها و شرکت‌های دبی، و چطور تو اپ رایگان «قیمت» انجامش بدیم."},
    },
    "rial-to-try": {
        "en": {"title": "Toman and rial to Turkish lira (TRY) | Gheymat AI", "desc": "How to read toman and rial and convert to the Turkish lira (TRY) for people and firms in Istanbul, and how to do it in the free Gheymat AI app."},
        "fa": {"title": "تبدیل تومان و ریال به لیر ترکیه (TRY) | قیمت", "desc": "چطور تومان و ریال رو بخونیم و به لیر ترکیه (TRY) تبدیل کنیم، مخصوص آدم‌ها و شرکت‌های استانبول، و چطور تو اپ رایگان «قیمت» انجامش بدیم."},
    },
    "compare": {
        "en": {"title": "Gheymat AI vs Mesghal, Alanchand and Chand | Compare", "desc": "Compare Iran price apps: Gheymat AI, Mesghal, Alanchand and Chand. AI estimates, ads, widgets, Apple Watch, history and price, side by side."},
        "fa": {"title": "مقایسه اپ «قیمت» با مثقال، الان‌چند و چند", "desc": "مقایسه اپ‌های قیمت ارز و طلا: قیمت، مثقال، الان‌چند و چند. برآورد هوش مصنوعی، تبلیغ، ویجت، اپل واچ، تاریخچه و قیمت، کنار هم."},
    },
    "mesghal-alternative": {
        "en": {"title": "Mesghal alternative with AI and no ads | Gheymat AI", "desc": "Looking for a Mesghal alternative? Gheymat AI adds AI price estimates, AI news and Ask Gheymat, with no ads. Compare the features side by side."},
        "fa": {"title": "جایگزین مثقال با هوش مصنوعی و بدون تبلیغ | قیمت", "desc": "دنبال جایگزین مثقالی؟ «قیمت» برآورد قیمت با هوش مصنوعی، خلاصه خبر و «از قیمت بپرس» رو داره، بدون تبلیغ. امکانات رو کنار هم ببین."},
    },
    "blog": {
        "en": {"title": "Gheymat AI blog: reading Iran's prices", "desc": "Guides and notes from Gheymat AI: how to read the AI brief, the next-week estimate and Tehran's free-market prices."},
        "fa": {"title": "وبلاگ قیمت: خوندن قیمت‌های ایران", "desc": "راهنماها و یادداشت‌های «قیمت»: چطور خلاصه هوش مصنوعی، برآورد هفته بعد و قیمت‌های بازار آزاد تهران رو بخونیم."},
    },
    "how-to-read-the-ai-brief": {
        "en": {"title": "How to read the AI brief and next-week estimate | Gheymat AI", "desc": "What Gheymat AI's brief, AI news lines, next-week range and hit rate mean, how to check past estimates, and how to use them without over-reading."},
        "fa": {"title": "خلاصه هوش مصنوعی و برآورد هفته بعد رو چطور بخونیم | قیمت", "desc": "خلاصه، خبرهای یک‌خطی با هوش مصنوعی، بازه هفته بعد و نرخ موفقیت تو «قیمت» یعنی چی، چطور برآوردهای قبلی رو چک کنیم و زیادی بهشون تکیه نکنیم."},
    },
}
TRANSLATED_META = {
    "de": {
        "features": {"title": "Gheymat KI Funktionen: Preise, Diagramme und Pro-KI", "desc": "Funktionen von Gheymat KI: 36 Währungen, Gold und Münzen mit Uhrzeit jedes Kurses, Verlauf seit 2018, Umrechner und Pro-KI. Kostenlos auf iPhone und Android."},
        "index": {"title": "Gheymat KI: Dollar-, Gold- und Münzpreise in Teheran heute", "desc": "Dollarkurs in Teheran, Gold- und Münzpreise in Toman oder Rial, mit der Uhrzeit bei jedem Preis. Kostenlos für iPhone und Android, auch offline nutzbar.", "ogt": "Gheymat KI", "ogd": "Dollar-, Gold- und Münzpreise in Teheran. Immer aktuell, immer mit Uhrzeit."},
        "pro": {"title": "Gheymat Pro: Prognosen, Nachrichten und Pro-Tools", "desc": "Prognosen für die nächste Woche mit wahrscheinlicher Spanne, Nachrichten, die Preise bewegen, Ask Gheymat und Pro-Tools wie Bestände und Market map."},
        "download": {"title": "Gheymat KI herunterladen: iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat KI im App Store oder bei Google Play laden: iPhone, iPad, Apple Watch, Mac und Android. Dollar-, Gold- und Münzpreise in Teheran, ohne Werbung."},
        "watch": {"title": "Gheymat KI für Apple Watch: Kurse am Handgelenk", "desc": "Deine Favoriten, Kurs und Diagramm für jeden Zeitraum bis zu einem Jahr und Komplikationen auf dem Ziffernblatt. Die Watch-App ist kostenlos."},
        "widgets": {"title": "Gheymat KI: Widgets für Startbildschirm und Sperrbildschirm", "desc": "Preise auf einen Blick auf Startbildschirm, Sperrbildschirm und in StandBy, mit Anleitung zum Hinzufügen und Reparieren von Widgets."},
        "about": {"title": "Über Gheymat KI: Dollar-, Gold- und Münzpreise in Teheran", "desc": "Warum es Gheymat KI gibt: Dollar-, Gold- und Münzpreise aus Teheran, mit Uhrzeit bei jedem Preis, von einem unabhängigen Entwickler. Lies die Geschichte."},
        "privacy": {"title": "Gheymat KI Datenschutzerklärung", "desc": "Wie Gheymat KI mit Ihren Daten umgeht: was die App und diese Website erfassen, was auf Ihrem Gerät bleibt und wie Sie uns bei Datenschutzfragen erreichen."},
        "terms": {"title": "Gheymat KI Nutzungsbedingungen", "desc": "Nutzungsbedingungen für Gheymat KI und Gheymat Pro: Nutzung der App und ihrer Preise, Abos, Haftungsbeschränkung und Kontakt bei Fragen zu diesen Bedingungen."},
        "support": {"title": "Gheymat KI Support: Hilfe, FAQ und Kontakt", "desc": "Hilfe zu Gheymat KI: Antworten auf häufige Fragen zu Preisen, Widgets, der Apple-Watch-App und Gheymat Pro sowie Kontakt zum Support."},
        "delete-account": {"title": "Gheymat KI-Konto löschen", "desc": "So löschen Sie Ihr Gheymat KI-Konto und seine Daten: in der App unter Profile oder per Anfrage im Web. Was gelöscht wird, was bleibt und wie lange es dauert."},
        "faq": {"title": "Gheymat KI FAQ: Fragen und Antworten", "desc": "Antworten auf häufige Fragen zu Gheymat KI: woher die Preise kommen, Gheymat Pro und Abos, Konto löschen, Widgets und die Apple-Watch-App."},
        "toman-vs-rial": {"title": "Toman und Rial: Was ist der Unterschied? | Gheymat KI", "desc": "Toman und Rial erklärt: 1 Toman sind 10 Rial. So rechnest du in Sekunden um und wechselst in der kostenlosen Gheymat KI-App zwischen Toman und Rial."},
        "dollar-rate-tehran": {"title": "Dollarkurs in Teheran: freier Markt und offiziell", "desc": "Was der Dollarkurs auf dem freien Markt in Teheran ist, Kauf- und Verkaufspreis, warum er vom offiziellen Kurs abweicht und wie Gheymat KI ihn zeigt."},
        "free-market-vs-official-rate": {"title": "Freier Markt und offizieller Kurs im Iran | Gheymat KI", "desc": "Warum der Iran einen freien Marktkurs und einen offiziellen Kurs hat, welchen Familien und Händler im Ausland nutzen und woher die Zahlen von Gheymat KI kommen."},
        "rial-to-aed": {"title": "Toman und Rial in VAE-Dirham (AED) | Gheymat KI", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Dubai in VAE-Dirham (AED) um, auch in der kostenlosen Gheymat KI-App."},
        "rial-to-try": {"title": "Toman und Rial in türkische Lira (TRY) | Gheymat KI", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Istanbul in türkische Lira (TRY) um, auch in der kostenlosen Gheymat KI-App."},
        "compare": {"title": "Gheymat KI vs Mesghal, Alanchand, Chand | Vergleich", "desc": "Iran-Preis-Apps im Vergleich: Gheymat KI, Mesghal, Alanchand und Chand. KI-Prognosen, Werbung, Widgets, Apple Watch, Verlauf und Preis."},
        "mesghal-alternative": {"title": "Mesghal-Alternative mit KI und ohne Werbung | Gheymat KI", "desc": "Du suchst eine Mesghal-Alternative? Gheymat KI bietet KI-Prognosen, KI-Nachrichten und Ask Gheymat, ohne Werbung. Direkt im Vergleich."},
        "blog": {"title": "Gheymat KI Blog: Irans Preise lesen", "desc": "Ratgeber und Notizen von Gheymat KI: den KI-Tagesbrief, die Prognose für die nächste Woche und Teherans freie Marktkurse lesen."},
        "how-to-read-the-ai-brief": {"title": "KI-Brief und Wochenprognose lesen | Gheymat KI", "desc": "Was Brief, KI-Nachrichtenzeilen, Spanne für nächste Woche und Trefferquote von Gheymat KI bedeuten, wie du Prognosen prüfst und sie richtig nutzt."},
    },
    "fr": {
        "features": {"title": "Fonctions de Gheymat IA : prix, graphiques, IA Pro", "desc": "Fonctions de Gheymat IA : 36 devises, or et pièces avec l'heure de chaque cours, historique depuis 2018, convertisseur et IA Pro. Gratuit sur iPhone et Android."},
        "index": {"title": "Gheymat IA : dollar, or et pièces à Téhéran aujourd'hui", "desc": "Taux du dollar à Téhéran, prix de l'or et des pièces en toman ou rial, avec l'heure de chaque prix. Gratuit sur iPhone et Android, utilisable hors ligne.", "ogt": "Gheymat IA", "ogd": "Prix du dollar, de l'or et des pièces à Téhéran. Toujours à jour, toujours avec l'heure."},
        "pro": {"title": "Gheymat Pro : prévisions de prix, actualités et outils Pro", "desc": "Prévisions de la semaine suivante avec une fourchette probable, actualités qui font bouger les prix, Ask Gheymat et outils Pro comme Market map."},
        "download": {"title": "Télécharger Gheymat IA : iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat IA sur l'App Store ou Google Play : iPhone, iPad, Apple Watch, Mac et Android. Prix du dollar, de l'or et des pièces à Téhéran, sans pub."},
        "watch": {"title": "Gheymat IA pour Apple Watch : les cours au poignet", "desc": "Vos favoris, le cours et le graphique sur n'importe quelle période jusqu'à un an, et des complications sur le cadran. L'app Watch est gratuite."},
        "widgets": {"title": "Gheymat IA : widgets écran d'accueil et écran verrouillé", "desc": "Prix d'un coup d'œil sur l'écran d'accueil, l'écran verrouillé et en StandBy, avec un guide pour ajouter un widget et réparer une mise à jour bloquée."},
        "about": {"title": "À propos de Gheymat IA : prix du dollar et de l'or à Téhéran", "desc": "Pourquoi Gheymat IA existe : les prix du dollar, de l'or et des pièces à Téhéran avec l'heure, par un développeur indépendant. Lire l'histoire."},
        "privacy": {"title": "Gheymat IA : politique de confidentialité", "desc": "Comment Gheymat IA traite vos données : ce que l'app et ce site collectent, ce qui reste sur votre appareil, et comment nous contacter."},
        "terms": {"title": "Gheymat IA : conditions d'utilisation", "desc": "Conditions de Gheymat IA et Gheymat Pro : utilisation de l'app et des prix, abonnements, limites de responsabilité et contact pour ces conditions."},
        "support": {"title": "Gheymat IA : assistance, FAQ et contact", "desc": "Aide pour Gheymat IA : réponses aux questions fréquentes sur les prix, les widgets, l'app Apple Watch et Gheymat Pro, et contact du support."},
        "delete-account": {"title": "Supprimer votre compte Gheymat IA", "desc": "Comment supprimer votre compte Gheymat IA et ses données : dans l'app sous Profile, ou par demande sur le web. Ce qui est supprimé, conservé, et le délai."},
        "faq": {"title": "Gheymat IA : FAQ, questions et réponses", "desc": "Réponses aux questions fréquentes sur Gheymat IA : d'où viennent les prix, Gheymat Pro et abonnements, suppression du compte, widgets et app Apple Watch."},
        "toman-vs-rial": {"title": "Toman et rial : quelle différence ? | Gheymat IA", "desc": "Toman et rial expliqués : 1 toman = 10 rials. Apprends à convertir en quelques secondes et passe du toman au rial dans l'app gratuite Gheymat IA."},
        "dollar-rate-tehran": {"title": "Cours du dollar à Téhéran : marché libre et officiel", "desc": "Ce qu'est le cours du dollar sur le marché libre à Téhéran, prix d'achat et de vente, écart avec le cours officiel, et comment Gheymat IA l'affiche."},
        "free-market-vs-official-rate": {"title": "Marché libre et taux officiel en Iran | Gheymat IA", "desc": "Pourquoi l'Iran a un taux libre et un taux officiel, lequel utilisent familles et commerçants à l'étranger, et d'où viennent les chiffres de Gheymat IA."},
        "rial-to-aed": {"title": "Toman et rial en dirham des EAU (AED) | Gheymat IA", "desc": "Comment lire toman et rial et les convertir en dirham des EAU (AED) pour les particuliers et entreprises de Dubaï, et le faire dans l'app gratuite Gheymat IA."},
        "rial-to-try": {"title": "Toman et rial en livre turque (TRY) | Gheymat IA", "desc": "Comment lire toman et rial et les convertir en livre turque (TRY) pour les particuliers et entreprises d'Istanbul, et le faire dans l'app gratuite Gheymat IA."},
        "compare": {"title": "Gheymat IA vs Mesghal, Alanchand, Chand | Comparer", "desc": "Comparez les apps de prix iraniens : Gheymat IA, Mesghal, Alanchand et Chand. Prévisions IA, pubs, widgets, Apple Watch, historique et prix."},
        "mesghal-alternative": {"title": "Alternative à Mesghal avec IA et sans pub | Gheymat IA", "desc": "Vous cherchez une alternative à Mesghal ? Gheymat IA ajoute prévisions IA, actualités IA et Ask Gheymat, sans pub. Comparez les fonctions."},
        "blog": {"title": "Blog Gheymat IA : lire les prix de l'Iran", "desc": "Guides et notes de Gheymat IA : lire le résumé IA, la prévision de la semaine prochaine et les prix du marché libre de Téhéran."},
        "how-to-read-the-ai-brief": {"title": "Lire le résumé IA et la prévision de la semaine | Gheymat IA", "desc": "Ce que signifient le résumé, les lignes d'actualité IA, la fourchette de la semaine et le taux de réussite de Gheymat IA, et comment les utiliser."},
    },
    "es": {
        "features": {"title": "Funciones de Gheymat IA: precios, gráficos e IA Pro", "desc": "Funciones de Gheymat IA: 36 divisas, oro y monedas con la hora de cada cotización, historial desde 2018, conversor e IA Pro. Gratis en iPhone y Android."},
        "index": {"title": "Gheymat IA: dólar, oro y monedas en Teherán hoy", "desc": "Cotización del dólar en Teherán, precios del oro y las monedas en tomán o rial, con la hora de cada precio. Gratis para iPhone y Android, sin conexión.", "ogt": "Gheymat IA", "ogd": "Precios del dólar, el oro y las monedas en Teherán. Siempre actualizados, siempre con la hora."},
        "pro": {"title": "Gheymat Pro: estimaciones, noticias y herramientas Pro", "desc": "Estimaciones para la semana siguiente con un rango probable, noticias que mueven los precios, Ask Gheymat y herramientas Pro como Market map."},
        "download": {"title": "Descargar Gheymat IA: iPhone, iPad, Watch, Mac y Android", "desc": "Gheymat IA en la App Store o Google Play: iPhone, iPad, Apple Watch, Mac y Android. Precios del dólar, el oro y las monedas en Teherán, sin anuncios."},
        "watch": {"title": "Gheymat IA para Apple Watch: cotizaciones en tu muñeca", "desc": "Tus favoritos, la cotización y el gráfico de cualquier periodo hasta un año, y complicaciones en la esfera del reloj. La app para el reloj es gratis."},
        "widgets": {"title": "Gheymat IA: widgets para pantalla de inicio y de bloqueo", "desc": "Precios de un vistazo en la pantalla de inicio, la pantalla de bloqueo y StandBy, con una guía breve para añadir un widget y arreglar uno que no se actualiza."},
        "about": {"title": "Acerca de Gheymat IA: dólar, oro y monedas en Teherán", "desc": "Por qué existe Gheymat IA: precios del dólar, el oro y las monedas en Teherán con la hora de cada precio, creada por un desarrollador independiente."},
        "privacy": {"title": "Gheymat IA: política de privacidad", "desc": "Cómo gestiona Gheymat IA tus datos: qué recopilan la app y este sitio, qué se queda en tu dispositivo y cómo contactarnos por preguntas de privacidad."},
        "terms": {"title": "Gheymat IA: términos de uso", "desc": "Términos de uso de Gheymat IA y Gheymat Pro: cómo usar la app y sus precios, suscripciones, límites de responsabilidad y cómo contactarnos sobre estos términos."},
        "support": {"title": "Gheymat IA: soporte, preguntas frecuentes y contacto", "desc": "Ayuda para Gheymat IA: respuestas a preguntas comunes sobre precios, widgets, la app de Apple Watch y Gheymat Pro, y cómo contactar con soporte."},
        "delete-account": {"title": "Eliminar tu cuenta de Gheymat IA", "desc": "Cómo eliminar tu cuenta de Gheymat IA y sus datos: en la app, en Profile, o con una solicitud en la web. Qué se borra, qué se conserva y cuánto tarda."},
        "faq": {"title": "Gheymat IA: preguntas frecuentes y respuestas", "desc": "Respuestas a preguntas comunes sobre Gheymat IA: de dónde salen los precios, Gheymat Pro y suscripciones, eliminar tu cuenta, widgets y la app de Apple Watch."},
        "toman-vs-rial": {"title": "Toman y rial: ¿cuál es la diferencia? | Gheymat IA", "desc": "Toman y rial explicados: 1 toman son 10 rials. Aprende a convertir en segundos y cambia entre toman y rial en la app gratuita Gheymat IA."},
        "dollar-rate-tehran": {"title": "Dólar en Teherán: mercado libre y oficial | Gheymat IA", "desc": "Qué es la cotización del dólar en el mercado libre de Teherán, precio de compra y venta, por qué difiere de la oficial y cómo Gheymat IA la muestra con su hora."},
        "free-market-vs-official-rate": {"title": "Mercado libre y tasa oficial en Irán | Gheymat IA", "desc": "Por qué Irán tiene una tasa de mercado libre y una oficial, cuál usan familias y comerciantes en el extranjero y de dónde salen los números de Gheymat IA."},
        "rial-to-aed": {"title": "Toman y rial a dírham de los EAU (AED) | Gheymat IA", "desc": "Cómo leer toman y rial y convertirlos a dírham de los EAU (AED) para personas y empresas en Dubái, y hacerlo en la app gratuita Gheymat IA."},
        "rial-to-try": {"title": "Toman y rial a lira turca (TRY) | Gheymat IA", "desc": "Cómo leer toman y rial y convertirlos a lira turca (TRY) para personas y empresas en Estambul, y hacerlo en la app gratuita Gheymat IA."},
        "compare": {"title": "Gheymat IA vs Mesghal, Alanchand, Chand | Comparar", "desc": "Compara apps de precios de Irán: Gheymat IA, Mesghal, Alanchand y Chand. Estimaciones IA, anuncios, widgets, Apple Watch, historial y precio."},
        "mesghal-alternative": {"title": "Alternativa a Mesghal con IA y sin anuncios | Gheymat IA", "desc": "¿Buscas una alternativa a Mesghal? Gheymat IA suma estimaciones IA, noticias IA y Ask Gheymat, sin anuncios. Compara las funciones."},
        "blog": {"title": "Blog de Gheymat IA: cómo leer los precios de Irán", "desc": "Guías y notas de Gheymat IA: cómo leer el resumen con IA, la estimación de la próxima semana y los precios del mercado libre de Teherán."},
        "how-to-read-the-ai-brief": {"title": "Cómo leer el resumen IA y la estimación semanal | Gheymat IA", "desc": "Qué significan el resumen, las líneas de noticias IA, el rango de la próxima semana y la tasa de acierto de Gheymat IA, y cómo usarlos."},
    },
    "it": {
        "features": {"title": "Funzioni di Gheymat IA: prezzi, grafici e IA Pro", "desc": "Funzioni di Gheymat IA: 36 valute, oro e monete con l'ora di ogni quotazione, storico dal 2018, convertitore e IA Pro. Gratis su iPhone e Android."},
        "index": {"title": "Gheymat IA: dollaro, oro e monete a Teheran oggi", "desc": "Cambio del dollaro a Teheran, prezzi di oro e monete in toman o rial, con l'orario di ogni prezzo. Gratis per iPhone e Android, funziona anche offline.", "ogt": "Gheymat IA", "ogd": "Prezzi del dollaro, dell'oro e delle monete a Teheran. Sempre aggiornati, sempre con l'orario."},
        "pro": {"title": "Gheymat Pro: previsioni di prezzo, notizie e strumenti Pro", "desc": "Previsioni per la settimana successiva con un intervallo probabile, notizie che muovono i prezzi, Ask Gheymat e strumenti Pro come Market map."},
        "download": {"title": "Scarica Gheymat IA: iPhone, iPad, Watch, Mac e Android", "desc": "Gheymat IA su App Store o Google Play: iPhone, iPad, Apple Watch, Mac e Android. Prezzi di dollaro, oro e monete a Teheran, senza pubblicità."},
        "watch": {"title": "Gheymat IA per Apple Watch: le quotazioni al polso", "desc": "I tuoi preferiti, la quotazione e il grafico per qualsiasi intervallo fino a un anno, e complicazioni sul quadrante. L'app per l'orologio è gratuita."},
        "widgets": {"title": "Gheymat IA: widget per schermata Home e schermata di blocco", "desc": "Prezzi a colpo d'occhio su schermata Home, schermata di blocco e StandBy, con una breve guida per aggiungere un widget e risolvere quello bloccato."},
        "about": {"title": "Informazioni su Gheymat IA: dollaro, oro e monete a Teheran", "desc": "Perché esiste Gheymat IA: prezzi del dollaro, dell'oro e delle monete a Teheran con l'orario di ogni prezzo, creata da uno sviluppatore indipendente."},
        "privacy": {"title": "Gheymat IA: informativa sulla privacy", "desc": "Come Gheymat IA gestisce i tuoi dati: cosa raccolgono l'app e questo sito, cosa resta sul tuo dispositivo e come contattarci per domande sulla privacy."},
        "terms": {"title": "Gheymat IA: termini di utilizzo", "desc": "Termini di utilizzo di Gheymat IA e Gheymat Pro: come usare l'app e i suoi prezzi, abbonamenti, limiti di responsabilità e come contattarci su questi termini."},
        "support": {"title": "Gheymat IA: assistenza, FAQ e contatti", "desc": "Aiuto per Gheymat IA: risposte alle domande più frequenti su prezzi, widget, app per Apple Watch e Gheymat Pro, e come contattare l'assistenza."},
        "delete-account": {"title": "Elimina il tuo account Gheymat IA", "desc": "Come eliminare il tuo account Gheymat IA e i suoi dati: nell'app, in Profile, o con una richiesta sul web. Cosa viene eliminato, cosa resta e quanto ci vuole."},
        "faq": {"title": "Gheymat IA: FAQ, domande e risposte", "desc": "Risposte alle domande più frequenti su Gheymat IA: da dove vengono i prezzi, Gheymat Pro e abbonamenti, eliminare l'account, widget e app per Apple Watch."},
        "toman-vs-rial": {"title": "Toman e rial: che differenza c'è? | Gheymat IA", "desc": "Toman e rial spiegati: 1 toman sono 10 rial. Scopri come convertire in pochi secondi e passa da toman a rial nell'app gratuita Gheymat IA."},
        "dollar-rate-tehran": {"title": "Dollaro a Teheran: mercato libero e ufficiale | Gheymat IA", "desc": "Cos'è il cambio del dollaro sul mercato libero di Teheran, prezzo di acquisto e vendita, perché differisce dall'ufficiale e come Gheymat IA lo mostra."},
        "free-market-vs-official-rate": {"title": "Mercato libero e cambio ufficiale in Iran | Gheymat IA", "desc": "Perché l'Iran ha un cambio del mercato libero e uno ufficiale, quale usano famiglie e commercianti all'estero e da dove vengono i numeri di Gheymat IA."},
        "rial-to-aed": {"title": "Toman e rial in dirham degli EAU (AED) | Gheymat IA", "desc": "Come leggere toman e rial e convertirli in dirham degli EAU (AED) per persone e aziende a Dubai, anche nell'app gratuita Gheymat IA."},
        "rial-to-try": {"title": "Toman e rial in lira turca (TRY) | Gheymat IA", "desc": "Come leggere toman e rial e convertirli in lira turca (TRY) per persone e aziende a Istanbul, anche nell'app gratuita Gheymat IA."},
        "compare": {"title": "Gheymat IA, Mesghal, Alanchand e Chand a confronto", "desc": "Confronta le app di prezzi per l'Iran: Gheymat IA, Mesghal, Alanchand e Chand. Previsioni IA, pubblicità, widget, Apple Watch, storico e prezzo."},
        "mesghal-alternative": {"title": "Alternativa a Mesghal con IA e senza pubblicità | Gheymat IA", "desc": "Cerchi un'alternativa a Mesghal? Gheymat IA aggiunge previsioni IA, notizie IA e Ask Gheymat, senza pubblicità. Confronta le funzioni."},
        "blog": {"title": "Blog di Gheymat IA: leggere i prezzi dell'Iran", "desc": "Guide e note di Gheymat IA: come leggere la sintesi IA, la previsione per la prossima settimana e i prezzi del mercato libero di Teheran."},
        "how-to-read-the-ai-brief": {"title": "Come leggere la sintesi IA e la previsione | Gheymat IA", "desc": "Cosa significano sintesi, notizie IA, intervallo della prossima settimana e tasso di riuscita di Gheymat IA, e come usarli senza esagerare."},
    },
    "nl": {
        "features": {"title": "Gheymat AI-functies: prijzen, grafieken en Pro-AI", "desc": "Gheymat AI-functies: 36 valuta's, goud en munten met de tijd van elke koers, geschiedenis sinds 2018, omrekenen en Pro-AI. Gratis op iPhone en Android."},
        "index": {"title": "Gheymat AI: dollar-, goud- en muntprijzen in Teheran vandaag", "desc": "Dollarkoers in Teheran, goud- en muntprijzen in toman of rial, met het tijdstip bij elke prijs. Gratis voor iPhone en Android, ook offline te gebruiken.", "ogt": "Gheymat AI", "ogd": "Dollar-, goud- en muntprijzen in Teheran. Altijd actueel, altijd met het tijdstip."},
        "pro": {"title": "Gheymat Pro: prijsverwachtingen, nieuws en Pro-tools", "desc": "Verwachtingen voor de komende week met een waarschijnlijke bandbreedte, nieuws dat prijzen beweegt, Ask Gheymat en Pro-tools zoals Market map."},
        "download": {"title": "Gheymat AI downloaden: iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat AI uit de App Store of Google Play: iPhone, iPad, Apple Watch, Mac en Android. Dollar-, goud- en muntprijzen in Teheran, zonder advertenties."},
        "watch": {"title": "Gheymat AI voor Apple Watch: koersen op je pols", "desc": "Je favorieten, de koers en de grafiek voor elke periode tot een jaar, en complicaties op de wijzerplaat. De watch-app is gratis."},
        "widgets": {"title": "Gheymat AI: widgets voor beginscherm en vergrendelscherm", "desc": "Prijzen in één oogopslag op beginscherm, vergrendelscherm en StandBy, met een korte gids om een widget toe te voegen of te repareren."},
        "about": {"title": "Over Gheymat AI: dollar-, goud- en muntprijzen in Teheran", "desc": "Waarom Gheymat AI bestaat: prijzen van dollar, goud en munten in Teheran met het tijdstip bij elke prijs, gemaakt door een onafhankelijke ontwikkelaar."},
        "privacy": {"title": "Gheymat AI: privacybeleid", "desc": "Hoe Gheymat AI met je gegevens omgaat: wat de app en deze website verzamelen, wat op je apparaat blijft en hoe je ons bereikt met privacyvragen."},
        "terms": {"title": "Gheymat AI: gebruiksvoorwaarden", "desc": "Gebruiksvoorwaarden van Gheymat AI en Gheymat Pro: gebruik van de app en prijzen, abonnementen, aansprakelijkheid en contact over deze voorwaarden."},
        "support": {"title": "Gheymat AI: hulp, veelgestelde vragen en contact", "desc": "Hulp voor Gheymat AI: antwoorden op veelgestelde vragen over prijzen, widgets, de Apple Watch-app en Gheymat Pro, en hoe je support bereikt."},
        "delete-account": {"title": "Je Gheymat AI-account verwijderen", "desc": "Zo verwijder je je Gheymat AI-account en de gegevens: in de app onder Profile of met een verzoek op het web. Wat wordt verwijderd, wat blijft en de duur."},
        "faq": {"title": "Gheymat AI: veelgestelde vragen en antwoorden", "desc": "Antwoorden op veelgestelde vragen over Gheymat AI: herkomst van de prijzen, Gheymat Pro en abonnementen, je account verwijderen, widgets en de Apple Watch-app."},
        "toman-vs-rial": {"title": "Toman en rial: wat is het verschil? | Gheymat AI", "desc": "Toman en rial uitgelegd: 1 toman is 10 rial. Zo reken je in seconden om en wissel je in de gratis Gheymat AI-app tussen toman en rial."},
        "dollar-rate-tehran": {"title": "Dollarkoers in Teheran: vrije markt en officieel", "desc": "Wat de dollarkoers op de vrije markt in Teheran is, koop- en verkoopprijs, waarom hij afwijkt van de officiële koers en hoe Gheymat AI hem met tijdstip toont."},
        "free-market-vs-official-rate": {"title": "Vrije markt en officiële koers in Iran | Gheymat AI", "desc": "Waarom Iran een vrijemarktkoers en een officiële koers heeft, welke gezinnen en handelaren in het buitenland gebruiken en waar Gheymat AI ze haalt."},
        "rial-to-aed": {"title": "Toman en rial naar VAE-dirham (AED) | Gheymat AI", "desc": "Zo lees je toman en rial en reken je om naar VAE-dirham (AED) voor mensen en bedrijven in Dubai, ook in de gratis Gheymat AI-app."},
        "rial-to-try": {"title": "Toman en rial naar Turkse lira (TRY) | Gheymat AI", "desc": "Zo lees je toman en rial en reken je om naar Turkse lira (TRY) voor mensen en bedrijven in Istanbul, ook in de gratis Gheymat AI-app."},
        "compare": {"title": "Gheymat AI vs Mesghal, Alanchand en Chand | Vergelijk", "desc": "Vergelijk Iraanse prijs-apps: Gheymat AI, Mesghal, Alanchand en Chand. AI-verwachtingen, advertenties, widgets, Apple Watch, geschiedenis en prijs."},
        "mesghal-alternative": {"title": "Mesghal-alternatief met AI zonder reclame | Gheymat AI", "desc": "Een alternatief voor Mesghal? Gheymat AI voegt AI-verwachtingen, AI-nieuws en Ask Gheymat toe, zonder advertenties. Vergelijk de functies."},
        "blog": {"title": "Gheymat AI-blog: de prijzen van Iran lezen", "desc": "Gidsen en notities van Gheymat AI: zo lees je het AI-overzicht, de verwachting voor volgende week en de vrije-marktprijzen van Teheran."},
        "how-to-read-the-ai-brief": {"title": "Zo lees je het AI-overzicht en de verwachting | Gheymat AI", "desc": "Wat het overzicht, de AI-nieuwsregels, de bandbreedte voor volgende week en het slagingspercentage van Gheymat AI betekenen en hoe je ze gebruikt."},
    },
    "tr": {
        "features": {"title": "Gheymat AI özellikleri: fiyat, grafik ve Pro AI", "desc": "Gheymat AI özellikleri: 36 para birimi, altın ve sikke, her kurun saatiyle; 2018'den beri geçmiş, çevirici ve Pro AI. iPhone ve Android'de ücretsiz."},
        "index": {"title": "Gheymat: bugün Tahran'da dolar, altın ve sikke fiyatları", "desc": "Tahran'da dolar kuru, altın ve sikke fiyatları toman veya rial olarak, her fiyatın saatiyle. iPhone ve Android için ücretsiz, çevrimdışı da çalışır.", "ogt": "Gheymat", "ogd": "Tahran'da dolar, altın ve sikke fiyatları. Her zaman güncel, her zaman saatiyle."},
        "pro": {"title": "Gheymat Pro: fiyat tahminleri, haberler ve Pro araçları", "desc": "Fiyatları etkileyen haberler, olası aralıkla gelecek hafta tahminleri, Ask Gheymat ve Varlıklar, Market map ve Coin bubble gibi Pro araçları."},
        "download": {"title": "Gheymat'i indirin: iPhone, iPad, Watch, Mac, Android", "desc": "Gheymat'i App Store veya Google Play'den edinin: iPhone, iPad, Apple Watch, Mac ve Android. Tahran dolar, altın ve sikke fiyatları, reklamsız."},
        "watch": {"title": "Gheymat Apple Watch için: kurlar bileğinizde", "desc": "Favorileriniz, bir yıla kadar her aralık için kur ve grafik, saat yüzünde komplikasyonlar. Saat uygulaması ücretsiz, fiyatlar bileğinizde bir bakışta."},
        "widgets": {"title": "Gheymat: Ana Ekran ve Kilit Ekranı widget'ları", "desc": "Ana Ekran, Kilit Ekranı ve StandBy'da bir bakışta fiyatlar; widget ekleme ve güncellenmeyen widget'ı düzeltme için kısa rehber."},
        "about": {"title": "Gheymat hakkında: Tahran dolar, altın ve sikke fiyatları", "desc": "Gheymat neden var: her fiyatın saatiyle Tahran dolar, altın ve sikke fiyatları, bağımsız bir geliştiricinin yaptığı uygulama. Hikayeyi okuyun."},
        "privacy": {"title": "Gheymat Gizlilik Politikası", "desc": "Gheymat verilerinizle nasıl ilgilenir: uygulama ve bu web sitesi neleri toplar, neler cihazınızda kalır ve gizlilik soruları için bize nasıl ulaşırsınız."},
        "terms": {"title": "Gheymat Kullanım Koşulları", "desc": "Gheymat ve Gheymat Pro kullanım koşulları: uygulama ve fiyatların kullanımı, abonelikler, sorumluluk sınırları ve bu koşullara dair iletişim."},
        "support": {"title": "Gheymat destek: yardım, SSS ve iletişim", "desc": "Gheymat yardımı: fiyatlar, widget'lar, Apple Watch uygulaması ve Gheymat Pro hakkında sık sorulan soruların yanıtları ve destekle nasıl iletişime geçeceğiniz."},
        "delete-account": {"title": "Gheymat hesabınızı silin", "desc": "Gheymat hesabınızı ve verilerini silme: uygulamada Profile bölümünden ya da web üzerinden talep ederek. Nelerin silindiği, nelerin kaldığı ve süre."},
        "faq": {"title": "Gheymat SSS: sorular ve yanıtlar", "desc": "Gheymat hakkında sık sorulan soruların yanıtları: fiyatlar nereden geliyor, Gheymat Pro ve abonelikler, hesabı silme, widget'lar ve Apple Watch uygulaması."},
        "toman-vs-rial": {"title": "Toman ve rial: fark nedir? | Gheymat", "desc": "Toman ve rial açıklaması: 1 toman 10 rialdir. Saniyeler içinde nasıl çevireceğinizi öğrenin ve ücretsiz Gheymat uygulamasında toman ile rial arasında geçin."},
        "dollar-rate-tehran": {"title": "Tahran'da dolar kuru: serbest piyasa ve resmi", "desc": "Tahran serbest piyasa dolar kuru nedir, alış ve satış fiyatı, resmi kurdan neden farklı olduğu ve Gheymat'in doları saatiyle nasıl gösterdiği."},
        "free-market-vs-official-rate": {"title": "İran'da serbest piyasa ve resmi kur | Gheymat", "desc": "İran'ın neden hem serbest piyasa hem resmi kuru olduğu, yurt dışındaki aileler ve tüccarların hangisini kullandığı ve Gheymat rakamlarının nereden geldiği."},
        "rial-to-aed": {"title": "Toman ve rial'den BAE dirhemi (AED) | Gheymat", "desc": "Dubai'deki kişi ve firmalar için toman ve rial nasıl okunur, BAE dirhemi (AED) karşılığına nasıl çevrilir; ücretsiz Gheymat uygulamasında nasıl yapılır."},
        "rial-to-try": {"title": "Toman ve rial'den Türk lirası (TRY) | Gheymat", "desc": "İstanbul'daki kişi ve firmalar için toman ve rial nasıl okunur, Türk lirası (TRY) karşılığına nasıl çevrilir; ücretsiz Gheymat uygulamasında nasıl yapılır."},
        "compare": {"title": "Gheymat, Mesghal, Alanchand ve Chand karşılaştırması", "desc": "İran fiyat uygulamalarını karşılaştırın: Gheymat, Mesghal, Alanchand ve Chand. Yapay zeka tahmini, reklam, widget, Apple Watch, geçmiş ve fiyat."},
        "mesghal-alternative": {"title": "Yapay zekalı, reklamsız Mesghal alternatifi | Gheymat", "desc": "Mesghal alternatifi mi arıyorsunuz? Gheymat; yapay zeka tahmini, yapay zeka haberleri ve Ask Gheymat sunar, reklamsızdır. Özellikleri karşılaştırın."},
        "blog": {"title": "Gheymat blogu: İran fiyatlarını okumak", "desc": "Gheymat'ten rehberler ve notlar: yapay zeka özetini, gelecek hafta tahminini ve Tahran serbest piyasa fiyatlarını nasıl okursunuz."},
        "how-to-read-the-ai-brief": {"title": "Yapay zeka özeti ve tahmin nasıl okunur | Gheymat", "desc": "Gheymat'in özetinin, yapay zeka haber satırlarının, gelecek hafta aralığının ve isabet oranının ne anlama geldiği ve bunların nasıl kullanılacağı."},
    },
}
for _code, _pages in TRANSLATED_META.items():
    for _p, _m in _pages.items():
        META[_p][_code] = _m

for _p in ("features", "pro", "watch", "download", "widgets", "about", "privacy", "terms", "support", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "compare", "mesghal-alternative", "blog", "how-to-read-the-ai-brief"):
    for _l in LANGS:
        META[_p][_l]["ogt"] = META[_p][_l]["title"]
        META[_p][_l]["ogd"] = META[_p][_l]["desc"]

for _l in LANGS:
    META["index"][_l]["ogt"] = META["index"][_l]["title"]

OG_ALT = {
    "en": "Gheymat AI app showing Tehran dollar, gold and coin prices",
    "fa": "اپ قیمت با نرخ دلار، طلا و سکه در تهران",
    "de": "Gheymat KI-App mit Dollar-, Gold- und Münzpreisen in Teheran",
    "fr": "Application Gheymat IA affichant les prix du dollar, de l'or et des pièces à Téhéran",
    "es": "App Gheymat IA con precios del dólar, el oro y las monedas en Teherán",
    "it": "App Gheymat IA con i prezzi del dollaro, dell'oro e delle monete a Teheran",
    "nl": "Gheymat AI-app met dollar-, goud- en muntprijzen in Teheran",
    "tr": "Tahran dolar, altın ve sikke fiyatlarını gösteren Gheymat uygulaması",
}
APP_DESC = {
    "en": "Tehran free-market rates for currencies, gold, coins and 7 cryptocurrencies, each with the time it is from.",
    "fa": "نرخ بازار آزاد تهران برای ارز، طلا، سکه و ۷ رمزارز، کنار هرکدوم ساعتش.",
    "de": "Freie Marktkurse aus Teheran für Währungen, Gold, Münzen und 7 Kryptowährungen, jeweils mit der Uhrzeit des Kurses.",
    "fr": "Cours du marché libre de Téhéran pour les devises, l'or, les pièces et 7 cryptomonnaies, chacun avec l'heure de son relevé.",
    "es": "Cotizaciones del mercado libre de Teherán para divisas, oro, monedas y 7 criptomonedas, cada una con la hora de su dato.",
    "it": "Quotazioni del mercato libero di Teheran per valute, oro, monete e 7 criptovalute, ciascuna con l'orario del dato.",
    "nl": "Koersen van de Teheraanse vrije markt voor valuta's, goud, munten en 7 cryptomunten, elk met het tijdstip van de koers.",
    "tr": "Tahran serbest piyasa kurları: para birimleri, altın, sikkeler ve 7 kripto para, her birinde verinin saatiyle.",
}
LANG_NAME = {
    "en": "English",
    "fa": "فارسی",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "it": "Italiano",
    "nl": "Nederlands",
    "tr": "Türkçe",
}

FA_ATTR = {
    "Today around the world card with a world map and market stats": "کارت «امروز در جهان» با نقشهٔ جهان و آمار بازار",
    "Favourites list with EUR and AED rates and sparklines": "فهرست علاقه‌مندی‌ها با نرخ یورو و درهم و نمودارهای کوچک",
    "US dollar chart with range tabs from 1D to All": "نمودار دلار با برگه‌های بازه از ۱ روز تا همه",
    "Converter card turning US dollars into toman": "مبدلی که دلار آمریکا را به تومان تبدیل می‌کند",
    "Today's brief card with an AI badge": "کارت خلاصهٔ امروز با نشان هوش مصنوعی",
    "Ask about any rate input bar with a send button": "نوار ورودی «از هر نرخ بپرس» با دکمهٔ ارسال",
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
    "Insights screen with the daily AI brief": "بخش تحلیل با بریف روزانهٔ هوش مصنوعی",
    "Ask Gheymat answering a price question": "پاسخ «از قیمت بپرس» به یک سؤال قیمتی",
    "Price alert set on a currency": "هشدار قیمت تنظیم‌شده برای یک ارز",
    "Holdings screen with values in toman": "بخش دارایی‌ها با ارزش به تومان",
    "Dollar price chart with daily history since 2018": "نمودار قیمت دلار با تاریخچهٔ روزانه از ۲۰۱۸",
    "Markets list with currencies, gold and coins": "فهرست بازارها با ارز، طلا و سکه",
    "Converter screen with amounts in two currencies": "صفحهٔ مبدل با مبلغ در دو ارز",
    "Favourites list with pinned prices": "فهرست موردعلاقه‌ها با قیمت‌های سنجاق‌شده",
    "Converter turning 100 US dollars into toman": "تبدیل ۱۰۰ دلار آمریکا به تومان",
    "Appearance settings with a live preview of the theme": "تنظیمات ظاهر با پیش‌نمایش زنده‌ی تم",
    "Features": "ویژگی‌ها",
    "Alert when a rate crosses your level": "هشدار وقتی نرخ به عددی که تعیین کردی می‌رسه",
    "Prices with an AI brief and a dollar chart": "قیمت‌ها با خلاصهٔ هوش مصنوعی و نمودار دلار",
    "Holdings valued at today's rates, with a total value": "دارایی‌ها با ارزش کل به نرخ امروز",
    "Favourites list with the rates you follow": "فهرست علاقه‌مندی‌ها با نرخ‌هایی که دنبال می‌کنی",
    "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "جواب «از قیمت بپرس» به این سؤال که دلار این هفته بالا می‌ره یا نه، با بازهٔ هفتهٔ بعد",
}

ATTRS = {
    "fa": FA_ATTR,
    "de": {
        "Today around the world card with a world map and market stats": "Karte „Heute weltweit“ mit Weltkarte und Marktwerten",
        "Favourites list with EUR and AED rates and sparklines": "Favoriten-Liste mit EUR- und AED-Kursen und Minikurven",
        "US dollar chart with range tabs from 1D to All": "Dollar-Diagramm mit Zeitraumtabs von 1T bis Alle",
        "Converter card turning US dollars into toman": "Umrechner, der US-Dollar in Toman umrechnet",
        "Today's brief card with an AI badge": "Heutiges Briefing mit KI-Kennzeichnung",
        "Ask about any rate input bar with a send button": "Eingabezeile „Zu jedem Kurs fragen“ mit Senden-Taste",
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
        "Converter turning 100 US dollars into toman": "Umrechner, der 100 US-Dollar in Toman umrechnet",
        "Appearance settings with a live preview of the theme": "Darstellung mit Live-Vorschau des Themes",
        "Features": "Funktionen",
        "Alert when a rate crosses your level": "Warnung, wenn ein Kurs deine Schwelle erreicht",
        "Prices with an AI brief and a dollar chart": "Preise mit KI-Brief und Dollar-Diagramm",
        "Holdings valued at today's rates, with a total value": "Bestände zu heutigen Kursen mit Gesamtwert",
        "Favourites list with the rates you follow": "Favoritenliste mit den Kursen, die du verfolgst",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat beantwortet, ob der Dollar diese Woche steigt, mit Spanne für nächste Woche",
        "Screenshots": "Bildschirmfotos aus der App",
    },
    "fr": {
        "Today around the world card with a world map and market stats": "Carte « Aujourd'hui dans le monde » avec carte du monde et chiffres",
        "Favourites list with EUR and AED rates and sparklines": "Liste des favoris avec les cours EUR et AED et les mini-graphiques",
        "US dollar chart with range tabs from 1D to All": "Graphique du dollar avec onglets de période de 1J à Tout",
        "Converter card turning US dollars into toman": "Convertisseur qui transforme des dollars US en toman",
        "Today's brief card with an AI badge": "Carte du brief du jour avec badge IA",
        "Ask about any rate input bar with a send button": "Champ « Poser une question sur un cours » avec bouton d'envoi",
        "Persian theme price block over the pattern background": "Bloc de prix du thème persan sur le motif de fond",
        "Close": "Fermer",
        "Main": "Navigation principale",
        "Theme": "Apparence",
        "Language": "Langue",
        "Footer": "Pied de page",
        "Gheymat AI prices screen": "Écran des prix de Gheymat IA",
        "Gheymat AI on Apple Watch": "Gheymat IA sur Apple Watch",
        "Converter screen": "Écran du convertisseur",
        "Persian converter": "Convertisseur persan",
        "Holdings screen": "Écran des avoirs",
        "Pro estimate screen": "Écran des prévisions Pro",
        "Favourites on Apple Watch": "Favoris sur Apple Watch",
        "Dollar detail on Apple Watch": "Détail du dollar sur Apple Watch",
        "One-year range on Apple Watch": "Plage d'un an sur Apple Watch",
        "Watch face complications": "Complications du cadran",
        "Medium widget": "Widget moyen",
        "Home Screen widgets": "Widgets de l'écran d'accueil",
        "Lock Screen widgets": "Widgets de l'écran verrouillé",
        "Lock Screen widget": "Widget de l'écran verrouillé",
        "Gheymat AI price list": "Liste des prix dans Gheymat IA",
        "Dollar detail screen": "Écran de détail du dollar",
        "Prices screen": "Écran des prix",
        "QR code for the App Store listing": "Code QR pour l'App Store",
        "QR code for Google Play listing": "Code QR pour Google Play",
        "Scrollable prices screen preview": "Aperçu défilable de l'écran des prix",
        "Gheymat AI on Mac": "Gheymat IA sur Mac",
        "Gheymat AI on Android": "Gheymat IA sur Android",
        "Markets list with dollar, euro and dirham rates in toman": "Liste des marchés avec les cours du dollar, de l'euro et du dirham en toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Analyses avec résumé du jour, climat des actualités et fourchette de la semaine prochaine",
        "AI brief card with the next-week estimate": "Carte du résumé du jour avec la prévision de la semaine suivante",
        "US dollar price with an interactive chart": "Prix du dollar américain avec un graphique interactif",
        "Insights screen with the daily AI brief": "Écran Analyses avec le briefing IA quotidien",
        "Ask Gheymat answering a price question": "Ask Gheymat répond à une question sur les prix",
        "Price alert set on a currency": "Alerte de prix réglée sur une devise",
        "Holdings screen with values in toman": "Écran Avoirs avec les valeurs en toman",
        "Dollar price chart with daily history since 2018": "Graphique du dollar avec historique quotidien depuis 2018",
        "Markets list with currencies, gold and coins": "Liste des marchés avec devises, or et pièces",
        "Converter screen with amounts in two currencies": "Convertisseur avec montants en deux devises",
        "Favourites list with pinned prices": "Liste des favoris avec les prix épinglés",
        "Converter turning 100 US dollars into toman": "Convertisseur qui change 100 dollars américains en toman",
        "Appearance settings with a live preview of the theme": "Réglages d'apparence avec l'aperçu en direct du thème",
        "Features": "Fonctionnalités",
        "Alert when a rate crosses your level": "Alerte quand un cours atteint votre seuil",
        "Prices with an AI brief and a dollar chart": "Prix avec un résumé IA et le graphique du dollar",
        "Holdings valued at today's rates, with a total value": "Avoirs valorisés aux cours du jour, avec la valeur totale",
        "Favourites list with the rates you follow": "Liste de favoris avec les cours que vous suivez",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat répond si le dollar va monter cette semaine, avec une fourchette pour la semaine prochaine",
        "Screenshots": "Captures d'écran de l'app",
    },
    "es": {
        "Today around the world card with a world map and market stats": "Tarjeta «Hoy en el mundo» con mapa mundial y cifras del mercado",
        "Favourites list with EUR and AED rates and sparklines": "Lista de favoritos con tipos EUR y AED y minigráficos",
        "US dollar chart with range tabs from 1D to All": "Gráfico del dólar con pestañas de rango de 1D a Todo",
        "Converter card turning US dollars into toman": "Conversor de dólares estadounidenses a toman",
        "Today's brief card with an AI badge": "Tarjeta del resumen de hoy con distintivo de IA",
        "Ask about any rate input bar with a send button": "Campo «Pregunta por cualquier tipo» con botón de enviar",
        "Persian theme price block over the pattern background": "Bloque de precio del tema persa sobre el fondo de patrón",
        "Close": "Cerrar",
        "Main": "Navegación principal",
        "Theme": "Apariencia",
        "Language": "Idioma",
        "Footer": "Pie de página",
        "Gheymat AI prices screen": "Pantalla de precios de Gheymat IA",
        "Gheymat AI on Apple Watch": "Gheymat IA en Apple Watch",
        "Converter screen": "Pantalla del convertidor",
        "Persian converter": "Convertidor persa",
        "Holdings screen": "Pantalla de posiciones",
        "Pro estimate screen": "Pantalla de estimación Pro",
        "Favourites on Apple Watch": "Favoritos en Apple Watch",
        "Dollar detail on Apple Watch": "Detalle del dólar en Apple Watch",
        "One-year range on Apple Watch": "Rango de un año en Apple Watch",
        "Watch face complications": "Complicaciones de la esfera",
        "Medium widget": "Widget mediano",
        "Home Screen widgets": "Widgets de la pantalla de inicio",
        "Lock Screen widgets": "Widgets de la pantalla de bloqueo",
        "Lock Screen widget": "Widget de la pantalla de bloqueo",
        "Gheymat AI price list": "Lista de precios en Gheymat IA",
        "Dollar detail screen": "Pantalla de detalle del dólar",
        "Prices screen": "Pantalla de precios",
        "QR code for the App Store listing": "Código QR para la App Store",
        "QR code for Google Play listing": "Código QR para Google Play",
        "Scrollable prices screen preview": "Vista previa desplazable de la pantalla de precios",
        "Gheymat AI on Mac": "Gheymat IA en Mac",
        "Gheymat AI on Android": "Gheymat IA en Android",
        "Markets list with dollar, euro and dirham rates in toman": "Lista de mercados con cotizaciones del dólar, el euro y el dírham en tomanes",
        "Insights with a daily brief, news mood and a next-week estimate range": "Análisis con resumen del día, ánimo de las noticias y rango de la próxima semana",
        "AI brief card with the next-week estimate": "Tarjeta del resumen del día con la estimación de la próxima semana",
        "US dollar price with an interactive chart": "Precio del dólar estadounidense con un gráfico interactivo",
        "Insights screen with the daily AI brief": "Pantalla de análisis con el resumen diario de IA",
        "Ask Gheymat answering a price question": "Ask Gheymat respondiendo una pregunta de precios",
        "Price alert set on a currency": "Alerta de precio configurada para una divisa",
        "Holdings screen with values in toman": "Pantalla de posiciones con valores en tomanes",
        "Dollar price chart with daily history since 2018": "Gráfico del dólar con historial diario desde 2018",
        "Markets list with currencies, gold and coins": "Lista de mercados con divisas, oro y monedas",
        "Converter screen with amounts in two currencies": "Conversor con cantidades en dos divisas",
        "Favourites list with pinned prices": "Lista de favoritos con precios fijados",
        "Converter turning 100 US dollars into toman": "Conversor que cambia 100 dólares estadounidenses a tomanes",
        "Appearance settings with a live preview of the theme": "Ajustes de apariencia con vista previa en directo del tema",
        "Features": "Funciones",
        "Alert when a rate crosses your level": "Alerta cuando una cotización llega a tu nivel",
        "Prices with an AI brief and a dollar chart": "Precios con un resumen de IA y el gráfico del dólar",
        "Holdings valued at today's rates, with a total value": "Posiciones valoradas a las cotizaciones de hoy, con el valor total",
        "Favourites list with the rates you follow": "Lista de favoritos con las cotizaciones que sigues",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat responde si el dólar subirá esta semana, con un rango para la próxima semana",
        "Screenshots": "Capturas de pantalla de la app",
    },
    "it": {
        "Today around the world card with a world map and market stats": "Scheda «Oggi nel mondo» con mappa mondiale e dati di mercato",
        "Favourites list with EUR and AED rates and sparklines": "Elenco dei preferiti con cambi EUR e AED e minigrafici",
        "US dollar chart with range tabs from 1D to All": "Grafico del dollaro con schede di periodo da 1G a Tutto",
        "Converter card turning US dollars into toman": "Convertitore da dollari USA a toman",
        "Today's brief card with an AI badge": "Scheda del brief di oggi con badge IA",
        "Ask about any rate input bar with a send button": "Campo «Chiedi di qualsiasi cambio» con pulsante invio",
        "Persian theme price block over the pattern background": "Blocco prezzo del tema persiano sopra lo sfondo a motivi",
        "Close": "Chiudi",
        "Main": "Navigazione principale",
        "Theme": "Aspetto",
        "Language": "Lingua",
        "Footer": "Piè di pagina",
        "Gheymat AI prices screen": "Schermata dei prezzi di Gheymat IA",
        "Gheymat AI on Apple Watch": "Gheymat IA su Apple Watch",
        "Converter screen": "Schermata del convertitore",
        "Persian converter": "Convertitore persiano",
        "Holdings screen": "Schermata delle posizioni",
        "Pro estimate screen": "Schermata delle previsioni Pro",
        "Favourites on Apple Watch": "Preferiti su Apple Watch",
        "Dollar detail on Apple Watch": "Dettaglio del dollaro su Apple Watch",
        "One-year range on Apple Watch": "Intervallo di un anno su Apple Watch",
        "Watch face complications": "Complicazioni del quadrante",
        "Medium widget": "Widget medio",
        "Home Screen widgets": "Widget della schermata Home",
        "Lock Screen widgets": "Widget della schermata di blocco",
        "Lock Screen widget": "Widget della schermata di blocco",
        "Gheymat AI price list": "Elenco dei prezzi in Gheymat IA",
        "Dollar detail screen": "Schermata di dettaglio del dollaro",
        "Prices screen": "Schermata dei prezzi",
        "QR code for the App Store listing": "Codice QR per l'App Store",
        "QR code for Google Play listing": "Codice QR per Google Play",
        "Scrollable prices screen preview": "Anteprima scorrevole della schermata dei prezzi",
        "Gheymat AI on Mac": "Gheymat IA su Mac",
        "Gheymat AI on Android": "Gheymat IA su Android",
        "Markets list with dollar, euro and dirham rates in toman": "Elenco dei mercati con i cambi di dollaro, euro e dirham in toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Insight con riepilogo del giorno, clima delle notizie e intervallo della prossima settimana",
        "AI brief card with the next-week estimate": "Scheda del riepilogo del giorno con la stima della prossima settimana",
        "US dollar price with an interactive chart": "Prezzo del dollaro USA con un grafico interattivo",
        "Insights screen with the daily AI brief": "Schermata Analisi con il briefing IA giornaliero",
        "Ask Gheymat answering a price question": "Ask Gheymat risponde a una domanda sui prezzi",
        "Price alert set on a currency": "Avviso di prezzo impostato su una valuta",
        "Holdings screen with values in toman": "Schermata posizioni con valori in toman",
        "Dollar price chart with daily history since 2018": "Grafico del dollaro con storico giornaliero dal 2018",
        "Markets list with currencies, gold and coins": "Elenco dei mercati con valute, oro e monete",
        "Converter screen with amounts in two currencies": "Convertitore con importi in due valute",
        "Favourites list with pinned prices": "Elenco dei preferiti con prezzi fissati",
        "Converter turning 100 US dollars into toman": "Convertitore che trasforma 100 dollari USA in toman",
        "Appearance settings with a live preview of the theme": "Impostazioni dell'aspetto con anteprima dal vivo del tema",
        "Features": "Funzioni",
        "Alert when a rate crosses your level": "Avviso quando un tasso raggiunge il tuo livello",
        "Prices with an AI brief and a dollar chart": "Prezzi con un riepilogo IA e il grafico del dollaro",
        "Holdings valued at today's rates, with a total value": "Posizioni valutate ai tassi di oggi, con il valore totale",
        "Favourites list with the rates you follow": "Elenco dei preferiti con i tassi che segui",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat risponde se il dollaro salirà questa settimana, con l'intervallo della prossima",
        "Screenshots": "Schermate dell'app",
    },
    "nl": {
        "Today around the world card with a world map and market stats": "Kaart 'Vandaag in de wereld' met wereldkaart en marktcijfers",
        "Favourites list with EUR and AED rates and sparklines": "Favorietenlijst met EUR- en AED-koersen en minigrafieken",
        "US dollar chart with range tabs from 1D to All": "Dollargrafiek met periodetabs van 1D tot Alles",
        "Converter card turning US dollars into toman": "Omrekenen van Amerikaanse dollars naar toman",
        "Today's brief card with an AI badge": "Kaart van de dagelijkse brief met AI-label",
        "Ask about any rate input bar with a send button": "Invoerveld 'Vraag naar elke koers' met verzendknop",
        "Persian theme price block over the pattern background": "Prijsblok van het Perzische thema over het patroon",
        "Close": "Sluiten",
        "Main": "Hoofdnavigatie",
        "Theme": "Weergave",
        "Language": "Taal",
        "Footer": "Voettekst",
        "Gheymat AI prices screen": "Prijsscherm van Gheymat AI",
        "Gheymat AI on Apple Watch": "Gheymat AI op Apple Watch",
        "Converter screen": "Scherm van de omrekenaar",
        "Persian converter": "Perzische omrekenaar",
        "Holdings screen": "Scherm Bezittingen",
        "Pro estimate screen": "Scherm met Pro-verwachting",
        "Favourites on Apple Watch": "Favorieten op Apple Watch",
        "Dollar detail on Apple Watch": "Dollardetails op Apple Watch",
        "One-year range on Apple Watch": "Bereik van één jaar op Apple Watch",
        "Watch face complications": "Complicaties van de wijzerplaat",
        "Medium widget": "Middelgrote widget",
        "Home Screen widgets": "Widgets voor het beginscherm",
        "Lock Screen widgets": "Widgets voor het vergrendelscherm",
        "Lock Screen widget": "Widget voor het vergrendelscherm",
        "Gheymat AI price list": "Prijslijst in Gheymat AI",
        "Dollar detail screen": "Detailscherm van de dollar",
        "Prices screen": "Prijzenscherm",
        "QR code for the App Store listing": "QR-code voor de App Store",
        "QR code for Google Play listing": "QR-code voor Google Play",
        "Scrollable prices screen preview": "Scrollbare voorbeeldweergave van het prijzenscherm",
        "Gheymat AI on Mac": "Gheymat AI op de Mac",
        "Gheymat AI on Android": "Gheymat AI op Android",
        "Markets list with dollar, euro and dirham rates in toman": "Marktenlijst met koersen van dollar, euro en dirham in toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Inzichten met dagoverzicht, nieuwsstemming en bandbreedte voor volgende week",
        "AI brief card with the next-week estimate": "Kaart met het dagoverzicht en de verwachting voor volgende week",
        "US dollar price with an interactive chart": "Prijs van de Amerikaanse dollar met een interactieve grafiek",
        "Insights screen with the daily AI brief": "Inzichtenscherm met de dagelijkse AI-briefing",
        "Ask Gheymat answering a price question": "Ask Gheymat beantwoordt een prijsvraag",
        "Price alert set on a currency": "Prijsmelding ingesteld op een valuta",
        "Holdings screen with values in toman": "Bezittingenscherm met waarden in toman",
        "Dollar price chart with daily history since 2018": "Dollargrafiek met dagelijkse geschiedenis sinds 2018",
        "Markets list with currencies, gold and coins": "Marktlijst met valuta, goud en munten",
        "Converter screen with amounts in two currencies": "Converter met bedragen in twee valuta",
        "Favourites list with pinned prices": "Favorietenlijst met vastgezette prijzen",
        "Converter turning 100 US dollars into toman": "Omrekenaar die 100 Amerikaanse dollar omzet in toman",
        "Appearance settings with a live preview of the theme": "Weergave-instellingen met een live voorbeeld van het thema",
        "Features": "Functies",
        "Alert when a rate crosses your level": "Melding wanneer een koers jouw niveau bereikt",
        "Prices with an AI brief and a dollar chart": "Prijzen met een AI-samenvatting en de dollargrafiek",
        "Holdings valued at today's rates, with a total value": "Bezittingen gewaardeerd tegen de koersen van vandaag, met totaalwaarde",
        "Favourites list with the rates you follow": "Favorietenlijst met de koersen die je volgt",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat beantwoordt of de dollar deze week stijgt, met bandbreedte voor volgende week",
        "Screenshots": "Schermafbeeldingen van de app",
    },
    "tr": {
        "Today around the world card with a world map and market stats": "Dünya genelinde bugün kartı, dünya haritası ve piyasa verileriyle",
        "Favourites list with EUR and AED rates and sparklines": "EUR ve AED kurlu favoriler listesi ve mini grafikler",
        "US dollar chart with range tabs from 1D to All": "1G'den Tümü'ne dönem sekmeli dolar grafiği",
        "Converter card turning US dollars into toman": "ABD dolarını tomana çeviren çevirici",
        "Today's brief card with an AI badge": "Yapay zeka rozetli günün özeti kartı",
        "Ask about any rate input bar with a send button": "Herhangi bir kur hakkında sorma alanı ve gönder düğmesi",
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
        "Converter turning 100 US dollars into toman": "100 ABD dolarını tomana çeviren dönüştürücü",
        "Appearance settings with a live preview of the theme": "Temanın canlı önizlemesiyle görünüm ayarları",
        "Features": "Özellikler",
        "Alert when a rate crosses your level": "Bir kur seviyenize ulaştığında bildirim",
        "Prices with an AI brief and a dollar chart": "Yapay zekâ özeti ve dolar grafiğiyle fiyatlar",
        "Holdings valued at today's rates, with a total value": "Bugünkü kurlarla değerlenmiş varlıklar ve toplam değer",
        "Favourites list with the rates you follow": "Takip ettiğiniz kurlarla favoriler listesi",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat, doların bu hafta yükselip yükselmeyeceğini gelecek hafta aralığıyla yanıtlıyor",
        "Screenshots": "Uygulamadan ekran görüntüleri",
    },
}

def page_path(lang, page):
    if lang == "en":
        return "/" if page == "index" else "/" + page
    return "/%s/" % lang if page == "index" else "/%s/%s" % (lang, page)


def page_url(lang, page):
    return SITE + page_path(lang, page)


def out_file(lang, page):
    return ("" if lang == "en" else lang + "/") + page + ".html"


def read(path):
    with open(os.path.join(PAGES_DIR, path), encoding="utf-8", newline="") as f:
        return f.read()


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


PAGES = ["index", "pro", "watch", "features"] + (["widgets"] if have_widgets() else []) + ["about", "privacy", "terms", "support", "download", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "compare", "mesghal-alternative", "blog", "how-to-read-the-ai-brief"]
POST = "how-to-read-the-ai-brief"
FAQ_PAGES = ("faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try", "how-to-read-the-ai-brief")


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
                return '<picture><source type="image/webp" srcset="%s">%s</picture>' % (img_url(webp), build_tag(tag, new, selfclose))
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


APP_FEATURES = "Tehran dollar, gold and coin prices; toman or rial; time on every price; interactive charts; Markets; offline; widgets; Apple Watch; themes and app icons"
APP_SHOTS_IOS = ["img/feat/09-favourites.png", "img/feat/02-markets.png", "img/feat/03-detail.png", "img/feat/04-convert.png"]
APP_SHOTS = ["img/feat/09-favourites.png", "img/feat/03-detail.png", "img/feat/02-markets.png", "img/feat/04-convert.png"]


def app_node(lang, os_name, store, shots=APP_SHOTS):
    return {"@type": "MobileApplication", "name": "Gheymat AI", "operatingSystem": os_name,
            "applicationCategory": "FinanceApplication", "applicationSubCategory": "Currency exchange rates",
            "url": store, "downloadUrl": store, "image": SITE + "/img/icon.png",
            "screenshot": [SITE + img_url(x) for x in shots],
            "featureList": APP_FEATURES, "description": APP_DESC[lang], "inLanguage": ["en", "fa"],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock"}}


def ld_json(lang, page, faq):
    org = {"@id": SITE + "/#org"}
    site = {"@id": SITE + "/#site"}
    if page == "index":
        graph = [
            {"@type": "Organization", "@id": SITE + "/#org", "name": "Gheymat AI", "alternateName": ["Gheymat", "قیمت", "Gheimat", "Gheymat app"],
             "url": SITE + "/", "logo": SITE + "/img/icon.png",
             "sameAs": [APPSTORE, PLAY, "https://www.instagram.com/gheymat.app/", "https://t.me/gheymat_fresh"]},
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
            {"@type": "ListItem", "position": 2, "name": m["title"], "item": u}]}
        graph = [main, crumbs]
        if page == POST:
            graph.insert(1, {"@type": "BlogPosting", "@id": u + "#post", "headline": m["title"].split(" | ")[0], "datePublished": "2026-12-15",
                             "dateModified": lastmod("pages/" + page + ".html"), "inLanguage": lang,
                             "author": {"@type": "Organization", "name": "Gheymat AI", "url": SITE + "/"},
                             "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "Gheymat AI",
                                           "logo": {"@type": "ImageObject", "url": SITE + "/img/icon.png"}},
                             "image": SITE + img_url("img/og.jpg"), "mainEntityOfPage": u})
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return s.replace("</", "<\\/")


def head_html(lang, page, faq):
    m = META[page][lang]
    e = html.escape
    u = page_url(lang, page)
    loc = {"en": "en_US", "fa": "fa_IR", "de": "de_DE", "fr": "fr_FR", "es": "es_ES", "it": "it_IT", "nl": "nl_NL", "tr": "tr_TR"}
    L = []
    a = L.append
    a('<meta charset="utf-8">')
    a('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
    a('<script src="/theme.js?v=10"></script>')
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
    a('<meta name="robots" content="%s">' % ("index, follow, max-image-preview:large" if page == "index" else "index, follow"))
    a('<script type="application/ld+json">%s</script>' % ld_json(lang, page, faq))
    a('<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">')
    a('<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0a0a0b">')
    a('<meta name="apple-itunes-app" content="app-id=6823214886">')
    a('<link rel="icon" href="/favicon.ico" sizes="32x32">')
    a('<link rel="icon" href="%s" type="image/png">' % img_url("img/icon.png"))
    a('<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
    a('<link rel="manifest" href="/manifest.webmanifest">')
    a('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' % img_url("fonts/lexend-latin.woff2"))
    if lang == "fa":
        a('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' % img_url("fonts/vazirmatn-arabic.woff2"))
    a('<link rel="stylesheet" href="/styles.css?v=118">')
    return "\n".join(L) + "\n"


def render(lang, page, widgets):
    p = Rewriter(lang, page, widgets)
    src = read(page + ".html")
    p.hero_done = "fetchpriority" in src
    p.feed(src)
    p.close()
    if p.stack:
        raise ValueError("%s: unclosed %r" % (page, p.stack[-1][0]))
    if page in FAQ_PAGES and not p.faq:
        raise ValueError("no FAQ found")
    return "".join(p.out).replace("@@HEAD@@", head_html(lang, page, p.faq), 1)


def lastmod(path):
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
        for page in PAGES:
            L.append("  <url>")
            L.append("    <loc>%s</loc>" % page_url(lang, page))
            L.append("    <lastmod>%s</lastmod>" % lastmod("pages/" + page + ".html"))
            for _l in LANGS:
                L.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (_l, page_url(_l, page)))
            L.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % page_url("en", page))
            L.append("  </url>")
    L.append("</urlset>")
    return "\n".join(L) + "\n"


def build(out):
    out = os.path.abspath(out)
    if out == ROOT or ROOT.startswith(out + os.sep):
        raise SystemExit("refusing to use %s as output" % out)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    for _l in LANGS[1:]:
        os.makedirs(os.path.join(out, _l))
    widgets = have_widgets()
    for lang in LANGS:
        for page in PAGES:
            with open(os.path.join(out, out_file(lang, page)), "w", encoding="utf-8", newline="") as f:
                f.write(render(lang, page, widgets))
    for name in ("site.js", "theme.js", "_headers", "robots.txt", "llms.txt", "favicon.ico", "apple-touch-icon.png", "manifest.webmanifest", "fe45005bf86cd602f4d2011ae7089699.txt"):
        shutil.copy(os.path.join(PUBLIC, name), os.path.join(out, name))
    with open(os.path.join(PUBLIC, "styles.css"), encoding="utf-8") as f:
        css = re.sub(r"url\(/(fonts/[^)]+\.woff2)\)", lambda m: "url(%s)" % img_url(m.group(1)), f.read())
    with open(os.path.join(out, "styles.css"), "w", encoding="utf-8", newline="") as f:
        f.write(css)
    with open(os.path.join(PUBLIC, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = f.read()
    for rel in ("img/icon-192.png", "img/icon-512.png"):
        manifest = manifest.replace('"/%s"' % rel, '"%s"' % img_url(rel))
    with open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8", newline="") as f:
        f.write(manifest)
    with open(os.path.join(PAGES_DIR, "404.html"), encoding="utf-8") as f:
        notfound = f.read().replace('="/img/icon.png"', '="%s"' % img_url("img/icon.png")).replace('="/img/icon-96.png"', '="%s"' % img_url("img/icon-96.png"))
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8", newline="") as f:
        f.write(notfound)
    shutil.copytree(os.path.join(PUBLIC, "img"), os.path.join(out, "img"))
    shutil.copytree(os.path.join(PUBLIC, "fonts"), os.path.join(out, "fonts"))
    shutil.copytree(os.path.join(PUBLIC, ".well-known"), os.path.join(out, ".well-known"))
    shutil.copytree(os.path.join(PUBLIC, "social"), os.path.join(out, "social"))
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
        if x.count("<loc>") != len(LANGS) * len(PAGES) or x.count("<xhtml:link") != len(LANGS) * (len(LANGS) + 1) * len(PAGES):
            errs.append("sitemap.xml: expected %d urls with alternates" % (len(LANGS) * len(PAGES)))
        for lang in LANGS:
            for page in PAGES:
                if "<loc>%s</loc>" % page_url(lang, page) not in x:
                    errs.append("sitemap.xml: missing " + page_url(lang, page))
    else:
        errs.append("sitemap.xml missing")
    for name in ("styles.css", "site.js", "theme.js", "_headers", "robots.txt", "llms.txt", "404.html", "favicon.ico", "apple-touch-icon.png", "manifest.webmanifest", "fe45005bf86cd602f4d2011ae7089699.txt"):
        if not os.path.isfile(os.path.join(out, name)):
            errs.append(name + " missing from output")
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
