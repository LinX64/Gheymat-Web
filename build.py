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
SITE = "https://gheymatapp.com"
APPSTORE = "https://apps.apple.com/app/id6823214886"
PLAY = "https://play.google.com/store/apps/details?id=com.gheymat.app"
LANGS = ["en", "fa"] + ["de", "fr", "es", "it", "nl", "tr"]
VOID = {"meta", "link", "img", "input", "br", "hr", "area", "base", "col", "embed", "source", "track", "wbr"}
_IMG_HASH = {}


def img_url(rel):
    if rel not in _IMG_HASH:
        with open(os.path.join(ROOT, rel), "rb") as f:
            _IMG_HASH[rel] = hashlib.sha256(f.read()).hexdigest()[:10]
    return "/%s?h=%s" % (rel, _IMG_HASH[rel])


WIDGET_IMAGES = ["img/wg-small.png", "img/wg-medium.png", "img/wg-lock-circle.png", "img/wg-lock-rect.png"]
FA_RE = re.compile(r"[؀-ۿ]")
LATIN_RE = re.compile(r"[A-Za-z]")

META = {
    "index": {
        "en": {
            "title": "Gheymat: Dollar rate in Tehran, gold and coin prices today",
            "desc": "Iran exchange rate app: Tehran dollar, gold and coin prices in toman or rial, with the time on every price. Free for iPhone and Android, works offline.",
            "ogt": "Gheymat",
            "ogd": "Dollar, gold and coin prices in Tehran. Always fresh, always with the time.",
        },
        "fa": {
            "title": "قیمت دلار، طلا و سکه امروز | اپ قیمت",
            "desc": "اپ قیمت، نرخ دلار، طلا و سکه تهران به تومان یا ریال، با ساعت هر نرخ. رایگان برای آیفون و اندروید و آفلاین هم کار می‌کنه.",
            "ogt": "قیمت",
            "ogd": "قیمت دلار، طلا و سکه در تهران. همیشه جدید، با ساعت آپدیت.",
        },
    },
    "pro": {
        "en": {
            "title": "Gheymat Pro: price estimates, news and Pro tools",
            "desc": "Next-week estimates with a likely range, news that moves prices, Ask Gheymat and Pro tools like Holdings, Market map and Coin bubble.",
        },
        "fa": {
            "title": "قیمت پرو: پیش‌بینی قیمت دلار و حباب سکه",
            "desc": "برآورد هفته بعد با بازه محتمل، خبرهایی که روی قیمت اثر دارن، دارایی‌ها، نقشه بازار و حباب سکه. همه‌ش تو قیمت پرو، با اشتراک ماهانه یا سالانه.",
        },
    },
    "watch": {
        "en": {
            "title": "Gheymat for Apple Watch: rates on your wrist",
            "desc": "Your favourites, the rate and chart for any range up to a year, and complications on the watch face. The watch app is free.",
        },
        "fa": {
            "title": "قیمت ارز روی اپل واچ: نرخ‌ها رو مچت",
            "desc": "علاقه‌مندی‌هات، نرخ و نمودار هر بازه تا یک سال و کامپلیکیشن صفحه ساعت، همه روی مچت. اپ ساعت قیمت رایگانه و ساعت هر نرخ رو هم نشون می‌ده.",
        },
    },
    "about": {
        "en": {
            "title": "About Gheymat: Tehran dollar, gold and coin prices app",
            "desc": "Why Gheymat exists: an app for Tehran dollar, gold and coin prices with the time on every price, made by one independent developer. Read the story.",
        },
        "fa": {
            "title": "قیمت: درباره اپ قیمت دلار، طلا و سکه تهران",
            "desc": "چرا «قیمت» ساخته شد: اپ قیمت دلار، طلا و سکه تهران با ساعت کنار هر قیمت، ساخته یه سازنده مستقل. داستانش رو بخون.",
        },
    },
    "widgets": {
        "en": {
            "title": "Gheymat: Home Screen and Lock Screen widgets",
            "desc": "Prices at a glance on the Home Screen, Lock Screen and StandBy, with a short guide to add a widget and fix one that is not updating.",
        },
        "fa": {
            "title": "قیمت: ویجت قیمت دلار برای آیفون",
            "desc": "ویجت قیمت ارز آیفون برای صفحه اصلی، قفل و حالت استندبای، با ساعت هر نرخ. راهنمای اضافه کردن ویجت و رفع مشکل آپدیت هم هست.",
        },
    },
    "privacy": {
        "en": {"title": "Gheymat Privacy Policy", "desc": "How Gheymat handles your data: what the app and this website collect, what stays on your device, and how to contact us with privacy questions."},
        "fa": {"title": "قیمت: سیاست حریم خصوصی", "desc": "اپ «قیمت» با داده‌های شما چطور رفتار می‌کند: اپ و این سایت چه چیزی جمع می‌کنند، چه چیزی روی دستگاه شما می‌ماند و چطور با ما تماس بگیرید."},
    },
    "terms": {
        "en": {"title": "Gheymat Terms of Use", "desc": "Terms of use for Gheymat and Gheymat Pro: how to use the app and its prices, subscriptions, limits of liability and how to contact us about the terms."},
        "fa": {"title": "قیمت: شرایط استفاده", "desc": "شرایط استفاده از اپ «قیمت» و قیمت پرو: نحوه استفاده از اپ و قیمت‌ها، اشتراک، محدودیت مسئولیت و راه تماس با ما درباره این شرایط."},
    },
    "support": {
        "en": {"title": "Gheymat support: write to us", "desc": "Contact Gheymat support: send a question, feedback or a bug report about the app, widgets, the Apple Watch app or Gheymat Pro, and get a reply by email."},
        "fa": {"title": "قیمت: پشتیبانی و تماس", "desc": "تماس با پشتیبانی اپ «قیمت»: سوال، پیشنهاد یا گزارش مشکل درباره اپ، ویجت، اپل واچ یا قیمت پرو رو بفرست و جوابش رو با ایمیل بگیر."},
    },
    "delete-account": {
        "en": {"title": "Delete your Gheymat account", "desc": "How to delete your Gheymat account and its data: in the app under Profile, or by a request on the web. What is deleted, what is kept and how long it takes."},
        "fa": {"title": "قیمت: حذف حساب کاربری", "desc": "راه حذف حساب «قیمت» و داده‌هایش: از داخل اپ در بخش پروفایل یا با درخواست در وب. چه چیزی پاک می‌شود، چه چیزی می‌ماند و چقدر طول می‌کشد."},
    },
    "faq": {
        "en": {"title": "Gheymat FAQ: questions and answers", "desc": "Answers to common questions about Gheymat: where prices come from, Gheymat Pro and subscriptions, deleting your account, widgets and the Apple Watch app."},
        "fa": {"title": "قیمت: سوال‌های پرتکرار", "desc": "جواب سوال‌های پرتکرار درباره اپ «قیمت»: منبع قیمت‌ها، قیمت پرو و اشتراک، حذف حساب، ویجت و اپل واچ. اگه جوابت نبود، برامون بنویس."},
    },
    "toman-vs-rial": {
        "en": {"title": "Toman vs rial: what's the difference? | Gheymat", "desc": "Toman vs rial explained: 1 toman equals 10 rials. Learn how to convert in seconds, and switch between toman and rial in the free Gheymat app."},
        "fa": {"title": "تومان و ریال چه فرقی دارن؟ | قیمت", "desc": "فرق تومان و ریال رو ساده بدون: ۱ تومان = ۱۰ ریال. یاد بگیر سریع تبدیل کنی و تو اپ رایگان «قیمت» بین تومان و ریال جابه‌جا شی."},
    },
    "dollar-rate-tehran": {
        "en": {"title": "Dollar rate in Tehran: free market vs official | Gheymat", "desc": "What the free-market dollar rate in Tehran is, buy vs sell price, why it differs from the official rate, and how Gheymat shows it with its time."},
        "fa": {"title": "قیمت دلار بازار آزاد تهران | قیمت", "desc": "نرخ دلار بازار آزاد تهران چیه؟ قیمت خرید و فروش، فرقش با نرخ رسمی و اینکه «قیمت» چطور دلار رو با ساعتش، نمودار و ویجت نشون می‌ده."},
    },
    "free-market-vs-official-rate": {
        "en": {"title": "Free-market vs official rate in Iran | Gheymat", "desc": "Why Iran has a free-market rate and an official rate, which one families and traders abroad use, and where Gheymat's numbers come from."},
        "fa": {"title": "نرخ بازار آزاد و نرخ رسمی ایران | قیمت", "desc": "چرا ایران هم نرخ بازار آزاد داره هم نرخ رسمی، خانواده‌ها و تاجرهای خارج از ایران کدوم رو استفاده می‌کنن و عددهای «قیمت» از کجا میان."},
    },
    "rial-to-aed": {
        "en": {"title": "Toman and rial to UAE dirham (AED) | Gheymat", "desc": "How to read toman and rial and convert to the UAE dirham (AED) for people and firms in Dubai, and how to do it in the free Gheymat app."},
        "fa": {"title": "تبدیل تومان و ریال به درهم امارات (AED) | قیمت", "desc": "چطور تومان و ریال رو بخونیم و به درهم امارات (AED) تبدیل کنیم، مخصوص آدم‌ها و شرکت‌های دبی، و چطور تو اپ رایگان «قیمت» انجامش بدیم."},
    },
    "rial-to-try": {
        "en": {"title": "Toman and rial to Turkish lira (TRY) | Gheymat", "desc": "How to read toman and rial and convert to the Turkish lira (TRY) for people and firms in Istanbul, and how to do it in the free Gheymat app."},
        "fa": {"title": "تبدیل تومان و ریال به لیر ترکیه (TRY) | قیمت", "desc": "چطور تومان و ریال رو بخونیم و به لیر ترکیه (TRY) تبدیل کنیم، مخصوص آدم‌ها و شرکت‌های استانبول، و چطور تو اپ رایگان «قیمت» انجامش بدیم."},
    },
}
TRANSLATED_META = {
    "de": {
        "index": {"title": "Gheymat: Dollar-, Gold- und Münzpreise in Teheran heute", "desc": "Dollarkurs in Teheran, Gold- und Münzpreise in Toman oder Rial, mit der Uhrzeit bei jedem Preis. Kostenlos für iPhone und Android, auch offline nutzbar.", "ogt": "Gheymat", "ogd": "Dollar-, Gold- und Münzpreise in Teheran. Immer aktuell, immer mit Uhrzeit."},
        "pro": {"title": "Gheymat Pro: Prognosen, Nachrichten und Pro-Tools", "desc": "Prognosen für die nächste Woche mit wahrscheinlicher Spanne, Nachrichten, die Preise bewegen, Ask Gheymat und Pro-Tools wie Bestände und Market map."},
        "watch": {"title": "Gheymat für Apple Watch: Kurse am Handgelenk", "desc": "Deine Favoriten, Kurs und Diagramm für jeden Zeitraum bis zu einem Jahr und Komplikationen auf dem Ziffernblatt. Die Watch-App ist kostenlos."},
        "widgets": {"title": "Gheymat: Widgets für Startbildschirm und Sperrbildschirm", "desc": "Preise auf einen Blick auf Startbildschirm, Sperrbildschirm und in StandBy, mit Anleitung zum Hinzufügen und Reparieren von Widgets."},
        "about": {"title": "Über Gheymat: Dollar-, Gold- und Münzpreise in Teheran", "desc": "Warum es Gheymat gibt: Dollar-, Gold- und Münzpreise aus Teheran, mit Uhrzeit bei jedem Preis, von einem unabhängigen Entwickler. Lies die Geschichte."},
        "privacy": {"title": "Gheymat Datenschutzerklärung", "desc": "Wie Gheymat mit Ihren Daten umgeht: was die App und diese Website erfassen, was auf Ihrem Gerät bleibt und wie Sie uns bei Datenschutzfragen erreichen."},
        "terms": {"title": "Gheymat Nutzungsbedingungen", "desc": "Nutzungsbedingungen für Gheymat und Gheymat Pro: Nutzung der App und ihrer Preise, Abos, Haftungsbeschränkung und Kontakt bei Fragen zu diesen Bedingungen."},
        "support": {"title": "Gheymat Support: Hilfe, FAQ und Kontakt", "desc": "Hilfe zu Gheymat: Antworten auf häufige Fragen zu Preisen, Widgets, der Apple-Watch-App und Gheymat Pro sowie Kontakt zum Support."},
        "delete-account": {"title": "Gheymat-Konto löschen", "desc": "So löschen Sie Ihr Gheymat-Konto und seine Daten: in der App unter Profile oder per Anfrage im Web. Was gelöscht wird, was bleibt und wie lange es dauert."},
        "faq": {"title": "Gheymat FAQ: Fragen und Antworten", "desc": "Antworten auf häufige Fragen zu Gheymat: woher die Preise kommen, Gheymat Pro und Abos, Konto löschen, Widgets und die Apple-Watch-App."},
        "toman-vs-rial": {"title": "Toman und Rial: Was ist der Unterschied? | Gheymat", "desc": "Toman und Rial erklärt: 1 Toman sind 10 Rial. So rechnest du in Sekunden um und wechselst in der kostenlosen Gheymat-App zwischen Toman und Rial."},
        "dollar-rate-tehran": {"title": "Dollarkurs in Teheran: freier Markt und offiziell", "desc": "Was der Dollarkurs auf dem freien Markt in Teheran ist, Kauf- und Verkaufspreis, warum er vom offiziellen Kurs abweicht und wie Gheymat ihn mit Uhrzeit zeigt."},
        "free-market-vs-official-rate": {"title": "Freier Markt und offizieller Kurs im Iran | Gheymat", "desc": "Warum der Iran einen freien Marktkurs und einen offiziellen Kurs hat, welchen Familien und Händler im Ausland nutzen und woher Gheymats Zahlen kommen."},
        "rial-to-aed": {"title": "Toman und Rial in VAE-Dirham (AED) | Gheymat", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Dubai in VAE-Dirham (AED) um, auch in der kostenlosen Gheymat-App."},
        "rial-to-try": {"title": "Toman und Rial in türkische Lira (TRY) | Gheymat", "desc": "So liest du Toman und Rial und rechnest sie für Menschen und Firmen in Istanbul in türkische Lira (TRY) um, auch in der kostenlosen Gheymat-App."},
    },
    "fr": {
        "index": {"title": "Gheymat : dollar, or et pièces à Téhéran aujourd'hui", "desc": "Taux du dollar à Téhéran, prix de l'or et des pièces en toman ou rial, avec l'heure de chaque prix. Gratuit sur iPhone et Android, utilisable hors ligne.", "ogt": "Gheymat", "ogd": "Prix du dollar, de l'or et des pièces à Téhéran. Toujours à jour, toujours avec l'heure."},
        "pro": {"title": "Gheymat Pro : prévisions de prix, actualités et outils Pro", "desc": "Prévisions de la semaine suivante avec une fourchette probable, actualités qui font bouger les prix, Ask Gheymat et outils Pro comme Market map."},
        "watch": {"title": "Gheymat pour Apple Watch : les cours au poignet", "desc": "Vos favoris, le cours et le graphique sur n'importe quelle période jusqu'à un an, et des complications sur le cadran. L'app Watch est gratuite."},
        "widgets": {"title": "Gheymat : widgets écran d'accueil et écran verrouillé", "desc": "Prix d'un coup d'œil sur l'écran d'accueil, l'écran verrouillé et en StandBy, avec un guide pour ajouter un widget et réparer une mise à jour bloquée."},
        "about": {"title": "À propos de Gheymat : prix du dollar et de l'or à Téhéran", "desc": "Pourquoi Gheymat existe : les prix du dollar, de l'or et des pièces à Téhéran avec l'heure, par un développeur indépendant. Lire l'histoire."},
        "privacy": {"title": "Gheymat : politique de confidentialité", "desc": "Comment Gheymat traite vos données : ce que l'app et ce site collectent, ce qui reste sur votre appareil, et comment nous contacter."},
        "terms": {"title": "Gheymat : conditions d'utilisation", "desc": "Conditions de Gheymat et Gheymat Pro : utilisation de l'app et des prix, abonnements, limites de responsabilité et contact pour ces conditions."},
        "support": {"title": "Gheymat : assistance, FAQ et contact", "desc": "Aide pour Gheymat : réponses aux questions fréquentes sur les prix, les widgets, l'app Apple Watch et Gheymat Pro, et contact du support."},
        "delete-account": {"title": "Supprimer votre compte Gheymat", "desc": "Comment supprimer votre compte Gheymat et ses données : dans l'app sous Profile, ou par demande sur le web. Ce qui est supprimé, conservé, et le délai."},
        "faq": {"title": "Gheymat : FAQ, questions et réponses", "desc": "Réponses aux questions fréquentes sur Gheymat : d'où viennent les prix, Gheymat Pro et abonnements, suppression du compte, widgets et app Apple Watch."},
        "toman-vs-rial": {"title": "Toman et rial : quelle différence ? | Gheymat", "desc": "Toman et rial expliqués : 1 toman = 10 rials. Apprends à convertir en quelques secondes et passe du toman au rial dans l'app gratuite Gheymat."},
        "dollar-rate-tehran": {"title": "Cours du dollar à Téhéran : marché libre et officiel", "desc": "Ce qu'est le cours du dollar sur le marché libre à Téhéran, prix d'achat et de vente, écart avec le cours officiel, et comment Gheymat l'affiche avec l'heure."},
        "free-market-vs-official-rate": {"title": "Marché libre et taux officiel en Iran | Gheymat", "desc": "Pourquoi l'Iran a un taux libre et un taux officiel, lequel utilisent familles et commerçants à l'étranger, et d'où viennent les chiffres de Gheymat."},
        "rial-to-aed": {"title": "Toman et rial en dirham des EAU (AED) | Gheymat", "desc": "Comment lire toman et rial et les convertir en dirham des EAU (AED) pour les particuliers et entreprises de Dubaï, et le faire dans l'app gratuite Gheymat."},
        "rial-to-try": {"title": "Toman et rial en livre turque (TRY) | Gheymat", "desc": "Comment lire toman et rial et les convertir en livre turque (TRY) pour les particuliers et entreprises d'Istanbul, et le faire dans l'app gratuite Gheymat."},
    },
    "es": {
        "index": {"title": "Gheymat: dólar, oro y monedas en Teherán hoy", "desc": "Cotización del dólar en Teherán, precios del oro y las monedas en tomán o rial, con la hora de cada precio. Gratis para iPhone y Android, sin conexión.", "ogt": "Gheymat", "ogd": "Precios del dólar, el oro y las monedas en Teherán. Siempre actualizados, siempre con la hora."},
        "pro": {"title": "Gheymat Pro: estimaciones, noticias y herramientas Pro", "desc": "Estimaciones para la semana siguiente con un rango probable, noticias que mueven los precios, Ask Gheymat y herramientas Pro como Market map."},
        "watch": {"title": "Gheymat para Apple Watch: cotizaciones en tu muñeca", "desc": "Tus favoritos, la cotización y el gráfico de cualquier periodo hasta un año, y complicaciones en la esfera del reloj. La app para el reloj es gratis."},
        "widgets": {"title": "Gheymat: widgets para pantalla de inicio y de bloqueo", "desc": "Precios de un vistazo en la pantalla de inicio, la pantalla de bloqueo y StandBy, con una guía breve para añadir un widget y arreglar uno que no se actualiza."},
        "about": {"title": "Acerca de Gheymat: dólar, oro y monedas en Teherán", "desc": "Por qué existe Gheymat: precios del dólar, el oro y las monedas en Teherán con la hora de cada precio, creada por un desarrollador independiente."},
        "privacy": {"title": "Gheymat: política de privacidad", "desc": "Cómo gestiona Gheymat tus datos: qué recopilan la app y este sitio, qué se queda en tu dispositivo y cómo contactarnos por preguntas de privacidad."},
        "terms": {"title": "Gheymat: términos de uso", "desc": "Términos de uso de Gheymat y Gheymat Pro: cómo usar la app y sus precios, suscripciones, límites de responsabilidad y cómo contactarnos sobre estos términos."},
        "support": {"title": "Gheymat: soporte, preguntas frecuentes y contacto", "desc": "Ayuda para Gheymat: respuestas a preguntas comunes sobre precios, widgets, la app de Apple Watch y Gheymat Pro, y cómo contactar con soporte."},
        "delete-account": {"title": "Eliminar tu cuenta de Gheymat", "desc": "Cómo eliminar tu cuenta de Gheymat y sus datos: en la app, en Profile, o con una solicitud en la web. Qué se borra, qué se conserva y cuánto tarda."},
        "faq": {"title": "Gheymat: preguntas frecuentes y respuestas", "desc": "Respuestas a preguntas comunes sobre Gheymat: de dónde salen los precios, Gheymat Pro y suscripciones, eliminar tu cuenta, widgets y la app de Apple Watch."},
        "toman-vs-rial": {"title": "Toman y rial: ¿cuál es la diferencia? | Gheymat", "desc": "Toman y rial explicados: 1 toman son 10 rials. Aprende a convertir en segundos y cambia entre toman y rial en la app gratuita Gheymat."},
        "dollar-rate-tehran": {"title": "Dólar en Teherán: mercado libre y oficial | Gheymat", "desc": "Qué es la cotización del dólar en el mercado libre de Teherán, precio de compra y venta, por qué difiere de la oficial y cómo Gheymat la muestra con su hora."},
        "free-market-vs-official-rate": {"title": "Mercado libre y tasa oficial en Irán | Gheymat", "desc": "Por qué Irán tiene una tasa de mercado libre y una oficial, cuál usan familias y comerciantes en el extranjero y de dónde salen los números de Gheymat."},
        "rial-to-aed": {"title": "Toman y rial a dírham de los EAU (AED) | Gheymat", "desc": "Cómo leer toman y rial y convertirlos a dírham de los EAU (AED) para personas y empresas en Dubái, y hacerlo en la app gratuita Gheymat."},
        "rial-to-try": {"title": "Toman y rial a lira turca (TRY) | Gheymat", "desc": "Cómo leer toman y rial y convertirlos a lira turca (TRY) para personas y empresas en Estambul, y hacerlo en la app gratuita Gheymat."},
    },
    "it": {
        "index": {"title": "Gheymat: dollaro, oro e monete a Teheran oggi", "desc": "Cambio del dollaro a Teheran, prezzi di oro e monete in toman o rial, con l'orario di ogni prezzo. Gratis per iPhone e Android, funziona anche offline.", "ogt": "Gheymat", "ogd": "Prezzi del dollaro, dell'oro e delle monete a Teheran. Sempre aggiornati, sempre con l'orario."},
        "pro": {"title": "Gheymat Pro: previsioni di prezzo, notizie e strumenti Pro", "desc": "Previsioni per la settimana successiva con un intervallo probabile, notizie che muovono i prezzi, Ask Gheymat e strumenti Pro come Market map."},
        "watch": {"title": "Gheymat per Apple Watch: le quotazioni al polso", "desc": "I tuoi preferiti, la quotazione e il grafico per qualsiasi intervallo fino a un anno, e complicazioni sul quadrante. L'app per l'orologio è gratuita."},
        "widgets": {"title": "Gheymat: widget per schermata Home e schermata di blocco", "desc": "Prezzi a colpo d'occhio su schermata Home, schermata di blocco e StandBy, con una breve guida per aggiungere un widget e risolvere quello bloccato."},
        "about": {"title": "Informazioni su Gheymat: dollaro, oro e monete a Teheran", "desc": "Perché esiste Gheymat: prezzi del dollaro, dell'oro e delle monete a Teheran con l'orario di ogni prezzo, creata da uno sviluppatore indipendente."},
        "privacy": {"title": "Gheymat: informativa sulla privacy", "desc": "Come Gheymat gestisce i tuoi dati: cosa raccolgono l'app e questo sito, cosa resta sul tuo dispositivo e come contattarci per domande sulla privacy."},
        "terms": {"title": "Gheymat: termini di utilizzo", "desc": "Termini di utilizzo di Gheymat e Gheymat Pro: come usare l'app e i suoi prezzi, abbonamenti, limiti di responsabilità e come contattarci su questi termini."},
        "support": {"title": "Gheymat: assistenza, FAQ e contatti", "desc": "Aiuto per Gheymat: risposte alle domande più frequenti su prezzi, widget, app per Apple Watch e Gheymat Pro, e come contattare l'assistenza."},
        "delete-account": {"title": "Elimina il tuo account Gheymat", "desc": "Come eliminare il tuo account Gheymat e i suoi dati: nell'app, in Profile, o con una richiesta sul web. Cosa viene eliminato, cosa resta e quanto ci vuole."},
        "faq": {"title": "Gheymat: FAQ, domande e risposte", "desc": "Risposte alle domande più frequenti su Gheymat: da dove vengono i prezzi, Gheymat Pro e abbonamenti, eliminare l'account, widget e app per Apple Watch."},
        "toman-vs-rial": {"title": "Toman e rial: che differenza c'è? | Gheymat", "desc": "Toman e rial spiegati: 1 toman sono 10 rial. Scopri come convertire in pochi secondi e passa da toman a rial nell'app gratuita Gheymat."},
        "dollar-rate-tehran": {"title": "Dollaro a Teheran: mercato libero e ufficiale | Gheymat", "desc": "Cos'è il cambio del dollaro sul mercato libero di Teheran, prezzo di acquisto e vendita, perché differisce dall'ufficiale e come Gheymat lo mostra con l'orario."},
        "free-market-vs-official-rate": {"title": "Mercato libero e cambio ufficiale in Iran | Gheymat", "desc": "Perché l'Iran ha un cambio del mercato libero e uno ufficiale, quale usano famiglie e commercianti all'estero e da dove vengono i numeri di Gheymat."},
        "rial-to-aed": {"title": "Toman e rial in dirham degli EAU (AED) | Gheymat", "desc": "Come leggere toman e rial e convertirli in dirham degli EAU (AED) per persone e aziende a Dubai, anche nell'app gratuita Gheymat."},
        "rial-to-try": {"title": "Toman e rial in lira turca (TRY) | Gheymat", "desc": "Come leggere toman e rial e convertirli in lira turca (TRY) per persone e aziende a Istanbul, anche nell'app gratuita Gheymat."},
    },
    "nl": {
        "index": {"title": "Gheymat: dollar-, goud- en muntprijzen in Teheran vandaag", "desc": "Dollarkoers in Teheran, goud- en muntprijzen in toman of rial, met het tijdstip bij elke prijs. Gratis voor iPhone en Android, ook offline te gebruiken.", "ogt": "Gheymat", "ogd": "Dollar-, goud- en muntprijzen in Teheran. Altijd actueel, altijd met het tijdstip."},
        "pro": {"title": "Gheymat Pro: prijsverwachtingen, nieuws en Pro-tools", "desc": "Verwachtingen voor de komende week met een waarschijnlijke bandbreedte, nieuws dat prijzen beweegt, Ask Gheymat en Pro-tools zoals Market map."},
        "watch": {"title": "Gheymat voor Apple Watch: koersen op je pols", "desc": "Je favorieten, de koers en de grafiek voor elke periode tot een jaar, en complicaties op de wijzerplaat. De watch-app is gratis."},
        "widgets": {"title": "Gheymat: widgets voor beginscherm en vergrendelscherm", "desc": "Prijzen in één oogopslag op beginscherm, vergrendelscherm en StandBy, met een korte gids om een widget toe te voegen of te repareren."},
        "about": {"title": "Over Gheymat: dollar-, goud- en muntprijzen in Teheran", "desc": "Waarom Gheymat bestaat: prijzen van dollar, goud en munten in Teheran met het tijdstip bij elke prijs, gemaakt door een onafhankelijke ontwikkelaar."},
        "privacy": {"title": "Gheymat: privacybeleid", "desc": "Hoe Gheymat met je gegevens omgaat: wat de app en deze website verzamelen, wat op je apparaat blijft en hoe je ons bereikt met privacyvragen."},
        "terms": {"title": "Gheymat: gebruiksvoorwaarden", "desc": "Gebruiksvoorwaarden van Gheymat en Gheymat Pro: gebruik van de app en prijzen, abonnementen, aansprakelijkheid en contact over deze voorwaarden."},
        "support": {"title": "Gheymat: hulp, veelgestelde vragen en contact", "desc": "Hulp voor Gheymat: antwoorden op veelgestelde vragen over prijzen, widgets, de Apple Watch-app en Gheymat Pro, en hoe je support bereikt."},
        "delete-account": {"title": "Je Gheymat-account verwijderen", "desc": "Zo verwijder je je Gheymat-account en de gegevens: in de app onder Profile of met een verzoek op het web. Wat wordt verwijderd, wat blijft en de duur."},
        "faq": {"title": "Gheymat: veelgestelde vragen en antwoorden", "desc": "Antwoorden op veelgestelde vragen over Gheymat: herkomst van de prijzen, Gheymat Pro en abonnementen, je account verwijderen, widgets en de Apple Watch-app."},
        "toman-vs-rial": {"title": "Toman en rial: wat is het verschil? | Gheymat", "desc": "Toman en rial uitgelegd: 1 toman is 10 rial. Zo reken je in seconden om en wissel je in de gratis Gheymat-app tussen toman en rial."},
        "dollar-rate-tehran": {"title": "Dollarkoers in Teheran: vrije markt en officieel", "desc": "Wat de dollarkoers op de vrije markt in Teheran is, koop- en verkoopprijs, waarom hij afwijkt van de officiële koers en hoe Gheymat hem met tijdstip toont."},
        "free-market-vs-official-rate": {"title": "Vrije markt en officiële koers in Iran | Gheymat", "desc": "Waarom Iran een vrijemarktkoers en een officiële koers heeft, welke gezinnen en handelaren in het buitenland gebruiken en waar Gheymats cijfers vandaan komen."},
        "rial-to-aed": {"title": "Toman en rial naar VAE-dirham (AED) | Gheymat", "desc": "Zo lees je toman en rial en reken je om naar VAE-dirham (AED) voor mensen en bedrijven in Dubai, ook in de gratis Gheymat-app."},
        "rial-to-try": {"title": "Toman en rial naar Turkse lira (TRY) | Gheymat", "desc": "Zo lees je toman en rial en reken je om naar Turkse lira (TRY) voor mensen en bedrijven in Istanbul, ook in de gratis Gheymat-app."},
    },
    "tr": {
        "index": {"title": "Gheymat: bugün Tahran'da dolar, altın ve sikke fiyatları", "desc": "Tahran'da dolar kuru, altın ve sikke fiyatları toman veya rial olarak, her fiyatın saatiyle. iPhone ve Android için ücretsiz, çevrimdışı da çalışır.", "ogt": "Gheymat", "ogd": "Tahran'da dolar, altın ve sikke fiyatları. Her zaman güncel, her zaman saatiyle."},
        "pro": {"title": "Gheymat Pro: fiyat tahminleri, haberler ve Pro araçları", "desc": "Fiyatları etkileyen haberler, olası aralıkla gelecek hafta tahminleri, Ask Gheymat ve Varlıklar, Market map ve Coin bubble gibi Pro araçları."},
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
    },
}
for _code, _pages in TRANSLATED_META.items():
    for _p, _m in _pages.items():
        META[_p][_code] = _m

for _p in ("pro", "watch", "widgets", "about", "privacy", "terms", "support", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try"):
    for _l in LANGS:
        META[_p][_l]["ogt"] = META[_p][_l]["title"]
        META[_p][_l]["ogd"] = META[_p][_l]["desc"]

for _l in LANGS:
    META["index"][_l]["ogt"] = META["index"][_l]["title"]

OG_ALT = {
    "en": "Gheymat app showing Tehran dollar, gold and coin prices",
    "fa": "اپ قیمت با نرخ دلار، طلا و سکه در تهران",
    "de": "Gheymat-App mit Dollar-, Gold- und Münzpreisen in Teheran",
    "fr": "Application Gheymat affichant les prix du dollar, de l'or et des pièces à Téhéran",
    "es": "App Gheymat con precios del dólar, el oro y las monedas en Teherán",
    "it": "App Gheymat con i prezzi del dollaro, dell'oro e delle monete a Teheran",
    "nl": "Gheymat-app met dollar-, goud- en muntprijzen in Teheran",
    "tr": "Tahran dolar, altın ve sikke fiyatlarını gösteren Gheymat uygulaması",
}
APP_DESC = {
    "en": "Tehran free-market rates for currencies, gold, coins and Bitcoin, each with the time it is from.",
    "fa": "نرخ بازار آزاد تهران برای ارز، طلا، سکه و بیت‌کوین، کنار هرکدوم ساعتش.",
    "de": "Freie Marktkurse aus Teheran für Währungen, Gold, Münzen und Bitcoin, jeweils mit der Uhrzeit des Kurses.",
    "fr": "Cours du marché libre de Téhéran pour les devises, l'or, les pièces et le Bitcoin, chacun avec l'heure de son relevé.",
    "es": "Cotizaciones del mercado libre de Teherán para divisas, oro, monedas y Bitcoin, cada una con la hora de su dato.",
    "it": "Quotazioni del mercato libero di Teheran per valute, oro, monete e Bitcoin, ciascuna con l'orario del dato.",
    "nl": "Koersen van de Teheraanse vrije markt voor valuta's, goud, munten en Bitcoin, elk met het tijdstip van de koers.",
    "tr": "Tahran serbest piyasa kurları: para birimleri, altın, sikkeler ve Bitcoin, her birinde verinin saatiyle.",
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
    "Main": "اصلی",
    "Footer": "پایین صفحه",
    "Theme": "ظاهر",
    "Language": "زبان",
    "Prices screen": "صفحه قیمت‌ها",
    "Gheymat on Mac": "قیمت روی مک",
    "Price app on Apple Watch": "اپ قیمت روی اپل واچ",
    "Gheymat on Apple Watch": "قیمت روی اپل واچ",
    "Gheymat prices screen": "صفحه قیمت‌ها در اپ قیمت",
    "Pro estimate screen": "صفحه برآورد پرو",
    "Converter screen": "صفحه مبدل",
    "Gold gram detail": "جزئیات قیمت گرم طلا",
    "Persian converter": "مبدل فارسی",
    "Holdings screen": "صفحه دارایی‌ها",
    "Trip budget screen": "صفحه بودجه سفر",
    "Market map screen": "صفحه نقشه بازار",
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
    "Gheymat price list": "فهرست قیمت‌ها در اپ قیمت",
    "Dollar detail screen": "جزئیات قیمت دلار",
    "Pro news screen": "صفحه خبر پرو",
    "Screenshots": "تصویرهایی از اپ",
    "Markets list with dollar, euro and dirham rates in toman": "فهرست بازارها با نرخ دلار، یورو و درهم به تومان",
    "Insights with a daily brief, news mood and a next-week estimate range": "بینش‌ها با خلاصهٔ امروز، حال‌وهوای خبرها و بازهٔ برآورد هفتهٔ بعد",
    "US dollar price with an interactive chart": "قیمت دلار آمریکا با نمودار تعاملی",
    "Converter turning 100 US dollars into toman": "تبدیل ۱۰۰ دلار آمریکا به تومان",
    "Appearance settings with a live preview of the theme": "تنظیمات ظاهر با پیش‌نمایش زنده‌ی تم",
    "Help with suggested questions such as how fresh the prices are": "راهنما با سؤال‌های پیشنهادی مثل تازگی قیمت‌ها",
    "Features": "ویژگی‌ها",
    "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "انتخاب نرخ‌های دنبال‌شده: دلار، یورو، طلا، سکه و بیت‌کوین",
    "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "جواب «از قیمت بپرس» به این سؤال که دلار این هفته بالا می‌ره یا نه، با بازهٔ هفتهٔ بعد",
}

ATTRS = {
    "fa": FA_ATTR,
    "de": {
        "Main": "Hauptnavigation",
        "Theme": "Darstellung",
        "Language": "Sprache",
        "Footer": "Fußzeile",
        "Gheymat prices screen": "Preisbildschirm von Gheymat",
        "Gheymat on Apple Watch": "Gheymat auf der Apple Watch",
        "Converter screen": "Umrechner-Bildschirm",
        "Persian converter": "Persischer Umrechner",
        "Holdings screen": "Bestände-Bildschirm",
        "Trip budget screen": "Bildschirm Reisebudget",
        "Market map screen": "Bildschirm Market map",
        "Pro estimate screen": "Bildschirm Pro-Prognose",
        "Favourites on Apple Watch": "Favoriten auf der Apple Watch",
        "Dollar detail on Apple Watch": "Dollar-Details auf der Apple Watch",
        "One-year range on Apple Watch": "Einjahresspanne auf der Apple Watch",
        "Watch face complications": "Komplikationen des Ziffernblatts",
        "Medium widget": "Mittleres Widget",
        "Home Screen widgets": "Widgets für den Startbildschirm",
        "Lock Screen widgets": "Widgets für den Sperrbildschirm",
        "Lock Screen widget": "Widget für den Sperrbildschirm",
        "Gheymat price list": "Preisliste in Gheymat",
        "Dollar detail screen": "Dollar-Detailbildschirm",
        "Prices screen": "Preisbildschirm",
        "Gheymat on Mac": "Gheymat auf dem Mac",
        "Markets list with dollar, euro and dirham rates in toman": "Märkteliste mit Dollar-, Euro- und Dirham-Kursen in Toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Insights mit Tagesbrief, Nachrichtenstimmung und Spanne für nächste Woche",
        "US dollar price with an interactive chart": "US-Dollar-Preis mit interaktivem Diagramm",
        "Converter turning 100 US dollars into toman": "Umrechner, der 100 US-Dollar in Toman umrechnet",
        "Appearance settings with a live preview of the theme": "Darstellung mit Live-Vorschau des Themes",
        "Help with suggested questions such as how fresh the prices are": "Hilfe mit Fragevorschlägen wie: Wie aktuell sind die Preise?",
        "Features": "Funktionen",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Auswahl der verfolgten Kurse: Dollar, Euro, Gold, Münzen, Bitcoin",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat beantwortet, ob der Dollar diese Woche steigt, mit Spanne für nächste Woche",
        "Screenshots": "Bildschirmfotos aus der App",
    },
    "fr": {
        "Main": "Navigation principale",
        "Theme": "Apparence",
        "Language": "Langue",
        "Footer": "Pied de page",
        "Gheymat prices screen": "Écran des prix de Gheymat",
        "Gheymat on Apple Watch": "Gheymat sur Apple Watch",
        "Converter screen": "Écran du convertisseur",
        "Persian converter": "Convertisseur persan",
        "Holdings screen": "Écran des avoirs",
        "Trip budget screen": "Écran Budget voyage",
        "Market map screen": "Écran Market map",
        "Pro estimate screen": "Écran des prévisions Pro",
        "Favourites on Apple Watch": "Favoris sur Apple Watch",
        "Dollar detail on Apple Watch": "Détail du dollar sur Apple Watch",
        "One-year range on Apple Watch": "Plage d'un an sur Apple Watch",
        "Watch face complications": "Complications du cadran",
        "Medium widget": "Widget moyen",
        "Home Screen widgets": "Widgets de l'écran d'accueil",
        "Lock Screen widgets": "Widgets de l'écran verrouillé",
        "Lock Screen widget": "Widget de l'écran verrouillé",
        "Gheymat price list": "Liste des prix dans Gheymat",
        "Dollar detail screen": "Écran de détail du dollar",
        "Prices screen": "Écran des prix",
        "Gheymat on Mac": "Gheymat sur Mac",
        "Markets list with dollar, euro and dirham rates in toman": "Liste des marchés avec les cours du dollar, de l'euro et du dirham en toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Analyses avec résumé du jour, climat des actualités et fourchette de la semaine prochaine",
        "US dollar price with an interactive chart": "Prix du dollar américain avec un graphique interactif",
        "Converter turning 100 US dollars into toman": "Convertisseur qui change 100 dollars américains en toman",
        "Appearance settings with a live preview of the theme": "Réglages d'apparence avec l'aperçu en direct du thème",
        "Help with suggested questions such as how fresh the prices are": "Aide avec des questions suggérées, comme la fraîcheur des prix",
        "Features": "Fonctionnalités",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Sélection des cours suivis : dollar, euro, or, pièces, Bitcoin",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat répond si le dollar va monter cette semaine, avec une fourchette pour la semaine prochaine",
        "Screenshots": "Captures d'écran de l'app",
    },
    "es": {
        "Main": "Navegación principal",
        "Theme": "Apariencia",
        "Language": "Idioma",
        "Footer": "Pie de página",
        "Gheymat prices screen": "Pantalla de precios de Gheymat",
        "Gheymat on Apple Watch": "Gheymat en Apple Watch",
        "Converter screen": "Pantalla del convertidor",
        "Persian converter": "Convertidor persa",
        "Holdings screen": "Pantalla de posiciones",
        "Trip budget screen": "Pantalla Presupuesto de viaje",
        "Market map screen": "Pantalla Market map",
        "Pro estimate screen": "Pantalla de estimación Pro",
        "Favourites on Apple Watch": "Favoritos en Apple Watch",
        "Dollar detail on Apple Watch": "Detalle del dólar en Apple Watch",
        "One-year range on Apple Watch": "Rango de un año en Apple Watch",
        "Watch face complications": "Complicaciones de la esfera",
        "Medium widget": "Widget mediano",
        "Home Screen widgets": "Widgets de la pantalla de inicio",
        "Lock Screen widgets": "Widgets de la pantalla de bloqueo",
        "Lock Screen widget": "Widget de la pantalla de bloqueo",
        "Gheymat price list": "Lista de precios en Gheymat",
        "Dollar detail screen": "Pantalla de detalle del dólar",
        "Prices screen": "Pantalla de precios",
        "Gheymat on Mac": "Gheymat en Mac",
        "Markets list with dollar, euro and dirham rates in toman": "Lista de mercados con cotizaciones del dólar, el euro y el dírham en tomanes",
        "Insights with a daily brief, news mood and a next-week estimate range": "Análisis con resumen del día, ánimo de las noticias y rango de la próxima semana",
        "US dollar price with an interactive chart": "Precio del dólar estadounidense con un gráfico interactivo",
        "Converter turning 100 US dollars into toman": "Conversor que cambia 100 dólares estadounidenses a tomanes",
        "Appearance settings with a live preview of the theme": "Ajustes de apariencia con vista previa en directo del tema",
        "Help with suggested questions such as how fresh the prices are": "Ayuda con preguntas sugeridas, como qué tan actuales son los precios",
        "Features": "Funciones",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Selector de cotizaciones seguidas: dólar, euro, oro, monedas, Bitcoin",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat responde si el dólar subirá esta semana, con un rango para la próxima semana",
        "Screenshots": "Capturas de pantalla de la app",
    },
    "it": {
        "Main": "Navigazione principale",
        "Theme": "Aspetto",
        "Language": "Lingua",
        "Footer": "Piè di pagina",
        "Gheymat prices screen": "Schermata dei prezzi di Gheymat",
        "Gheymat on Apple Watch": "Gheymat su Apple Watch",
        "Converter screen": "Schermata del convertitore",
        "Persian converter": "Convertitore persiano",
        "Holdings screen": "Schermata delle posizioni",
        "Trip budget screen": "Schermata Budget di viaggio",
        "Market map screen": "Schermata Market map",
        "Pro estimate screen": "Schermata delle previsioni Pro",
        "Favourites on Apple Watch": "Preferiti su Apple Watch",
        "Dollar detail on Apple Watch": "Dettaglio del dollaro su Apple Watch",
        "One-year range on Apple Watch": "Intervallo di un anno su Apple Watch",
        "Watch face complications": "Complicazioni del quadrante",
        "Medium widget": "Widget medio",
        "Home Screen widgets": "Widget della schermata Home",
        "Lock Screen widgets": "Widget della schermata di blocco",
        "Lock Screen widget": "Widget della schermata di blocco",
        "Gheymat price list": "Elenco dei prezzi in Gheymat",
        "Dollar detail screen": "Schermata di dettaglio del dollaro",
        "Prices screen": "Schermata dei prezzi",
        "Gheymat on Mac": "Gheymat su Mac",
        "Markets list with dollar, euro and dirham rates in toman": "Elenco dei mercati con i cambi di dollaro, euro e dirham in toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Insight con riepilogo del giorno, clima delle notizie e intervallo della prossima settimana",
        "US dollar price with an interactive chart": "Prezzo del dollaro USA con un grafico interattivo",
        "Converter turning 100 US dollars into toman": "Convertitore che trasforma 100 dollari USA in toman",
        "Appearance settings with a live preview of the theme": "Impostazioni dell'aspetto con anteprima dal vivo del tema",
        "Help with suggested questions such as how fresh the prices are": "Aiuto con domande suggerite, come quanto sono aggiornati i prezzi",
        "Features": "Funzioni",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Selezione dei tassi seguiti: dollaro, euro, oro, monete, Bitcoin",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat risponde se il dollaro salirà questa settimana, con l'intervallo della prossima",
        "Screenshots": "Schermate dell'app",
    },
    "nl": {
        "Main": "Hoofdnavigatie",
        "Theme": "Weergave",
        "Language": "Taal",
        "Footer": "Voettekst",
        "Gheymat prices screen": "Prijsscherm van Gheymat",
        "Gheymat on Apple Watch": "Gheymat op Apple Watch",
        "Converter screen": "Scherm van de omrekenaar",
        "Persian converter": "Perzische omrekenaar",
        "Holdings screen": "Scherm Bezittingen",
        "Trip budget screen": "Scherm Reisbudget",
        "Market map screen": "Scherm Market map",
        "Pro estimate screen": "Scherm met Pro-verwachting",
        "Favourites on Apple Watch": "Favorieten op Apple Watch",
        "Dollar detail on Apple Watch": "Dollardetails op Apple Watch",
        "One-year range on Apple Watch": "Bereik van één jaar op Apple Watch",
        "Watch face complications": "Complicaties van de wijzerplaat",
        "Medium widget": "Middelgrote widget",
        "Home Screen widgets": "Widgets voor het beginscherm",
        "Lock Screen widgets": "Widgets voor het vergrendelscherm",
        "Lock Screen widget": "Widget voor het vergrendelscherm",
        "Gheymat price list": "Prijslijst in Gheymat",
        "Dollar detail screen": "Detailscherm van de dollar",
        "Prices screen": "Prijzenscherm",
        "Gheymat on Mac": "Gheymat op de Mac",
        "Markets list with dollar, euro and dirham rates in toman": "Marktenlijst met koersen van dollar, euro en dirham in toman",
        "Insights with a daily brief, news mood and a next-week estimate range": "Inzichten met dagoverzicht, nieuwsstemming en bandbreedte voor volgende week",
        "US dollar price with an interactive chart": "Prijs van de Amerikaanse dollar met een interactieve grafiek",
        "Converter turning 100 US dollars into toman": "Omrekenaar die 100 Amerikaanse dollar omzet in toman",
        "Appearance settings with a live preview of the theme": "Weergave-instellingen met een live voorbeeld van het thema",
        "Help with suggested questions such as how fresh the prices are": "Hulp met voorgestelde vragen, zoals hoe actueel de prijzen zijn",
        "Features": "Functies",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Keuze van gevolgde koersen: dollar, euro, goud, munten, Bitcoin",
        "Ask Gheymat answering whether the dollar will go up this week, with a next-week range": "Ask Gheymat beantwoordt of de dollar deze week stijgt, met bandbreedte voor volgende week",
        "Screenshots": "Schermafbeeldingen van de app",
    },
    "tr": {
        "Main": "Ana gezinme",
        "Theme": "Görünüm",
        "Language": "Dil",
        "Footer": "Alt bilgi",
        "Gheymat prices screen": "Gheymat fiyatlar ekranı",
        "Gheymat on Apple Watch": "Apple Watch'ta Gheymat",
        "Converter screen": "Çevirici ekranı",
        "Persian converter": "Farsça çevirici",
        "Holdings screen": "Varlıklar ekranı",
        "Trip budget screen": "Seyahat bütçesi ekranı",
        "Market map screen": "Market map ekranı",
        "Pro estimate screen": "Pro tahmin ekranı",
        "Favourites on Apple Watch": "Apple Watch'ta favoriler",
        "Dollar detail on Apple Watch": "Apple Watch'ta dolar detayı",
        "One-year range on Apple Watch": "Apple Watch'ta bir yıllık aralık",
        "Watch face complications": "Saat yüzü komplikasyonları",
        "Medium widget": "Orta boy widget",
        "Home Screen widgets": "Ana Ekran widget'ları",
        "Lock Screen widgets": "Kilit Ekranı widget'ları",
        "Lock Screen widget": "Kilit Ekranı widget'ı",
        "Gheymat price list": "Gheymat fiyat listesi",
        "Dollar detail screen": "Dolar detay ekranı",
        "Prices screen": "Fiyatlar ekranı",
        "Gheymat on Mac": "Mac'te Gheymat",
        "Markets list with dollar, euro and dirham rates in toman": "Dolar, euro ve dirhem kurlarını toman olarak gösteren piyasa listesi",
        "Insights with a daily brief, news mood and a next-week estimate range": "Günlük özet, haber havası ve gelecek hafta aralığı olan analizler",
        "US dollar price with an interactive chart": "Etkileşimli grafikle ABD doları fiyatı",
        "Converter turning 100 US dollars into toman": "100 ABD dolarını tomana çeviren dönüştürücü",
        "Appearance settings with a live preview of the theme": "Temanın canlı önizlemesiyle görünüm ayarları",
        "Help with suggested questions such as how fresh the prices are": "Fiyatlar ne kadar güncel gibi önerilen sorularla yardım",
        "Features": "Özellikler",
        "Picker for followed rates: dollar, euro, gold, coins, Bitcoin": "Takip edilen kurların seçimi: dolar, euro, altın, sikke, Bitcoin",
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
    with open(os.path.join(ROOT, path), encoding="utf-8", newline="") as f:
        return f.read()


def image_size(path):
    with open(os.path.join(ROOT, path), "rb") as f:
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
    return all(os.path.exists(os.path.join(ROOT, p)) for p in WIDGET_IMAGES)


PAGES = ["index", "pro", "watch"] + (["widgets"] if have_widgets() else []) + ["about", "privacy", "terms", "support", "delete-account", "faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try"]
FAQ_PAGES = ("faq", "toman-vs-rial", "dollar-rate-tehran", "free-market-vs-official-rate", "rial-to-aed", "rial-to-try")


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

    def rewrite(self, tag, attrs, raw, selfclose):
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
            w, h = image_size(src)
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
            if src.startswith("img/") and os.path.isfile(os.path.join(ROOT, webp)):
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
APP_SHOTS_IOS = ["img/v2-prices-dark.jpg", "img/v2-markets-dark.jpg", "img/v2-detail-dark.jpg", "img/v2-convert-dark.jpg"]
APP_SHOTS = ["img/v2-prices-dark.jpg", "img/v2-detail-dark.jpg", "img/v2-markets-dark.jpg", "img/v2-convert-dark.jpg"]


def app_node(lang, os_name, store, shots=APP_SHOTS):
    return {"@type": "MobileApplication", "name": "Gheymat", "operatingSystem": os_name,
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
            {"@type": "Organization", "@id": SITE + "/#org", "name": "Gheymat", "alternateName": ["قیمت", "Gheimat", "Gheymat app"],
             "url": SITE + "/", "logo": SITE + "/img/icon.png",
             "sameAs": [APPSTORE, PLAY, "https://www.instagram.com/gheymat.app/", "https://t.me/gheymat_fresh"]},
            {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Gheymat", "inLanguage": LANGS,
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
            {"@type": "ListItem", "position": 1, "name": "Gheymat", "item": page_url(lang, "index")},
            {"@type": "ListItem", "position": 2, "name": m["title"], "item": u}]}
        graph = [main, crumbs]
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
    a('<script src="/theme.js?v=9"></script>')
    a("<title>%s</title>" % e(m["title"]))
    a('<meta name="description" content="%s">' % e(m["desc"], quote=True))
    a('<meta property="og:title" content="%s">' % e(m["ogt"], quote=True))
    a('<meta property="og:description" content="%s">' % e(m["ogd"], quote=True))
    a('<meta property="og:type" content="website">')
    a('<meta property="og:url" content="%s">' % u)
    a('<meta property="og:image" content="%s%s">' % (SITE, img_url("img/og.jpg")))
    a('<meta property="og:image:width" content="1200">')
    a('<meta property="og:image:height" content="630">')
    a('<meta property="og:image:alt" content="%s">' % e(OG_ALT[lang], quote=True))
    a('<meta property="og:site_name" content="Gheymat">')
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
    a('<link rel="preload" href="/fonts/lexend-latin.woff2" as="font" type="font/woff2" crossorigin>')
    if lang == "fa":
        a('<link rel="preload" href="/fonts/vazirmatn-arabic.woff2" as="font" type="font/woff2" crossorigin>')
    a('<link rel="stylesheet" href="/styles.css?v=59">')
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
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT, capture_output=True, text=True)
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
            L.append("    <lastmod>%s</lastmod>" % lastmod(page + ".html"))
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
    for name in ("styles.css", "site.js", "theme.js", "_headers", "robots.txt", "llms.txt", "404.html", "favicon.ico", "apple-touch-icon.png", "manifest.webmanifest", "fe45005bf86cd602f4d2011ae7089699.txt"):
        shutil.copy(os.path.join(ROOT, name), os.path.join(out, name))
    with open(os.path.join(ROOT, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = f.read()
    for rel in ("img/icon-192.png", "img/icon-512.png"):
        manifest = manifest.replace('"/%s"' % rel, '"%s"' % img_url(rel))
    with open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8", newline="") as f:
        f.write(manifest)
    with open(os.path.join(ROOT, "404.html"), encoding="utf-8") as f:
        notfound = f.read().replace('href="/img/icon.png"', 'href="%s"' % img_url("img/icon.png"))
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8", newline="") as f:
        f.write(notfound)
    shutil.copytree(os.path.join(ROOT, "img"), os.path.join(out, "img"))
    shutil.copytree(os.path.join(ROOT, "fonts"), os.path.join(out, "fonts"))
    shutil.copytree(os.path.join(ROOT, ".well-known"), os.path.join(out, ".well-known"))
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
