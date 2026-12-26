import html
import json
import os
import re

LANGS = ("en", "fa", "de", "tr")
HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_PATH = os.path.join(HERE, "public", "openapi.json")
METHODS = ("get",)
PLACEHOLDER = "YOUR_API_KEY"
SWAGGER_VERSION = "5.36.0"

UI = {
    "title": ("API reference", "مرجع API", "API-Referenz", "API başvurusu"),
    "lead": (
        "Every endpoint, field, error and limit of the Gheymat data API. Use it from your own servers; the machine-readable OpenAPI 3.1 spec is open at",
        "همهٔ نقاط دسترسی، فیلدها، خطاها و سقف‌های API داده «قیمت». آن را از سرورهای خودتان به کار ببرید؛ مشخصات OpenAPI 3.1 برای ماشین‌ها در این نشانی باز است:",
        "Alle Endpunkte, Felder, Fehler und Limits der Gheymat-Daten-API. Nutzen Sie sie von Ihren eigenen Servern; die maschinenlesbare OpenAPI-3.1-Spezifikation ist offen unter",
        "Gheymat veri API'sinin tüm uç noktaları, alanları, hataları ve sınırları. Kendi sunucularınızdan kullanın; makine tarafından okunabilir OpenAPI 3.1 şartnamesi şu adreste açıktır:",
    ),
    "getkey": ("Get an API key", "کلید API بگیرید", "API-Schlüssel erhalten", "API anahtarı alın"),
    "overview": ("Overview and plans", "نمای کلی و پلن‌ها", "Überblick und Stufen", "Genel bakış ve planlar"),
    "swtitle": ("Interactive API docs", "مستندات تعاملی API", "Interaktive API-Doku", "Etkileşimli API belgeleri"),
    "swlead": (
        "Browse every endpoint and send live requests from this page: choose Authorize, paste your key, then Try it out. The key stays in this tab and is never stored. The OpenAPI 3.1 spec is open at",
        "همهٔ نقاط دسترسی را ببینید و از همین صفحه درخواست زنده بفرستید: Authorize را بزنید، کلیدتان را بچسبانید و بعد Try it out را بزنید. کلید فقط در همین زبانه می‌ماند و ذخیره نمی‌شود. مشخصات OpenAPI 3.1 در این نشانی باز است:",
        "Sehen Sie alle Endpunkte an und senden Sie Live-Anfragen von dieser Seite: Authorize wählen, Schlüssel einfügen, dann Try it out. Der Schlüssel bleibt in diesem Tab und wird nicht gespeichert. Die OpenAPI-3.1-Spezifikation ist offen unter",
        "Tüm uç noktalara göz atın ve bu sayfadan canlı istek gönderin: Authorize'a basın, anahtarınızı yapıştırın, sonra Try it out'a basın. Anahtar yalnızca bu sekmede kalır ve saklanmaz. OpenAPI 3.1 şartnamesi şu adreste açıktır:",
    ),
    "swstatic": ("Static reference", "مرجع ایستا", "Statische Referenz", "Statik başvuru"),
    "swnojs": (
        "The interactive docs need JavaScript. Read the static API reference instead.",
        "مستندات تعاملی به جاوااسکریپت نیاز دارد. به‌جایش مرجع ایستای API را بخوانید.",
        "Die interaktive Doku braucht JavaScript. Lesen Sie stattdessen die statische API-Referenz.",
        "Etkileşimli belgeler JavaScript gerektirir. Bunun yerine statik API başvurusunu okuyun.",
    ),
    "contents": ("Contents", "فهرست", "Inhalt", "İçindekiler"),
    "auth": ("Authentication", "احراز هویت", "Authentifizierung", "Kimlik doğrulama"),
    "authp": (
        "Every data request needs your key as a Bearer token in the Authorization header. Keys start with gdk_ followed by 43 characters from A-Z, a-z, 0-9, underscore and hyphen. Keep the key on your servers: browsers may call the data endpoints only from gheymatapp.com and www.gheymatapp.com, for the interactive docs, and a key in your own website or app is exposed to everyone.",
        "هر درخواست داده باید کلیدتان را به‌صورت Bearer token در هدر Authorization داشته باشد. کلیدها با gdk_ شروع می‌شوند و بعد از آن ۴۳ نویسه از A-Z، a-z، 0-9، زیرخط و خط تیره می‌آید. کلید را روی سرورهای خودتان نگه دارید: مرورگر فقط از gheymatapp.com و www.gheymatapp.com و برای مستندات تعاملی می‌تواند نقاط دسترسی داده را صدا بزند، و کلیدی که در وب‌سایت یا اپ خودتان باشد برای همه آشکار است.",
        "Jede Datenanfrage braucht Ihren Schlüssel als Bearer-Token im Authorization-Header. Schlüssel beginnen mit gdk_ und enden mit 43 Zeichen aus A-Z, a-z, 0-9, Unterstrich und Bindestrich. Halten Sie den Schlüssel auf Ihren Servern: Browser dürfen die Datenendpunkte nur von gheymatapp.com und www.gheymatapp.com aus aufrufen, für die interaktive Doku, und ein Schlüssel in Ihrer eigenen Website oder App ist für alle sichtbar.",
        "Her veri isteği anahtarınızı Authorization başlığında Bearer token olarak içermelidir. Anahtarlar gdk_ ile başlar ve ardından A-Z, a-z, 0-9, alt çizgi ve tire karakterlerinden 43 karakter gelir. Anahtarı sunucularınızda tutun: tarayıcılar veri uç noktalarını yalnızca gheymatapp.com ve www.gheymatapp.com üzerinden, etkileşimli belgeler için çağırabilir; kendi web sitenizdeki ya da uygulamanızdaki anahtar herkese açıktır.",
    ),
    "base": ("Base URL", "نشانی پایه", "Basis-URL", "Temel URL"),
    "tryh": ("Copy-ready request", "درخواست آمادهٔ کپی", "Kopierfertige Anfrage", "Kopyalamaya hazır istek"),
    "tryp": (
        "Replace YOUR_API_KEY with your key and run the request from your server. To send a request from the browser, use the interactive API docs.",
        "YOUR_API_KEY را با کلیدتان جایگزین کنید و درخواست را از سرور خودتان اجرا کنید. برای فرستادن درخواست از مرورگر، از مستندات تعاملی API استفاده کنید.",
        "Ersetzen Sie YOUR_API_KEY durch Ihren Schlüssel und senden Sie die Anfrage von Ihrem Server. Für eine Anfrage aus dem Browser nutzen Sie die interaktive API-Doku.",
        "YOUR_API_KEY yerine anahtarınızı yazın ve isteği sunucunuzdan çalıştırın. Tarayıcıdan istek göndermek için etkileşimli API belgelerini kullanın.",
    ),
    "svcstatus": ("Service status", "وضعیت سرویس‌ها", "Dienststatus", "Hizmet durumu"),
    "endpoints": ("Endpoints", "نقاط دسترسی", "Endpunkte", "Uç noktalar"),
    "params": ("Parameters", "پارامترها", "Parameter", "Parametreler"),
    "response": ("Response fields", "فیلدهای پاسخ", "Antwortfelder", "Yanıt alanları"),
    "request": ("Example request", "نمونه درخواست", "Beispielanfrage", "Örnek istek"),
    "example": ("Example response", "نمونه پاسخ", "Beispielantwort", "Örnek yanıt"),
    "statuses": ("Possible errors", "خطاهای ممکن", "Mögliche Fehler", "Olası hatalar"),
    "name": ("Name", "نام", "Name", "Ad"),
    "in": ("In", "محل", "Ort", "Konum"),
    "required": ("Required", "الزامی", "Pflicht", "Zorunlu"),
    "yes": ("Yes", "بله", "Ja", "Evet"),
    "no": ("No", "خیر", "Nein", "Hayır"),
    "path": ("path", "مسیر", "Pfad", "yol"),
    "query": ("query", "کوئری", "Query", "sorgu"),
    "field": ("Field", "فیلد", "Feld", "Alan"),
    "type": ("Type", "نوع", "Typ", "Tür"),
    "desc": ("Description", "توضیح", "Beschreibung", "Açıklama"),
    "default": ("Default", "پیش‌فرض", "Standard", "Varsayılan"),
    "limits": ("Rate limits", "سقف درخواست", "Anfragelimits", "İstek sınırları"),
    "limitsp": (
        "Each key has a daily request limit that depends on its plan. The count resets at 00:00 UTC. Requests that return data count, and so do unknown codes in the accepted format. Errors from the feed and refused requests cost nothing. Every data response carries the headers below.",
        "هر کلید بسته به پلنش یک سقف روزانهٔ درخواست دارد. شمارش در ساعت ۰۰:۰۰ UTC صفر می‌شود. درخواست‌هایی که داده برمی‌گردانند حساب می‌شوند و کد ناشناخته با قالب درست هم حساب می‌شود. خطای منبع داده و درخواست ردشده هزینه‌ای ندارند. هر پاسخ داده این هدرها را دارد.",
        "Jeder Schlüssel hat je nach Stufe ein tägliches Anfragelimit. Der Zähler wird um 00:00 UTC zurückgesetzt. Anfragen, die Daten liefern, zählen, ebenso unbekannte Codes im gültigen Format. Fehler der Datenquelle und abgelehnte Anfragen kosten nichts. Jede Datenantwort trägt die folgenden Header.",
        "Her anahtarın planına bağlı bir günlük istek sınırı vardır. Sayaç 00:00 UTC'de sıfırlanır. Veri döndüren istekler ve geçerli biçimdeki bilinmeyen kodlar sayılır. Veri kaynağı hataları ve reddedilen istekler ücretsizdir. Her veri yanıtı aşağıdaki başlıkları taşır.",
    ),
    "plan": ("Plan", "پلن", "Stufe", "Plan"),
    "perday": ("Requests per day", "درخواست در روز", "Anfragen pro Tag", "Günlük istek"),
    "header": ("Header", "هدر", "Header", "Başlık"),
    "meaning": ("Meaning", "مفهوم", "Bedeutung", "Anlamı"),
    "overlimit": (
        "Past the daily limit the API answers 429 with the code daily_limit and a Retry-After header in seconds. Separately, 60 failed authentications in a minute from one address are answered with 429 and the code too_many_requests until the minute passes.",
        "بعد از سقف روزانه، API با ۴۲۹ و کد daily_limit و هدر Retry-After (به ثانیه) پاسخ می‌دهد. جدا از آن، ۶۰ احراز هویت ناموفق در یک دقیقه از یک نشانی با ۴۲۹ و کد too_many_requests پاسخ داده می‌شود تا آن دقیقه بگذرد.",
        "Über dem Tageslimit antwortet die API mit 429, dem Code daily_limit und einem Retry-After-Header in Sekunden. Davon getrennt werden 60 fehlgeschlagene Authentifizierungen pro Minute von einer Adresse mit 429 und dem Code too_many_requests beantwortet, bis die Minute vorbei ist.",
        "Günlük sınır aşıldığında API, daily_limit kodu ve saniye cinsinden Retry-After başlığıyla 429 döndürür. Ayrıca tek bir adresten dakikada 60 başarısız kimlik doğrulama, dakika bitene kadar 429 ve too_many_requests koduyla yanıtlanır.",
    ),
    "errors": ("Errors", "خطاها", "Fehler", "Hatalar"),
    "errorsp": (
        "Errors are JSON with a single error field holding a code. Branch on the code, not on the text.",
        "خطاها JSON هستند و فقط یک فیلد error با یک کد دارند. بر اساس کد تصمیم بگیرید، نه متن.",
        "Fehler sind JSON mit einem einzigen Feld error, das einen Code enthält. Verzweigen Sie nach dem Code, nicht nach dem Text.",
        "Hatalar, bir kod içeren tek bir error alanıyla JSON olarak döner. Metne değil koda göre dallanın.",
    ),
    "status": ("Status", "وضعیت", "Status", "Durum"),
    "code": ("Code", "کد", "Code", "Kod"),
    "when": ("When", "چه زمانی", "Wann", "Ne zaman"),
    "ratesnote": ("Some fields can be null when a row does not have that value.", "برخی فیلدها وقتی ردیفی آن مقدار را ندارد null هستند.", "Manche Felder sind null, wenn eine Zeile den Wert nicht hat.", "Bir satırda değer yoksa bazı alanlar null olabilir."),
    "ndash": ("Not found in the feed", "در داده‌ها پیدا نشد", "Nicht im Datenbestand", "Veride bulunamadı"),
}

PLANS = (("Starter", "استارتر", "Starter", "Starter", 1000), ("Pro", "پرو", "Pro", "Pro", 10000), ("Business", "بیزینس", "Business", "Business", 100000))
FA_DIGITS = str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬")
HEADER_TEXT = {
    "X-RateLimit-Limit": ("Requests allowed per UTC day for your plan.", "تعداد درخواست مجاز در هر روز UTC برای پلن شما.", "Erlaubte Anfragen pro UTC-Tag für Ihre Stufe.", "Planınız için UTC gününe düşen izinli istek sayısı."),
    "X-RateLimit-Remaining": ("Requests left today after this one.", "درخواست‌های باقی‌مانده امروز بعد از این درخواست.", "Heute verbleibende Anfragen nach dieser.", "Bu istekten sonra bugün kalan istekler."),
    "X-RateLimit-Reset": ("Unix time in seconds when the daily count resets, at the next 00:00 UTC.", "زمان یونیکس به ثانیه که شمارش روزانه صفر می‌شود، در ۰۰:۰۰ UTC بعدی.", "Unix-Zeit in Sekunden, zu der der Tageszähler um 00:00 UTC zurückgesetzt wird.", "Günlük sayacın bir sonraki 00:00 UTC'de sıfırlanacağı Unix zamanı (saniye)."),
    "Retry-After": ("Seconds until the daily limit resets. Sent with daily_limit.", "ثانیه‌های مانده تا صفر شدن سقف روزانه. همراه daily_limit می‌آید.", "Sekunden bis zum Zurücksetzen des Tageslimits. Wird mit daily_limit gesendet.", "Günlük sınırın sıfırlanmasına kalan saniye. daily_limit ile gönderilir."),
}
ERROR_TEXT = {
    "missing_key": ("No Authorization header, or it is not a Bearer token.", "هدر Authorization نیست یا Bearer token نیست.", "Kein Authorization-Header oder kein Bearer-Token.", "Authorization başlığı yok ya da Bearer token değil."),
    "invalid_key": ("The key has the wrong format or is not known.", "قالب کلید درست نیست یا کلید شناخته‌شده نیست.", "Der Schlüssel hat das falsche Format oder ist unbekannt.", "Anahtarın biçimi yanlış ya da anahtar bilinmiyor."),
    "disabled_key": ("The key is disabled or revoked, for example after a cancelled or failed payment.", "کلید غیرفعال یا لغو شده است، مثلاً بعد از لغو اشتراک یا پرداخت ناموفق.", "Der Schlüssel ist deaktiviert oder widerrufen, zum Beispiel nach einer Kündigung oder fehlgeschlagenen Zahlung.", "Anahtar devre dışı ya da iptal edildi; örneğin iptal edilen veya başarısız bir ödemeden sonra."),
    "trial_exhausted": ("The 5 requests of the free trial are used up. The plans field holds the address of the plans.", "۵ درخواست آزمایش رایگان تمام شده است. نشانی پلن‌ها در فیلد plans است.", "Die 5 Anfragen der kostenlosen Testphase sind aufgebraucht. Das Feld plans enthält die Adresse der Tarife.", "Ücretsiz denemenin 5 isteği bitti. Planların adresi plans alanındadır."),
    "ip_not_allowed": ("The key has a list of allowed IP addresses and the call came from another one. Change the list in your account.", "کلید فهرست IP مجاز دارد و درخواست از نشانی دیگری آمده است. فهرست را در حسابتان تغییر دهید.", "Der Schlüssel hat eine Liste erlaubter IP-Adressen und der Aufruf kam von einer anderen. Ändern Sie die Liste in Ihrem Konto.", "Anahtarın izinli IP adresleri listesi var ve istek başka bir adresten geldi. Listeyi hesabınızda değiştirin."),
    "unknown_code": ("The code is not in the feed or does not match the code format, or there is no history for it. A code in the accepted format costs one request from the daily limit.", "کد در داده‌ها نیست، با قالب کد نمی‌خواند یا تاریخچه‌ای برایش نیست. کدی که قالبش درست باشد یک درخواست از سقف روزانه کم می‌کند.", "Der Code ist nicht im Datenbestand, passt nicht zum Codeformat oder hat keinen Verlauf. Ein Code im gültigen Format kostet eine Anfrage vom Tageslimit.", "Kod veride yok, kod biçimine uymuyor ya da geçmişi yok. Geçerli biçimdeki bir kod günlük sınırdan bir istek düşürür."),
    "daily_limit": ("The daily request limit of the key is used up.", "سقف درخواست روزانهٔ کلید تمام شده است.", "Das tägliche Anfragelimit des Schlüssels ist aufgebraucht.", "Anahtarın günlük istek sınırı doldu."),
    "too_many_requests": ("Too many failed authentications from your address in a minute.", "احراز هویت ناموفق بیش از حد از نشانی شما در یک دقیقه.", "Zu viele fehlgeschlagene Authentifizierungen von Ihrer Adresse in einer Minute.", "Adresinizden bir dakikada çok fazla başarısız kimlik doğrulama."),
    "data_unavailable": ("The data could not be loaded or did not pass verification. Nothing is counted against your limit. Retry later.", "داده بارگذاری نشد یا تأیید نشد. چیزی از سقف شما کم نمی‌شود. بعداً دوباره تلاش کنید.", "Die Daten konnten nicht geladen werden oder bestanden die Prüfung nicht. Es wird nichts auf Ihr Limit angerechnet. Versuchen Sie es später erneut.", "Veri yüklenemedi veya doğrulanamadı. Sınırınızdan hiçbir şey düşülmez. Daha sonra tekrar deneyin."),
}
OPS = {
    "listRates": (
        ("List all rates", "فهرست همهٔ نرخ‌ها", "Alle Kurse auflisten", "Tüm kurları listele"),
        ("Returns every rate in the feed in one response. Costs one request from the daily limit.", "همهٔ نرخ‌های موجود را در یک پاسخ برمی‌گرداند. یک درخواست از سقف روزانه کم می‌کند.", "Liefert alle Kurse des Datenbestands in einer Antwort. Kostet eine Anfrage vom Tageslimit.", "Veri setindeki tüm kurları tek yanıtta döndürür. Günlük sınırdan bir istek düşer."),
    ),
    "getRate": (
        ("Get one rate", "یک نرخ", "Einen Kurs abrufen", "Tek bir kuru getir"),
        ("Returns the rate for one code.", "نرخ یک کد را برمی‌گرداند.", "Liefert den Kurs für einen Code.", "Bir kodun kurunu döndürür."),
    ),
    "getHistory": (
        ("Get daily history", "تاریخچهٔ روزانه", "Tagesverlauf abrufen", "Günlük geçmişi getir"),
        ("Returns the most recent daily points for one code, oldest first. History is available for the codes the feed carries history for; other codes answer 404.", "آخرین نقطه‌های روزانهٔ یک کد را از قدیم به جدید برمی‌گرداند. تاریخچه برای کدهایی هست که داده‌ها برایشان تاریخچه دارند؛ کدهای دیگر ۴۰۴ می‌دهند.", "Liefert die neuesten Tagespunkte für einen Code, älteste zuerst. Ein Verlauf existiert für Codes, für die der Datenbestand einen führt; andere Codes antworten mit 404.", "Bir kod için en yeni günlük noktaları, en eskiden başlayarak döndürür. Geçmiş, veri setinde geçmişi bulunan kodlar için vardır; diğer kodlar 404 yanıtlar."),
    ),
    "getForecast": (
        ("Get the next-week estimate", "برآورد هفتهٔ بعد", "Schätzung für die nächste Woche abrufen", "Gelecek hafta tahminini getir"),
        ("Returns the next-week estimate for one code, with a likely range. It is an estimate, not financial advice.", "برآورد هفتهٔ بعد یک کد را با بازهٔ محتمل برمی‌گرداند. این یک برآورد است، توصیه مالی نیست.", "Liefert die Schätzung für die nächste Woche für einen Code, mit wahrscheinlicher Spanne. Es ist eine Schätzung, keine Finanzberatung.", "Bir kod için olası aralıkla gelecek hafta tahminini döndürür. Bu bir tahmindir, finansal tavsiye değildir."),
    ),
}
PARAMS = {
    "code": ("Lowercase instrument code, for example usd, eur, btc.", "کد ابزار با حروف کوچک، مثلاً usd، eur، btc.", "Instrumentcode in Kleinbuchstaben, zum Beispiel usd, eur, btc.", "Küçük harfli enstrüman kodu, örneğin usd, eur, btc."),
    "days": ("Number of most recent points to return. Values below 1 become 1, above 365 become 365, and a missing or non-numeric value means 30.", "تعداد آخرین نقطه‌هایی که برگردانده می‌شود. مقدار کمتر از ۱ برابر ۱ و بیشتر از ۳۶۵ برابر ۳۶۵ می‌شود و مقدار نبود یا غیرعددی یعنی ۳۰.", "Anzahl der neuesten Punkte. Werte unter 1 werden 1, über 365 werden 365, ein fehlender oder nicht numerischer Wert bedeutet 30.", "Döndürülecek en yeni nokta sayısı. 1'in altı 1, 365'in üstü 365 olur; eksik veya sayısal olmayan değer 30 demektir."),
}
FIELDS = {
    "code": ("Lowercase code of the instrument.", "کد ابزار با حروف کوچک.", "Code des Instruments in Kleinbuchstaben.", "Enstrümanın küçük harfli kodu."),
    "Rate.code": ("Lowercase code of the instrument, the same value you pass in the path.", "کد ابزار با حروف کوچک، همان مقداری که در مسیر می‌فرستید.", "Code des Instruments in Kleinbuchstaben, derselbe Wert wie im Pfad.", "Enstrümanın küçük harfli kodu; yolda gönderdiğiniz değerle aynıdır."),
    "kind": ("Instrument family, for example currency, gold, coin or crypto.", "خانوادهٔ ابزار، مثلاً currency، gold، coin یا crypto.", "Instrumentfamilie, zum Beispiel currency, gold, coin oder crypto.", "Enstrüman ailesi, örneğin currency, gold, coin veya crypto."),
    "unit": ("How many units of the code the quoted prices cover. Most rows use 1.", "قیمت‌ها برای چند واحد از آن کد است. بیشتر ردیف‌ها ۱ دارند.", "Für wie viele Einheiten des Codes die Preise gelten. Die meisten Zeilen nutzen 1.", "Fiyatların koddan kaç birimi kapsadığı. Çoğu satır 1 kullanır."),
    "quote": ("Currency the prices are quoted in, toman or usd.", "واحد پولی قیمت‌ها: toman یا usd.", "Währung der Preise, toman oder usd.", "Fiyatların cinsi: toman veya usd."),
    "buy": ("Buy price in the quote currency. Null when the row has no buy and sell split.", "قیمت خرید به واحد قیمت‌گذاری. وقتی ردیف خرید و فروش جدا ندارد null است.", "Kaufpreis in der Quotewährung. Null, wenn die Zeile keine Aufteilung in Kauf und Verkauf hat.", "Fiyat cinsinden alış fiyatı. Satırda alış ve satış ayrımı yoksa null."),
    "sell": ("Sell price in the quote currency. Null when the row has no buy and sell split.", "قیمت فروش به واحد قیمت‌گذاری. وقتی ردیف خرید و فروش جدا ندارد null است.", "Verkaufspreis in der Quotewährung. Null, wenn die Zeile keine Aufteilung in Kauf und Verkauf hat.", "Fiyat cinsinden satış fiyatı. Satırda alış ve satış ayrımı yoksa null."),
    "Rate.price": ("Single price in the quote currency, for rows quoted without a buy and sell split. Null otherwise.", "قیمت واحد به واحد قیمت‌گذاری برای ردیف‌هایی که خرید و فروش جدا ندارند. در غیر این صورت null.", "Einzelpreis in der Quotewährung für Zeilen ohne Aufteilung in Kauf und Verkauf. Sonst null.", "Alış ve satış ayrımı olmayan satırlar için fiyat cinsinden tek fiyat. Aksi halde null."),
    "usdPrice": ("Price in US dollars, present on crypto rows. Null otherwise.", "قیمت به دلار آمریکا، در ردیف‌های رمزارز. در غیر این صورت null.", "Preis in US-Dollar, bei Krypto-Zeilen vorhanden. Sonst null.", "ABD doları cinsinden fiyat, kripto satırlarında bulunur. Aksi halde null."),
    "tomanPrice": ("Price converted to toman, present on crypto rows. Null otherwise.", "قیمت تبدیل‌شده به تومان، در ردیف‌های رمزارز. در غیر این صورت null.", "In Toman umgerechneter Preis, bei Krypto-Zeilen vorhanden. Sonst null.", "Tomana çevrilmiş fiyat, kripto satırlarında bulunur. Aksi halde null."),
    "computed": ("True when Gheymat computes the row as a cross-rate instead of quoting it directly.", "وقتی «قیمت» ردیف را به‌صورت نرخ متقاطع حساب کرده و مستقیم نقل نکرده، true است.", "True, wenn Gheymat die Zeile als Kreuzkurs berechnet, statt sie direkt zu notieren.", "Gheymat satırı doğrudan almak yerine çapraz kur olarak hesapladığında true."),
    "en": ("English display name.", "نام نمایشی انگلیسی.", "Englischer Anzeigename.", "İngilizce görünen ad."),
    "fa": ("Persian display name.", "نام نمایشی فارسی.", "Persischer Anzeigename.", "Farsça görünen ad."),
    "updatedAt": ("Time the underlying feed was published, UTC.", "زمان انتشار داده‌های پایه، به UTC.", "Zeitpunkt der Veröffentlichung des zugrunde liegenden Datenbestands, UTC.", "Temel verinin yayımlandığı zaman, UTC."),
    "Rate.updatedAt": ("Time the feed was published, UTC.", "زمان انتشار داده‌ها، به UTC.", "Zeitpunkt der Veröffentlichung des Datenbestands, UTC.", "Verinin yayımlandığı zaman, UTC."),
    "stale": ("True when the feed is more than 2 hours old. The data is still served.", "وقتی داده‌ها بیش از ۲ ساعت قدمت دارند true است. داده همچنان ارائه می‌شود.", "True, wenn der Datenbestand älter als 2 Stunden ist. Die Daten werden trotzdem geliefert.", "Veri 2 saatten eskiyse true. Veri yine de sunulur."),
    "rate": ("The requested rate.", "نرخ درخواست‌شده.", "Der angeforderte Kurs.", "İstenen kur."),
    "rates": ("Every rate in the feed.", "همهٔ نرخ‌های موجود.", "Jeder Kurs im Datenbestand.", "Veri setindeki her kur."),
    "days": ("Number of points returned.", "تعداد نقطه‌های برگردانده‌شده.", "Anzahl der gelieferten Punkte.", "Döndürülen nokta sayısı."),
    "points": ("Daily points, oldest first.", "نقطه‌های روزانه، از قدیم به جدید.", "Tagespunkte, älteste zuerst.", "Günlük noktalar, en eskiden başlayarak."),
    "date": ("Calendar day of the point.", "روز تقویمی نقطه.", "Kalendertag des Punkts.", "Noktanın takvim günü."),
    "HistoryPoint.price": ("Price for the day.", "قیمت آن روز.", "Preis für den Tag.", "Günün fiyatı."),
    "HistoryPoint.buy": ("Buy price for the day. Present only when the day has one.", "قیمت خرید آن روز. فقط وقتی آن روز دارد می‌آید.", "Kaufpreis für den Tag. Nur vorhanden, wenn der Tag einen hat.", "Günün alış fiyatı. Yalnızca o günde varsa bulunur."),
    "HistoryPoint.sell": ("Sell price for the day. Present only when the day has one.", "قیمت فروش آن روز. فقط وقتی آن روز دارد می‌آید.", "Verkaufspreis für den Tag. Nur vorhanden, wenn der Tag einen hat.", "Günün satış fiyatı. Yalnızca o günde varsa bulunur."),
    "generatedAt": ("Time the estimate was produced, UTC.", "زمان تولید برآورد، به UTC.", "Zeitpunkt der Erstellung der Schätzung, UTC.", "Tahminin üretildiği zaman, UTC."),
    "basis": ("The price the estimate starts from.", "قیمتی که برآورد از آن شروع می‌شود.", "Der Preis, von dem die Schätzung ausgeht.", "Tahminin başladığı fiyat."),
    "ForecastBasis.date": ("Day the estimate starts from.", "روزی که برآورد از آن شروع می‌شود.", "Tag, von dem die Schätzung ausgeht.", "Tahminin başladığı gün."),
    "ForecastBasis.price": ("Price on that day.", "قیمت در آن روز.", "Preis an diesem Tag.", "O günkü fiyat."),
    "horizonDays": ("How many days ahead the estimate looks.", "برآورد چند روز جلوتر را نگاه می‌کند.", "Wie viele Tage die Schätzung vorausblickt.", "Tahminin kaç gün ilerisine baktığı."),
    "target": ("Day the estimate is for.", "روزی که برآورد برای آن است.", "Tag, für den die Schätzung gilt.", "Tahminin ait olduğu gün."),
    "likely": ("Most likely price on the target day.", "محتمل‌ترین قیمت در روز هدف.", "Wahrscheinlichster Preis am Zieltag.", "Hedef günde en olası fiyat."),
    "low": ("Lower end of the likely range.", "حد پایین بازهٔ محتمل.", "Unteres Ende der wahrscheinlichen Spanne.", "Olası aralığın alt ucu."),
    "high": ("Upper end of the likely range.", "حد بالای بازهٔ محتمل.", "Oberes Ende der wahrscheinlichen Spanne.", "Olası aralığın üst ucu."),
    "coverage": ("Share of past outcomes that fell inside the range, from 0 to 1.", "سهمی از نتیجه‌های گذشته که درون بازه افتاده، از ۰ تا ۱.", "Anteil vergangener Ergebnisse innerhalb der Spanne, von 0 bis 1.", "Geçmiş sonuçların aralığa düşen payı, 0 ile 1 arası."),
}


def spans(texts):
    return "".join('<span data-l="%s">%s</span>' % (lang, text) for lang, text in zip(LANGS, texts))


def ui(key):
    return spans([html.escape(t) for t in UI[key]])


def esc_all(texts):
    return spans([html.escape(t) for t in texts])


def num(n, lang):
    s = "{:,}".format(n)
    return s.translate(FA_DIGITS) if lang == "fa" else s


def load_spec(path=SPEC_PATH):
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    if not str(spec.get("openapi", "")).startswith("3.1"):
        raise ValueError("openapi.json: not an OpenAPI 3.1 document")
    return spec


def resolve(spec, node):
    while "$ref" in node:
        target = spec
        for part in node["$ref"][2:].split("/"):
            target = target[part]
        node = target
    return node


def schema_name(node):
    return node["$ref"].rsplit("/", 1)[-1] if "$ref" in node else None


def type_label(spec, node):
    node = resolve(spec, node)
    t = node.get("type")
    if isinstance(t, list):
        return " | ".join(t)
    return t or "object"


def flatten(spec, node, prefix=""):
    owner = schema_name(node)
    schema = resolve(spec, node)
    out = []
    for name, prop in schema["properties"].items():
        resolved = resolve(spec, prop)
        label = type_label(spec, prop)
        out.append((prefix + name, label, owner, name, prop, resolved))
        if resolved.get("type") == "object" and "properties" in resolved:
            out.extend(flatten(spec, prop, prefix + name + "."))
        elif resolved.get("type") == "array" and "$ref" in resolved.get("items", {}):
            out.extend(flatten(spec, resolved["items"], prefix + name + "[]."))
    return out


def field_texts(owner, name, prop, resolved):
    key = owner + "." + name if owner else name
    for k in (key, name):
        if k in FIELDS:
            return FIELDS[k]
    raise ValueError("apidocs: no translations for field %s" % key)


def table(head, rows, caption):
    th = "".join("<th scope=\"col\">%s</th>" % h for h in head)
    body = "".join("<tr>%s</tr>" % "".join(r) for r in rows)
    return '<div class="tbl" tabindex="0"><table><caption class="sr">%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (caption, th, body)


def td(x):
    return "<td>%s</td>" % x


def th_row(x):
    return '<th scope="row">%s</th>' % x


def code(x):
    return "<code>%s</code>" % html.escape(x)


def sample_json(example):
    return html.escape(json.dumps(example, indent=2, ensure_ascii=True))


def pre(text):
    return '<pre dir="ltr"><code>%s</code></pre>' % html.escape(text)


def samples(path, op):
    url_path = path.replace("{code}", "usd")
    query = {p["name"]: p["example"] for p in op.get("parameters", []) if p["in"] == "query"}
    qs = "?" + "&".join("%s=%s" % kv for kv in query.items()) if query else ""
    full = "https://data.gheymatapp.com" + url_path
    curl = 'curl -H "Authorization: Bearer %s" \\\n  "%s%s"' % (PLACEHOLDER, full, qs)
    py_params = "    params=%s,\n" % json.dumps(query) if query else ""
    py = 'import requests\n\nresponse = requests.get(\n    "%s",\n%s    headers={"Authorization": "Bearer %s"},\n    timeout=10,\n)\nresponse.raise_for_status()\nprint(response.json())' % (full, py_params, PLACEHOLDER)
    js = 'const response = await fetch("%s%s", {\n  headers: { Authorization: "Bearer %s" },\n});\nif (!response.ok) throw new Error(`HTTP ${response.status}`);\nconsole.log(await response.json());' % (full, qs, PLACEHOLDER)
    return (("curl", curl), ("Python", py), ("JavaScript", js))


def tabs(tab_id, items):
    inputs = []
    panels = []
    for i, (label, text) in enumerate(items, 1):
        checked = " checked" if i == 1 else ""
        inputs.append('<input class="sr" type="radio" name="%s" id="%s-%d"%s><label for="%s-%d">%s</label>' % (tab_id, tab_id, i, checked, tab_id, i, label))
        panels.append('<div class="tp">%s</div>' % pre(text))
    return '<div class="tabs">%s%s</div>' % ("".join(inputs), "".join(panels))


def error_rows(spec, op):
    rows = []
    for status, resp in op["responses"].items():
        if status == "200":
            continue
        resolved = resolve(spec, resp)
        for err in resolved["content"]["application/json"]["schema"]["properties"]["error"]["enum"]:
            rows.append((status, err))
    return rows


def endpoint(spec, path, method, op):
    oid = op["operationId"]
    summary_texts, desc_texts = OPS[oid]
    if summary_texts[0] != op["summary"] or desc_texts[0] != op["description"]:
        raise ValueError("apidocs: spec text for %s changed, update OPS" % oid)
    parts = ['<section class="ep" id="ep-%s">' % oid]
    parts.append('<h3><span class="mth">%s</span> <code dir="ltr">%s</code></h3>' % (method.upper(), html.escape(path)))
    parts.append("<p><strong>%s</strong></p><p>%s</p>" % (esc_all(summary_texts), esc_all(desc_texts)))
    if op.get("parameters"):
        rows = []
        for p in op["parameters"]:
            if PARAMS[p["name"]][0] != p["description"]:
                raise ValueError("apidocs: spec text for parameter %s changed, update PARAMS" % p["name"])
            schema = p["schema"]
            default = code(str(schema["default"])) if "default" in schema else "-"
            rows.append([th_row(code(p["name"])), td(ui("path") if p["in"] == "path" else ui("query")), td(ui("yes") if p.get("required") else ui("no")), td(code(schema["type"])), td(default), td(esc_all(PARAMS[p["name"]]))])
        head = [ui("name"), ui("in"), ui("required"), ui("type"), ui("default"), ui("desc")]
        parts.append("<h4>%s</h4>%s" % (ui("params"), table(head, rows, ui("params"))))
    success = op["responses"]["200"]["content"]["application/json"]
    rows = []
    for dotted, label, owner, name, prop, resolved in flatten(spec, success["schema"]):
        texts = field_texts(owner, name, prop, resolved)
        if prop.get("description") not in (None, texts[0]):
            raise ValueError("apidocs: spec text for field %s changed, update FIELDS" % dotted)
        rows.append([th_row(code(dotted)), td(code(label)), td(esc_all(texts))])
    parts.append("<h4>%s</h4><p class=\"fine\">%s</p>%s" % (ui("response"), ui("ratesnote"), table([ui("field"), ui("type"), ui("desc")], rows, ui("response"))))
    parts.append("<h4>%s</h4>%s" % (ui("request"), tabs("t-" + oid, samples(path, op))))
    parts.append("<details class=\"resp\"><summary>%s</summary><pre dir=\"ltr\"><code>%s</code></pre></details>" % (ui("example"), sample_json(success["example"])))
    codes = []
    for status, err in error_rows(spec, op):
        codes.append("<li><code>%s</code> <code>%s</code></li>" % (status, err))
    parts.append("<h4>%s</h4><ul class=\"errs\">%s</ul>" % (ui("statuses"), "".join(codes)))
    parts.append("</section>")
    return "".join(parts)


def main_html(spec):
    paths = [(p, m, spec["paths"][p][m]) for p in spec["paths"] for m in METHODS if m in spec["paths"][p]]
    nav = ['<li><a href="#authentication">%s</a></li>' % ui("auth")]
    for path, method, op in paths:
        nav.append('<li><a href="#ep-%s"><span class="mth">%s</span> <code dir="ltr">%s</code></a></li>' % (op["operationId"], method.upper(), html.escape(path)))
    nav.append('<li><a href="#rate-limits">%s</a></li><li><a href="#errors">%s</a></li>' % (ui("limits"), ui("errors")))
    out = ['<main id="main">\n  <section class="api pg docs">\n    <div class="wrap">']
    out.append('<div class="api-hero"><span class="badge"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/></svg><span data-l="en">OpenAPI 3.1</span><span data-l="fa">OpenAPI 3.1</span><span data-l="de">OpenAPI 3.1</span><span data-l="tr">OpenAPI 3.1</span></span>')
    out.append('<h1>%s</h1><p class="lead">%s <code dir="ltr">%s</code></p>' % (ui("title"), ui("lead"), "https://data.gheymatapp.com/v1/openapi.json"))
    out.append('<div class="cta"><a class="btn" href="/api#get-key"><span>%s</span></a><a class="btn ghost" href="/api"><span>%s</span></a><a class="btn ghost" href="/status"><span>%s</span></a></div></div>' % (ui("getkey"), ui("overview"), ui("svcstatus")))
    out.append('<div class="docs-layout"><nav class="dnav" aria-labelledby="dnavh"><p class="dnavh" id="dnavh">%s</p><ul>%s</ul></nav><div class="dmain">' % (ui("contents"), "".join(nav)))
    out.append('<section id="authentication"><h2>%s</h2><p>%s</p><p>%s <code dir="ltr">https://data.gheymatapp.com</code></p>' % (ui("auth"), ui("authp"), ui("base")))
    out.append(pre('curl -H "Authorization: Bearer %s" \\\n  "https://data.gheymatapp.com/v1/rates/usd"' % PLACEHOLDER))
    out.append('<p class="fine">%s</p></section>' % ui("tryp"))
    out.append('<section id="endpoints"><h2>%s</h2>' % ui("endpoints"))
    for path, method, op in paths:
        out.append(endpoint(spec, path, method, op))
    out.append("</section>")
    out.append('<section id="rate-limits"><h2>%s</h2><p>%s</p>' % (ui("limits"), ui("limitsp")))
    plan_rows = []
    for en, fa, de, tr, n in PLANS:
        cells = "".join('<span data-l="%s"><bdi>%s%s</bdi></span>' % (lang, num(n, lang), "+" if n >= 100000 else "") for lang in LANGS)
        plan_rows.append([th_row(esc_all((en, fa, de, tr))), td(cells)])
    out.append(table([ui("plan"), ui("perday")], plan_rows, ui("limits")))
    header_rows = []
    for name in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset", "Retry-After"):
        header_rows.append([th_row(code(name)), td(esc_all(HEADER_TEXT[name]))])
    comp = spec["components"]["headers"]
    for key, name in (("XRateLimitLimit", "X-RateLimit-Limit"), ("XRateLimitRemaining", "X-RateLimit-Remaining"), ("XRateLimitReset", "X-RateLimit-Reset")):
        if comp[key]["description"] != HEADER_TEXT[name][0]:
            raise ValueError("apidocs: spec text for %s changed, update HEADER_TEXT" % name)
    out.append(table([ui("header"), ui("meaning")], header_rows, ui("limits")))
    out.append("<p>%s</p></section>" % ui("overlimit"))
    out.append('<section id="errors"><h2>%s</h2><p>%s</p>' % (ui("errors"), ui("errorsp")))
    rows = []
    status_of = {}
    for rname, resp in spec["components"]["responses"].items():
        for err in resp["content"]["application/json"]["schema"]["properties"]["error"]["enum"]:
            status_of[err] = rname
    status_code = {"Unauthorized": "401", "PaymentRequired": "402", "Forbidden": "403", "NotFound": "404", "TooManyRequests": "429", "Unavailable": "503"}
    for err, rname in status_of.items():
        if err not in ERROR_TEXT:
            raise ValueError("apidocs: no translations for error %s" % err)
        rows.append([th_row(code(status_code[rname])), td(code(err)), td(esc_all(ERROR_TEXT[err]))])
    out.append(table([ui("status"), ui("code"), ui("when")], rows, ui("errors")))
    out.append(pre('{\n  "error": "invalid_key"\n}'))
    out.append("</section></div></div>\n    </div>\n  </section>\n</main>")
    return "".join(out)


def page(api_source):
    spec = load_spec()
    head, rest = api_source.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    head = head.replace(' aria-current="page"', "")
    return head + main_html(spec) + tail


def swagger_main():
    out = ['<main id="main">\n  <section class="api pg docs">\n    <div class="wrap">']
    out.append('<div class="api-hero"><span class="badge"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/></svg><span data-l="en">OpenAPI 3.1</span><span data-l="fa">OpenAPI 3.1</span><span data-l="de">OpenAPI 3.1</span><span data-l="tr">OpenAPI 3.1</span></span>')
    out.append('<h1>%s</h1><p class="lead">%s <code dir="ltr">%s</code></p>' % (ui("swtitle"), ui("swlead"), "https://gheymatapp.com/openapi.json"))
    out.append('<div class="cta"><a class="btn" href="/api#get-key"><span>%s</span></a><a class="btn ghost" href="/api/reference"><span>%s</span></a><a class="btn ghost" href="/status"><span>%s</span></a></div></div>' % (ui("getkey"), ui("swstatic"), ui("svcstatus")))
    out.append('<div id="swagger-ui" class="swg" dir="ltr"></div>')
    out.append('<noscript><p class="fine">%s <a href="/api/reference">%s</a></p></noscript>' % (ui("swnojs"), ui("swstatic")))
    out.append("</div>\n  </section>\n</main>")
    return "".join(out)


def swagger_page(api_source):
    head, rest = api_source.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    head = head.replace(' aria-current="page"', "")
    tail, swapped = re.subn(r'<script src="/api\.js\?v=\d+"></script>', '<script src="/vendor/swagger-ui/%s/swagger-ui-bundle.js"></script>\n<script src="/swagger-init.js?v=1"></script>' % SWAGGER_VERSION, tail)
    if swapped != 1:
        raise ValueError("api.html: expected one api.js script tag to swap for Swagger UI, found %d" % swapped)
    return head + swagger_main() + tail
