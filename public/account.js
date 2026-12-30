(function () {
  'use strict';
  var API = 'https://data.gheymatapp.com';
  var GOOGLE = 'https://accounts.google.com/o/oauth2/v2/auth';
  var GOOGLE_KEY = 'gheymat-google';
  var IDT = 'https://identitytoolkit.googleapis.com/v1/accounts:';
  var STS = 'https://securetoken.googleapis.com/v1/token';
  var MAIL = 'https://api.gheymatapp.com/v1/account/';
  var MAIL_WAIT = 60000;
  var MAIL_KEY = 'gheymat-mail-wait';
  var SESSION_KEY = 'gheymat-account';
  var NET_KEY = 'gheymat-account-net';
  var HERE_KEY = 'gheymat-account-here';
  var IDLE = 30 * 86400000;
  var PLAN_KEY = 'gheymat-plan';
  var PROFILE = 'https://firestore.googleapis.com/v1/projects/gheymat-6508d/databases/(default)/documents/users/';
  var root = document.documentElement;
  var meta = document.querySelector('meta[name="gheymat-firebase-web-key"]');
  var firebaseKey = meta ? meta.getAttribute('content') || '' : '';
  var googleId = (document.querySelector('meta[name="gheymat-google-client-id"]') || {}).content || '';
  var dash = document.getElementById('acDash');
  if (!dash) return;

  var M = {
    en: { offline: 'You are offline. Check your connection and try again.', newNet: 'You are on a different network. Please sign in again.', passSet: 'Password changed. Use the new one here and in the app.', linkOld: 'This link has expired or was already used. Sign in, or ask for a new one.', waitSend: 'Send again in {s} s', delOrder: 'A paid order is still open. Contact support.', wayPass: 'Email and password', forPlan: 'Create an account or sign in to get {p}.', passSent: 'We sent you a link to set a new password.', signAgain: 'Sign in again, then delete your account.', deleted: 'Your account is deleted.', delPlan: 'Your plan still renews. Cancel it in Billing first.', badEmail: 'That email looks wrong.', needPass: 'Enter your password.', weakPass: 'Use at least 8 characters.', invalidCreds: 'Email or password is wrong. Joined in the app? Use “Forgot password?”.', exists: 'An account already exists for this email. Sign in instead.', tooMany: 'Too many attempts. Try again later.', disabled: 'This account is disabled. Contact support.', fail: 'Something went wrong. Please try again.', loading: 'Loading…', signedOut: 'You are signed out.', sessionEnded: 'Your session ended. Sign in again.', sentVerify: 'We sent you a confirmation link.', notYet: 'Your email is not confirmed yet. Open the link we sent, then try again.', resetSent: 'If an account exists for this address, we sent a link to set a new password.', trialUsed: 'The free trial was already used on this account.', trialDone: 'Your free key is ready.', copied: 'Copied.', copyFail: 'Copy failed. Select the key and copy it by hand.', hi: 'Hi, {n}', left: '{n} left · {p} used', capToday: 'Requests today', capTrial: 'Free requests used', trialLine: 'of {limit}', todayLine: 'of {limit}\nResets at {teh}\u00a0Tehran · {ber}\u00a0Berlin', totalLine: '{n} requests since {d}', keyEnding: 'Ends in {h}', keyCreated: 'Key created on {d}. Its ending was not stored.', keyNone: 'The key ending is not stored for this key.', renewsOn: 'Renews on {d}', endsOn: 'Ends on {d}', ipFull: 'You can list up to 10 addresses.', ipBad: 'Enter one IP address or a small range: up to /24, or /48 for IPv6.', ipSaved: 'Addresses saved.', ipMine: 'Your current address is {ip}.', linkOk: 'Key linked.', linkUsed: 'This key is already linked to an account.', linkFail: 'We could not link this key. Check it and try again.', linkMail: 'This key cannot be linked here. Sign in with the email you used to buy it, or contact support.', billFail: 'Billing is not available right now. Try again later.', tier_starter: 'Starter', tier_pro: 'Pro', tier_business: 'Business', tier_trial: 'Free trial', remove: 'Remove', st_active: 'Active', st_past_due: 'Payment late', st_canceled: 'Cancelled', st_blocked: 'Blocked', on: 'On', off: 'Off', twoOn: 'Two-step sign-in is on.', twoHas: 'Two-step sign-in is already on. No recovery code? Turn it off and on again.', twoOff: 'Two-step sign-in is off.', needCode: 'Enter your code to continue.', wrongCode: 'That code is not right.', wrongRec: 'That recovery code is not right.', codeUsed: 'That code was already used; wait for the next one.', codeExpired: 'That took too long; please start again.', recAgain: 'Enter a code from your app. If the new entry works, turn two-step sign-in off and on to get a new recovery code. If not, use your recovery code again.', locked: 'Too many wrong codes; try again after {t}.', unavail: 'The service is unavailable; try again in a few minutes.', codeCopyFail: 'Copy failed; select the text and copy it by hand.' },
    fa: { offline: 'اینترنت شما قطع است. اتصال را بررسی کنید و دوباره امتحان کنید.', newNet: 'شبکهٔ شما عوض شده است. لطفاً دوباره وارد شوید.', passSet: 'رمز عبور تغییر کرد. از این پس همین رمز را در سایت و اپ به کار ببرید.', linkOld: 'این پیوند منقضی شده یا پیش‌تر استفاده شده است. وارد شوید یا پیوند تازه بگیرید.', waitSend: 'ارسال دوباره تا {s} ثانیه', delOrder: 'یک سفارش پرداخت‌شده هنوز باز است. با پشتیبانی تماس بگیرید.', wayPass: 'ایمیل و رمز', forPlan: 'برای گرفتن پلن {p} حساب بسازید یا وارد شوید.', passSent: 'پیوند تعیین رمز جدید را برایتان فرستادیم.', signAgain: 'دوباره وارد شوید و بعد حساب را حذف کنید.', deleted: 'حساب شما حذف شد.', delPlan: 'پلن شما هنوز تمدید می‌شود. اول آن را در «پرداخت» لغو کنید.', badEmail: 'این ایمیل درست به نظر نمی‌رسد.', needPass: 'رمز عبور را وارد کنید.', weakPass: 'دست‌کم ۸ نویسه بنویسید.', invalidCreds: 'ایمیل یا رمز عبور درست نیست. اگر در اپ ثبت‌نام کرده‌اید، «رمز را فراموش کردید؟» را بزنید.', exists: 'برای این ایمیل از قبل حساب هست. وارد شوید.', tooMany: 'تلاش‌های زیادی شد. بعداً دوباره امتحان کنید.', disabled: 'این حساب غیرفعال است. با پشتیبانی تماس بگیرید.', fail: 'مشکلی پیش آمد. دوباره امتحان کنید.', loading: 'در حال بارگذاری…', signedOut: 'از حساب خارج شدید.', sessionEnded: 'نشست شما تمام شد. دوباره وارد شوید.', sentVerify: 'پیوند تأیید را برایتان فرستادیم.', notYet: 'ایمیل شما هنوز تأیید نشده است. پیوندی را که فرستادیم باز کنید و دوباره امتحان کنید.', resetSent: 'اگر برای این نشانی حسابی باشد، پیوند تعیین رمز جدید فرستاده شده است.', trialUsed: 'آزمایش رایگان قبلاً برای این حساب استفاده شده است.', trialDone: 'کلید رایگان شما آماده است.', copied: 'کپی شد.', copyFail: 'کپی نشد. کلید را انتخاب کنید و دستی کپی کنید.', hi: 'سلام، {n}', left: '{n} باقی مانده · {p} مصرف‌شده', capToday: 'درخواست‌های امروز', capTrial: 'درخواست‌های رایگان استفاده‌شده', trialLine: 'از {limit}', todayLine: 'از {limit}\nصفر می‌شود: {teh}\u00a0بامداد\u00a0تهران · {ber}\u00a0بامداد\u00a0برلین', totalLine: '{n} درخواست از {d}', keyEnding: 'پایان کلید: {h}', keyCreated: 'کلید در {d} ساخته شد. پایان آن ذخیره نشده است.', keyNone: 'پایان این کلید ذخیره نشده است.', renewsOn: 'تمدید در {d}', endsOn: 'پایان در {d}', ipFull: 'می‌توانید تا ۱۰ نشانی فهرست کنید.', ipBad: 'یک نشانی IP یا یک بازهٔ کوچک بنویسید: حداکثر \u2066/24\u2069 و برای IPv6 حداکثر \u2066/48\u2069.', ipSaved: 'نشانی‌ها ذخیره شد.', ipMine: 'نشانی فعلی شما {ip} است.', linkOk: 'کلید به حسابتان وصل شد.', linkUsed: 'این کلید از قبل به یک حساب وصل است.', linkFail: 'این کلید وصل نشد. آن را بررسی کنید و دوباره امتحان کنید.', linkMail: 'این کلید را نمی‌شود اینجا وصل کرد. با ایمیلی که با آن خرید کرده‌اید وارد شوید یا با پشتیبانی تماس بگیرید.', billFail: 'پرداخت فعلاً در دسترس نیست. بعداً دوباره امتحان کنید.', tier_starter: 'استارتر', tier_pro: 'پرو', tier_business: 'بیزنس', tier_trial: 'آزمایش رایگان', remove: 'حذف', st_active: 'فعال', st_past_due: 'پرداخت عقب افتاده', st_canceled: 'لغو شده', st_blocked: 'مسدود', on: 'روشن', off: 'خاموش', twoOn: 'ورود دومرحله‌ای روشن است.', twoHas: 'ورود دومرحله‌ای از قبل روشن است. کد بازیابی ندارید؟ یک بار خاموش و روشنش کنید.', twoOff: 'ورود دومرحله‌ای خاموش است.', needCode: 'برای ادامه کد را وارد کنید.', wrongCode: 'این کد درست نیست.', wrongRec: 'این کد بازیابی درست نیست.', codeUsed: 'این کد قبلاً استفاده شده است؛ منتظر کد بعدی بمانید.', codeExpired: 'زمان تمام شد؛ از نو شروع کنید.', recAgain: 'کدی از برنامه وارد کنید. اگر مورد تازه کار کرد، ورود دومرحله‌ای را خاموش و روشن کنید تا کد بازیابی تازه بگیرید. اگر نه، دوباره کد بازیابی را بزنید.', locked: 'کدهای اشتباه زیادی وارد شد؛ بعد از ساعت {t} دوباره امتحان کنید.', unavail: 'سرویس در دسترس نیست؛ چند دقیقهٔ دیگر امتحان کنید.', codeCopyFail: 'کپی نشد؛ متن را انتخاب و دستی کپی کنید.' },
    de: { offline: 'Sie sind offline. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.', newNet: 'Sie sind in einem anderen Netzwerk. Bitte melden Sie sich erneut an.', passSet: 'Passwort geändert. Verwenden Sie das neue hier und in der App.', linkOld: 'Dieser Link ist abgelaufen oder wurde schon verwendet. Melden Sie sich an oder fordern Sie einen neuen an.', waitSend: 'Erneut senden in {s} s', delOrder: 'Eine bezahlte Bestellung ist noch offen. Wenden Sie sich an den Support.', wayPass: 'E-Mail und Passwort', forPlan: 'Erstellen Sie ein Konto oder melden Sie sich an, um {p} zu erhalten.', passSent: 'Wir haben Ihnen einen Link für ein neues Passwort geschickt.', signAgain: 'Melden Sie sich erneut an und löschen Sie dann Ihr Konto.', deleted: 'Ihr Konto ist gelöscht.', delPlan: 'Ihr Tarif verlängert sich noch. Kündigen Sie ihn zuerst unter „Abrechnung“.', badEmail: 'Diese E-Mail-Adresse sieht falsch aus.', needPass: 'Geben Sie Ihr Passwort ein.', weakPass: 'Verwenden Sie mindestens 8 Zeichen.', invalidCreds: 'E-Mail oder Passwort ist falsch. In der App registriert? Nutzen Sie „Passwort vergessen?“.', exists: 'Für diese E-Mail gibt es bereits ein Konto. Melden Sie sich an.', tooMany: 'Zu viele Versuche. Versuchen Sie es später erneut.', disabled: 'Dieses Konto ist deaktiviert. Wenden Sie sich an den Support.', fail: 'Etwas ist schiefgegangen. Bitte versuchen Sie es erneut.', loading: 'Wird geladen…', signedOut: 'Sie sind abgemeldet.', sessionEnded: 'Ihre Sitzung ist abgelaufen. Melden Sie sich erneut an.', sentVerify: 'Wir haben Ihnen einen Bestätigungslink gesendet.', notYet: 'Ihre E-Mail ist noch nicht bestätigt. Öffnen Sie den Link, den wir gesendet haben, und versuchen Sie es erneut.', resetSent: 'Wenn es ein Konto für diese Adresse gibt, haben wir einen Link zum Festlegen eines neuen Passworts gesendet.', trialUsed: 'Die kostenlose Testphase wurde für dieses Konto bereits genutzt.', trialDone: 'Ihr kostenloser Schlüssel ist bereit.', copied: 'Kopiert.', copyFail: 'Kopieren fehlgeschlagen. Wählen Sie den Schlüssel aus und kopieren Sie ihn von Hand.', hi: 'Hallo, {n}', left: 'Noch {n} · {p} genutzt', capToday: 'Anfragen heute', capTrial: 'Kostenlose Anfragen genutzt', trialLine: 'von {limit}', todayLine: 'von {limit}\nReset um {teh}\u00a0Teheran · {ber}\u00a0Berlin', totalLine: '{n} Anfragen seit {d}', keyEnding: 'Endet auf {h}', keyCreated: 'Schlüssel erstellt am {d}. Das Ende wurde nicht gespeichert.', keyNone: 'Das Ende dieses Schlüssels wurde nicht gespeichert.', renewsOn: 'Verlängert sich am {d}', endsOn: 'Endet am {d}', ipFull: 'Sie können bis zu 10 Adressen eintragen.', ipBad: 'Geben Sie eine IP-Adresse oder einen kleinen Bereich ein: höchstens /24, bei IPv6 höchstens /48.', ipSaved: 'Adressen gespeichert.', ipMine: 'Ihre aktuelle Adresse ist {ip}.', linkOk: 'Schlüssel verknüpft.', linkUsed: 'Dieser Schlüssel ist bereits mit einem Konto verknüpft.', linkFail: 'Dieser Schlüssel konnte nicht verknüpft werden. Prüfen Sie ihn und versuchen Sie es erneut.', linkMail: 'Dieser Schlüssel kann hier nicht verknüpft werden. Melden Sie sich mit der E-Mail-Adresse an, mit der Sie ihn gekauft haben, oder wenden Sie sich an den Support.', billFail: 'Die Abrechnung ist gerade nicht verfügbar. Versuchen Sie es später erneut.', tier_starter: 'Starter', tier_pro: 'Pro', tier_business: 'Business', tier_trial: 'Kostenlose Testphase', remove: 'Entfernen', st_active: 'Aktiv', st_past_due: 'Zahlung überfällig', st_canceled: 'Gekündigt', st_blocked: 'Gesperrt', on: 'Ein', off: 'Aus', twoOn: 'Die Zwei-Schritt-Anmeldung ist ein.', twoHas: 'Die Zwei-Schritt-Anmeldung ist schon ein. Kein Wiederherstellungscode? Schalten Sie sie aus und wieder ein.', twoOff: 'Die Zwei-Schritt-Anmeldung ist aus.', needCode: 'Geben Sie zum Fortfahren Ihren Code ein.', wrongCode: 'Dieser Code ist falsch.', wrongRec: 'Dieser Wiederherstellungscode ist falsch.', codeUsed: 'Dieser Code wurde schon verwendet; warten Sie auf den nächsten.', codeExpired: 'Das hat zu lange gedauert; bitte beginnen Sie neu.', recAgain: 'Geben Sie einen Code aus Ihrer App ein. Klappt es mit dem neuen Eintrag, schalten Sie die Zwei-Schritt-Anmeldung aus und wieder ein, um einen neuen Wiederherstellungscode zu erhalten. Falls nicht, nutzen Sie Ihren Wiederherstellungscode erneut.', locked: 'Zu viele falsche Codes; versuchen Sie es nach {t} Uhr erneut.', unavail: 'Der Dienst ist nicht verfügbar; versuchen Sie es in ein paar Minuten erneut.', codeCopyFail: 'Kopieren fehlgeschlagen; markieren Sie den Text und kopieren Sie ihn von Hand.' },
    tr: { offline: 'Çevrimdışısınız. Bağlantınızı kontrol edip yeniden deneyin.', newNet: 'Farklı bir ağdasınız. Lütfen yeniden giriş yapın.', passSet: 'Şifre değişti. Yenisini burada ve uygulamada kullanın.', linkOld: 'Bu bağlantının süresi dolmuş ya da daha önce kullanılmış. Giriş yapın veya yenisini isteyin.', waitSend: 'Yeniden gönder: {s} sn', delOrder: 'Ödenmiş bir sipariş hâlâ açık. Destekle iletişime geçin.', wayPass: 'E-posta ve şifre', forPlan: '{p} planını almak için hesap oluşturun veya giriş yapın.', passSent: 'Yeni şifre belirlemeniz için bir bağlantı gönderdik.', signAgain: 'Yeniden giriş yapın, sonra hesabınızı silin.', deleted: 'Hesabınız silindi.', delPlan: 'Planınız hâlâ yenileniyor. Önce “Fatura” bölümünden iptal edin.', badEmail: 'Bu e-posta adresi yanlış görünüyor.', needPass: 'Şifrenizi girin.', weakPass: 'En az 8 karakter kullanın.', invalidCreds: 'E-posta veya şifre yanlış. Uygulamadan mı katıldınız? “Şifrenizi mi unuttunuz?” seçeneğini kullanın.', exists: 'Bu e-posta için zaten bir hesap var. Giriş yapın.', tooMany: 'Çok fazla deneme yapıldı. Daha sonra tekrar deneyin.', disabled: 'Bu hesap devre dışı. Destekle iletişime geçin.', fail: 'Bir sorun oluştu. Lütfen tekrar deneyin.', loading: 'Yükleniyor…', signedOut: 'Oturumunuz kapatıldı.', sessionEnded: 'Oturumunuz sona erdi. Yeniden giriş yapın.', sentVerify: 'Size bir doğrulama bağlantısı gönderdik.', notYet: 'E-postanız henüz doğrulanmadı. Gönderdiğimiz bağlantıyı açın, sonra tekrar deneyin.', resetSent: 'Bu adrese ait bir hesap varsa, yeni şifre belirlemeniz için bir bağlantı gönderdik.', trialUsed: 'Bu hesapta ücretsiz deneme zaten kullanıldı.', trialDone: 'Ücretsiz anahtarınız hazır.', copied: 'Kopyalandı.', copyFail: 'Kopyalanamadı. Anahtarı seçip elle kopyalayın.', hi: 'Merhaba, {n}', left: '{n} kaldı · {p} kullanıldı', capToday: 'Bugünkü istekler', capTrial: 'Kullanılan ücretsiz istekler', trialLine: 'Sınır {limit}', todayLine: 'Sınır {limit}\nSıfırlanma: {teh}\u00a0Tahran · {ber}\u00a0Berlin', totalLine: '{d} tarihinden beri {n} istek', keyEnding: 'Son karakterler: {h}', keyCreated: 'Anahtar {d} tarihinde oluşturuldu. Son karakterleri kaydedilmedi.', keyNone: 'Bu anahtarın son karakterleri kaydedilmedi.', renewsOn: 'Yenilenme: {d}', endsOn: 'Bitiş: {d}', ipFull: 'En fazla 10 adres ekleyebilirsiniz.', ipBad: 'Bir IP adresi veya küçük bir aralık girin: en fazla /24, IPv6 için en fazla /48.', ipSaved: 'Adresler kaydedildi.', ipMine: 'Mevcut adresiniz: {ip}.', linkOk: 'Anahtar bağlandı.', linkUsed: 'Bu anahtar zaten bir hesaba bağlı.', linkFail: 'Bu anahtar bağlanamadı. Kontrol edip tekrar deneyin.', linkMail: 'Bu anahtar buradan bağlanamaz. Satın alırken kullandığınız e-posta ile giriş yapın veya destekle iletişime geçin.', billFail: 'Faturalandırma şu anda kullanılamıyor. Daha sonra tekrar deneyin.', tier_starter: 'Starter', tier_pro: 'Pro', tier_business: 'Business', tier_trial: 'Ücretsiz deneme', remove: 'Kaldır', st_active: 'Aktif', st_past_due: 'Ödeme gecikti', st_canceled: 'İptal edildi', st_blocked: 'Engellendi', on: 'Açık', off: 'Kapalı', twoOn: 'İki adımlı giriş açık.', twoHas: 'İki adımlı giriş zaten açık. Kurtarma kodunuz yok mu? Kapatıp yeniden açın.', twoOff: 'İki adımlı giriş kapalı.', needCode: 'Devam etmek için kodunuzu girin.', wrongCode: 'Bu kod yanlış.', wrongRec: 'Bu kurtarma kodu yanlış.', codeUsed: 'Bu kod zaten kullanıldı; sonrakini bekleyin.', codeExpired: 'Süre doldu; lütfen baştan başlayın.', recAgain: 'Uygulamanızdan bir kod girin. Yeni kayıt çalışırsa yeni bir kurtarma kodu almak için iki adımlı girişi kapatıp açın. Çalışmazsa kurtarma kodunuzu yeniden kullanın.', locked: 'Çok fazla yanlış kod; {t} sonrasında tekrar deneyin.', unavail: 'Hizmet şu anda kullanılamıyor; birkaç dakika sonra tekrar deneyin.', codeCopyFail: 'Kopyalanamadı; metni seçip elle kopyalayın.' }
  };
  var LOCALE = { en: 'en-GB', fa: 'fa-IR', de: 'de-DE', tr: 'tr-TR' };

  function lang() { return M[root.getAttribute('data-lang')] ? root.getAttribute('data-lang') : 'en'; }
  function t(k, a) {
    if (k === 'fail' && navigator.onLine === false) k = 'offline';
    var s = (M[lang()][k] || M.en[k] || '');
    return a ? s.replace(/\{(\w+)\}/g, function (x, n) { return a[n]; }) : s;
  }
  function num(n) { return new Intl.NumberFormat(root.getAttribute('lang') || 'en').format(n); }
  function resetAt(zone) { return new Intl.DateTimeFormat(lang() === 'en' ? 'en-US' : LOCALE[lang()], { hour: lang() === 'de' || lang() === 'tr' ? '2-digit' : 'numeric', minute: '2-digit', hour12: lang() === 'en', timeZone: zone }).format(new Date().setUTCHours(24, 0, 0, 0)).replace(/\s/g, '\u00a0'); }
  function day(iso) { return new Intl.DateTimeFormat(LOCALE[lang()], { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso)); }
  function $(id) { return document.getElementById(id); }
  function show(el, on) { el.hidden = !on; }
  var NOTE = { ok: 'm9 12 2 2 4-4', err: 'M12 8v4M12 16h.01' };
  function note(el, text, kind) {
    el.textContent = '';
    if (!text) return;
    if (NOTE[kind]) {
      var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('aria-hidden', 'true');
      svg.setAttribute('class', 'lu acNote ' + kind);
      ['M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0', NOTE[kind]].forEach(function (d) {
        svg.appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'path')).setAttribute('d', d);
      });
      el.appendChild(svg);
    }
    el.appendChild(document.createTextNode(text));
  }
  function say(text, kind) { var s = $('acStatus'); note(s, text, kind); s.className = 'cstatus' + (kind ? ' ' + kind : ''); if (kind === 'err') s.scrollIntoView({ block: 'center' }); }
  function err(id, text) { note($(id), text, 'err'); }
  function busy(btn, on) { btn.disabled = on || btn.classList.contains('acRest'); btn.setAttribute('aria-busy', on ? 'true' : 'false'); }
  function waits() { try { return JSON.parse(sessionStorage.getItem(MAIL_KEY) || '{}'); } catch (e) { return {}; } }
  function mailed(kind, email) {
    var w = waits();
    Object.keys(w).forEach(function (k) { if (w[k] < Date.now()) delete w[k]; });
    w[kind + ':' + email.toLowerCase()] = Date.now() + MAIL_WAIT;
    try { sessionStorage.setItem(MAIL_KEY, JSON.stringify(w)); } catch (e) { }
    rests();
  }
  function rest(btn, kind, email) {
    var left = Math.min(MAIL_WAIT, (waits()[kind + ':' + email.toLowerCase()] || 0) - Date.now());
    var on = left > 0;
    var label = btn.querySelector('.acWait');
    if (!on && !label) return false;
    btn.classList.toggle('acRest', on);
    btn.disabled = on || btn.getAttribute('aria-busy') === 'true';
    if (!on) { label.remove(); return false; }
    if (!label) { label = document.createElement('span'); label.className = 'acWait'; btn.appendChild(label); }
    label.textContent = t('waitSend', { s: num(Math.ceil(left / 1000)) });
    return true;
  }
  var resting = 0;
  function rests() {
    clearTimeout(resting);
    var s = load();
    var mine = s ? s.email : '';
    var on = [rest($('acResend'), 'verify', mine), rest($('acMPass'), 'reset', mine), rest($('acResetSend'), 'reset', $('acResetEmail').value.trim())];
    if (on.indexOf(true) >= 0) resting = setTimeout(rests, 1000);
  }
  var STATES = ['acSoon', 'acOut', 'acDone', 'acVerify', 'acFree', 'acDash', 'acErr'];
  var shown = '';
  var gone = false;
  var uncopied = false;
  function bar(on) {
    var s = load();
    var mail = on && s ? s.email : '';
    var name = (s && s.name) || mail.split('@')[0];
    $('acName').textContent = name;
    $('acMName').textContent = name;
    $('acMail').textContent = mail;
    $('acAva').textContent = $('acMAva').textContent = $('acProfAva').textContent = Array.from(name)[0] || '';
    photo(mail ? s : null);
    show($('acMe'), !!mail);
    show($('acMPass'), !!(s && s.pw));
    show($('acBilling'), false);
    show($('acInvoices'), false);
    if (!mail) $('acMe').open = false;
  }
  var face = { uid: '', src: '' };
  function paint() {
    ['acAva', 'acMAva', 'acProfAva'].forEach(function (id) {
      var old = $(id).querySelector('img');
      if (old) old.remove();
      if (!face.src) return;
      var img = new Image();
      img.alt = '';
      img.referrerPolicy = 'no-referrer';
      img.onerror = function () { img.remove(); };
      img.src = face.src;
      $(id).appendChild(img);
    });
  }
  function photo(s) {
    if (!s) { face = { uid: '', src: '' }; return; }
    if (face.uid === s.localId) return paint();
    var mine = face = { uid: s.localId, src: '' };
    var google = /^https:\/\/lh3\.googleusercontent\.com\//.test(s.photo || '') ? s.photo : '';
    var use = function (src) { if (face === mine) { mine.src = src; paint(); } };
    fresh(false).then(function (n) {
      return request(PROFILE + encodeURIComponent(n.localId) + '/profile/avatar', { method: 'GET', headers: { authorization: 'Bearer ' + n.idToken } });
    }).then(function (x) {
      var jpeg = x.s === 200 && x.j.fields && x.j.fields.jpeg && x.j.fields.jpeg.bytesValue;
      use(jpeg ? 'data:image/jpeg;base64,' + jpeg : google);
    }).catch(function () { use(google); });
  }
  function route(name) {
    var out = name === 'acOut' || name === 'acSoon' || name === 'acDone';
    var to = window.location.pathname.replace(/\/(account|login)$/, out ? '/login' : '/account');
    if (to !== window.location.pathname) window.history.replaceState(null, '', to + window.location.search + window.location.hash);
  }
  function state(name) {
    route(name);
    show($('acPaid'), false);
    show($('acPlans'), false);
    if (name !== 'acDash') { $('acNewConfirm').close(); $('acDays').close(); $('acApi').open = false; }
    show($('acApi'), name === 'acDash');
    if (name === 'acOut' || name === 'acSoon') { ['acOutConfirm', 'acDelConfirm', 'acProfile', 'acTwo'].forEach(function (d) { $(d).close(); }); }
    STATES.forEach(function (x) { show($(x), x === name); });
    show($('acLink'), name === 'acFree');
    $('acRoot').setAttribute('data-state', name);
    bar(name !== 'acOut' && name !== 'acSoon');
    var from = shown;
    shown = name;
    if (!from || from === name || !$('acKeyBox').hidden) return;
    var to = $(name).querySelector('h2') || $('acRetry');
    if (to.tagName === 'H2') to.setAttribute('tabindex', '-1');
    to.focus({ preventScroll: true });
  }
  function panel(name) { ['acIn', 'acUp', 'acReset', 'acSet'].forEach(function (s) { show($(s), s === name); }); }

  function save(s) { if (gone) return; try { localStorage.setItem(SESSION_KEY, JSON.stringify(s)); } catch (e) { } }
  function load() {
    var s = null;
    try { s = JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'); } catch (e) { }
    if (s && Date.now() - s.expiresAt > IDLE) { clear(); return null; }
    return s;
  }
  function clear() { try { [SESSION_KEY, NET_KEY].forEach(function (k) { localStorage.removeItem(k); }); sessionStorage.removeItem(MAIL_KEY); } catch (e) { } }
  function network(ip) {
    if (ip.indexOf(':') < 0) return ip;
    var ends = ip.split('::').map(function (x) { return x ? x.split(':') : []; });
    while (ends.length > 1 && ends[0].length + ends[1].length < 8) ends[0].push('0');
    return ends[0].concat(ends[1] || []).slice(0, 4).join(':');
  }
  function moved(ip) {
    if (!ip) return false;
    var net = network(ip);
    var kind = net === ip ? 'v4' : 'v6';
    try {
      var nets = JSON.parse(localStorage.getItem(NET_KEY) || '{}');
      if (nets[kind] && nets[kind] !== net && !sessionStorage.getItem(HERE_KEY)) return true;
      nets[kind] = net;
      localStorage.setItem(NET_KEY, JSON.stringify(nets));
      sessionStorage.setItem(HERE_KEY, '1');
    } catch (e) { }
    return false;
  }
  function owner(raw) { try { return JSON.parse(raw).localId; } catch (e) { return ''; } }
  window.addEventListener('storage', function (e) { if (e.key === SESSION_KEY && owner(e.oldValue) !== owner(e.newValue)) window.location.reload(); else if (e.key === SESSION_KEY && gate && !recovering && !working && proof() !== gate.used) closeTwo(); });

  function request(url, o) {
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
    o.signal = ctl ? ctl.signal : undefined;
    o.credentials = 'omit';
    o.referrerPolicy = url.indexOf(API) === 0 ? 'no-referrer' : 'strict-origin';
    return fetch(url, o).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (j) { return { s: r.status, j: j || {} }; });
    }).then(function (x) { clearTimeout(timer); return x; }, function (e) { clearTimeout(timer); throw e; });
  }
  function firebase(path, body) {
    return request(IDT + path, { method: 'POST', headers: { 'content-type': 'application/json', 'X-Goog-Api-Key': firebaseKey }, body: JSON.stringify(body) }).then(function (x) {
      if (x.s !== 200) throw new Error(String((x.j.error && x.j.error.message) || 'FAILED').split(' :')[0].trim());
      return x.j;
    });
  }
  function sendMail(kind, email, idToken) {
    var plain = kind === 'verify' ? { requestType: 'VERIFY_EMAIL', idToken: idToken } : { requestType: 'PASSWORD_RESET', email: email };
    return request(MAIL + kind, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(kind === 'verify' ? { idToken: idToken } : { email: email }) }).then(function (x) { return x.s; }, function () { return 0; }).then(function (s) {
      if (s === 429) throw new Error('TOO_MANY_ATTEMPTS_TRY_LATER');
      return s === 200 ? null : firebase('sendOobCode', plain);
    }).then(function () { mailed(kind, email); });
  }
  function keep(j, email, pw, proof) {
    var s = { idToken: j.idToken, refreshToken: j.refreshToken, expiresAt: Date.now() + Number(j.expiresIn) * 1000, email: email || j.email, name: j.displayName || '', photo: j.photoUrl || '', localId: j.localId, pw: !!pw };
    if (proof) s.proof = proof;
    save(s);
    return s;
  }

  function enter(j, email, pw) { try { localStorage.removeItem(NET_KEY); } catch (e) { } return keep(j, email, pw); }

  function arrive() {
    if (!load()) return loadAccount();
    window.location.replace(window.location.pathname.replace(/\/login$/, '/account'));
    return new Promise(function () { });
  }

  var pending = null;
  function refresh(s) {
    return request(STS, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded', 'X-Goog-Api-Key': firebaseKey }, body: 'grant_type=refresh_token&refresh_token=' + encodeURIComponent(s.refreshToken) }).then(function (x) {
      if (x.s === 400) { clear(); throw new Error('signed_out'); }
      if (x.s !== 200) throw new Error('refresh_failed');
      return keep({ idToken: x.j.id_token, refreshToken: x.j.refresh_token, expiresIn: x.j.expires_in, localId: x.j.user_id, displayName: s.name, photoUrl: s.photo }, s.email, s.pw, (load() || s).proof);
    });
  }
  function fresh(force) {
    var s = load();
    if (!s) return Promise.reject(new Error('signed_out'));
    if (!force && s.expiresAt - 60000 > Date.now()) return Promise.resolve(s);
    if (!pending) pending = refresh(s).then(function (n) { pending = null; return n; }, function (e) { pending = null; throw e; });
    return pending;
  }
  function send(s, path, method, body) {
    var o = { method: method, headers: { authorization: 'Bearer ' + s.idToken } };
    if (s.proof) o.headers['x-gheymat-proof'] = s.proof;
    if (body !== undefined) { o.headers['content-type'] = 'application/json'; o.body = JSON.stringify(body); }
    return request(API + path, o);
  }
  function proof() { return (load() || {}).proof; }
  function prove(value) {
    var s = load();
    if (!s) return;
    if (value) { s.proof = value; localStorage.removeItem(NET_KEY); } else delete s.proof;
    save(s);
  }
  function worker(path, method, body) {
    var used = proof();
    return call(path, method, body).then(function (x) {
      if (x.s !== 403 || x.j.error !== 'code_needed') return x;
      return (!load() || proof() !== used ? Promise.resolve() : askCode()).then(function () { return call(path, method, body); }).then(function (again) {
        if (again.s === 403 && again.j.error === 'code_needed') throw new Error('code_needed');
        return again;
      });
    });
  }
  function call(path, method, body) {
    return fresh(false).then(function (s) { return send(s, path, method, body); }).then(function (x) {
      return x.s === 401 ? fresh(true).then(function (s) { return send(s, path, method, body); }) : x;
    });
  }

  var twoStep = null;
  var gate = null;
  var working = false;
  var recovering = false;
  var unsaved = false;
  var otp = '';
  function digits(v) { return v.replace(/[۰-۹٠-٩]/g, function (c) { return c.charCodeAt(0) & 15; }); }
  function totp(v) { return digits(v).replace(/\D/g, ''); }
  function recoveryCode(v) { return digits(v).toUpperCase().replace(/İ/g, 'I').replace(/[^A-Z0-9]/g, ''); }
  function grouped(v) { return (v.replace(/[\s-]/g, '').match(/.{1,4}/g) || []); }
  function wipe() {
    otp = '';
    ['acTwoQr', 'acTwoKey', 'acTwoRec', 'acTwoKeyNote', 'acTwoRecNote'].forEach(function (x) { $(x).textContent = ''; });
    show($('acTwoQr'), false);
    $('acTwoLink').removeAttribute('href');
    $('acTwo').querySelectorAll('form').forEach(function (f) { f.reset(); });
    $('acTwo').querySelectorAll('.cerr').forEach(function (x) { x.textContent = ''; });
  }
  function step(name) {
    var box = $('acTwo');
    var on = box.querySelector('[data-step="' + name + '"]');
    box.querySelectorAll('[data-step]').forEach(function (x) { show(x, x === on); });
    box.querySelectorAll('.cerr').forEach(function (x) { x.textContent = ''; });
    box.setAttribute('aria-labelledby', 'acTwo-' + name);
    if (!box.open) box.showModal();
    (on.querySelector('input') || on.querySelector('button')).focus({ preventScroll: true });
    box.scrollTop = 0;
  }
  function complain(text) {
    var on = $('acTwo').querySelector('[data-step]:not([hidden])');
    var field = on.querySelector('input');
    note(on.querySelector('.cerr'), text, 'err');
    (field || on.querySelector('button')).focus();
  }
  function askCode() {
    if (!gate) {
      gate = { used: proof() };
      gate.done = new Promise(function (yes, no) { gate.yes = yes; gate.no = no; });
      recovering = false;
      say('');
      step('code');
    }
    return gate.done;
  }
  function settle(error) {
    var g = gate;
    gate = null;
    if (!g) return;
    if (error) g.no(new Error(error)); else g.yes();
  }
  function closeTwo() { $('acTwo').close(); settle(); }
  function twoWorking(btn, on) {
    working = on;
    busy(btn, on);
    $('acTwo').querySelectorAll('.acTwoNo, #acTwoOut, #acTwoBack, #acTwoLost').forEach(function (b) { b.disabled = on; });
  }
  function twoCall(btn, path, body, done) {
    if (working) return;
    twoWorking(btn, true);
    $('acTwo').querySelectorAll('.cerr').forEach(function (x) { x.textContent = ''; });
    call('/v1/account/2fa/' + path, 'POST', body).then(function (x) {
      twoWorking(btn, false);
      var e = x.j.error;
      if (x.s === 200) return done(x.j);
      if (x.s === 401) return signedOut('sessionEnded');
      if (e === 'already_on') { twoStep = true; closeTwo(); return say(t('twoHas'), 'ok'); }
      if (e === 'not_on') {
        twoStep = false;
        prove('');
        if (!gate) say(t('twoOff'), 'ok');
        return closeTwo();
      }
      if (e === 'not_found' || e === 'no_key') { twoStep = null; closeTwo(); return say(t('fail'), 'err'); }
      if (e === 'expired') { var again = recovering; step(again ? 'code' : 'start'); recovering = false; wipe(); if (again) return complain(t('recAgain')); }
      if (e === 'locked' && x.j.until) return complain(t('locked', { t: new Intl.DateTimeFormat(LOCALE[lang()], { hour: '2-digit', minute: '2-digit' }).format(x.j.until) }));
      complain(t({ wrong_code: path === 'recover' ? 'wrongRec' : 'wrongCode', code_used: 'codeUsed', expired: 'codeExpired', locked: 'tooMany', too_many_requests: 'tooMany', data_unavailable: 'unavail' }[e] || 'fail'));
    }).catch(function (e) {
      twoWorking(btn, false);
      if (e.message === 'signed_out') return signedOut('sessionEnded');
      complain(t('fail'));
    });
  }
  function drawQr() {
    var svg = '';
    try { svg = otp && window.gheymatQr ? window.gheymatQr(otp) || '' : ''; } catch (e) { }
    $('acTwoQr').innerHTML = svg;
    show($('acTwoQr'), !!svg);
  }
  function enrol(j) {
    wipe();
    otp = String(j.uri || '');
    $('acTwoKey').textContent = grouped(String(j.secret || '')).join(' ');
    if (otp.indexOf('otpauth://totp/') === 0) $('acTwoLink').href = otp;
    step('app');
    if (window.gheymatQr) return drawQr();
    var s = document.createElement('script');
    s.src = '/qr.js?v=1';
    s.onload = drawQr;
    s.onerror = function () { s.remove(); };
    document.head.appendChild(s);
  }
  function copyText(text, id) {
    var out = $(id);
    if (!navigator.clipboard) return note(out, t('codeCopyFail'), 'err');
    navigator.clipboard.writeText(text).then(function () { note(out, t('copied'), 'ok'); }, function () { note(out, t('codeCopyFail'), 'err'); });
  }
  function onSubmit(form, field, path, key, clean, shape, done) {
    $(form).addEventListener('submit', function (e) {
      e.preventDefault();
      var body = {};
      if (field) {
        body[key] = clean($(field).value);
        if (path === 'confirm') body.secret = $('acTwoKey').textContent.replace(/ /g, '');
        if (!shape.test(body[key])) return complain(t(path === 'recover' ? 'wrongRec' : 'wrongCode'));
      }
      twoCall(e.target.querySelector('[type="submit"]'), path, body, done);
    });
  }
  var SIX = /^\d{6}$/;
  onSubmit('acTwoStart', '', 'start', '', null, null, function () { step('mail'); });
  onSubmit('acTwoMailForm', 'acTwoMail', 'key', 'mail', totp, SIX, enrol);
  onSubmit('acTwoAppForm', 'acTwoApp', 'confirm', 'code', totp, SIX, function (j) {
    prove(j.proof);
    twoStep = true;
    unsaved = true;
    wipe();
    $('acTwoRec').textContent = grouped(String(j.recovery || '')).join('-');
    step('saved');
  });
  onSubmit('acTwoCodeForm', 'acTwoCode', 'check', 'code', totp, SIX, function (j) { prove(j.proof); closeTwo(); });
  onSubmit('acTwoRecForm', 'acTwoRecIn', 'recover', 'recovery', recoveryCode, /^[A-Z2-7]{16}$/, function (j) { recovering = true; enrol(j); });
  onSubmit('acTwoOffForm', 'acTwoOffCode', 'off', 'code', totp, SIX, function () {
    prove('');
    twoStep = false;
    closeTwo();
    say(t('twoOff'), 'ok');
  });
  $('acTwoRow').addEventListener('click', function () {
    $('acProfile').close();
    recovering = false;
    step(twoStep ? 'off' : 'start');
  });
  $('acTwoLost').addEventListener('click', function () { step('recover'); });
  $('acTwoBack').addEventListener('click', function () { step('code'); });
  $('acTwoOut').addEventListener('click', function () { if (uncopied) askOut(); else leave(); });
  $('acTwoKeyCopy').addEventListener('click', function () { copyText($('acTwoKey').textContent.replace(/ /g, ''), 'acTwoKeyNote'); });
  $('acTwoRecCopy').addEventListener('click', function () { copyText($('acTwoRec').textContent, 'acTwoRecNote'); });
  $('acTwoSaved').addEventListener('click', function () {
    unsaved = false;
    wipe();
    if (!recovering) { closeTwo(); return say(t('twoOn'), 'ok'); }
    settle();
    if ((load() || {}).pw) step('advice'); else $('acTwo').close();
  });
  $('acTwoPass').addEventListener('click', function () { $('acTwo').close(); $('acMPass').click(); });
  $('acTwo').querySelectorAll('.acTwoNo').forEach(function (b) { b.addEventListener('click', function () { if (!gate) return closeTwo(); recovering = false; wipe(); step('code'); }); });
  $('acTwo').addEventListener('cancel', function (e) { if (working || gate || unsaved) e.preventDefault(); });
  $('acTwo').addEventListener('close', function () {
    if (this.open) return;
    if (unsaved) return this.showModal();
    wipe();
    settle('code_needed');
    if (document.activeElement === document.body || this.contains(document.activeElement)) $('acMe').querySelector('summary').focus();
  });

  function hideKey() { uncopied = false; $('acKey').textContent = ''; $('acCurl').textContent = ''; show($('acKeyBox'), false); }
  function signedOut(msg) {
    clear();
    unsaved = false;
    twoStep = null;
    wipe();
    settle('signed_out');
    hideKey();
    ['acInForm', 'acUpForm', 'acResetForm', 'acLinkForm', 'acIpForm'].forEach(function (f) { $(f).reset(); });
    ['acInErr', 'acUpErr', 'acResetErr', 'acLinkErr', 'acIpErr'].forEach(function (x) { err(x, ''); });
    $('acIpStatus').textContent = '';
    panel('acIn');
    state('acOut');
    say(t(msg || 'signedOut'), msg === 'deleted' ? 'ok' : '');
  }
  function wanted() { try { var p = sessionStorage.getItem(PLAN_KEY); return p === 'starter' || p === 'pro' ? p : ''; } catch (e) { return ''; } }
  function forget() { try { sessionStorage.removeItem(PLAN_KEY); } catch (e) { } }
  function leave() { gone = true; uncopied = false; unsaved = false; forget(); clear(); window.location.replace(window.location.pathname); }
  function failed(e) {
    if (e && e.message === 'signed_out') return signedOut('sessionEnded');
    say(t(e && e.message === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? 'tooMany' : e && e.message === 'code_needed' ? 'needCode' : 'fail'), 'err');
  }

  function canBuy(a) { return !a.blocked && !a.paidOrder && !(a.plan && a.plan.tier !== 'trial' && a.plan.status !== 'canceled'); }
  var renewing = false;
  function loadAccount() {
    say(t('loading'));
    return worker('/v1/account', 'GET').then(function (x) {
      if (x.s === 200) {
        renewing = false;
        if (moved(x.j.yourIp || '')) { signedOut('newNet'); return 401; }
        var plan = wanted();
        var open = canBuy(x.j);
        forget();
        say('');
        if (x.j.key) renderDash(x.j); else renderFree(x.j);
        show($('acPlans'), open);
        if (plan && open) $('acPlans').querySelector('.pick[data-tier="' + plan + '"]').click();
        return x.s;
      }
      if (x.s === 403 && x.j.error === 'email_not_verified') { renderVerify(); return x.s; }
      if (x.s === 404) { clear(); say(''); state('acSoon'); return x.s; }
      if (x.s === 401) { signedOut('sessionEnded'); return x.s; }
      say(t(x.s === 429 ? 'tooMany' : x.s === 503 ? 'unavail' : 'fail'), 'err');
      state('acErr');
      return x.s;
    }).catch(function (e) {
      if (e.message === 'signed_out') { signedOut('sessionEnded'); return 401; }
      say(t(e.message === 'code_needed' ? 'needCode' : 'fail'), 'err');
      state('acErr');
      return 0;
    });
  }

  function renderVerify() {
    var s = load();
    $('acVerEmail').textContent = s ? s.email : '';
    state('acVerify');
    rests();
    say('');
  }

  function renderFree(a) {
    if ('twoStep' in a) twoStep = a.twoStep;
    state('acFree');
    if (a.blocked) {
      ['acPaid', 'acFree', 'acLink', 'acTrial', 'acFreeLead'].forEach(function (x) { show($(x), false); });
      return say(t('disabled'), 'err');
    }
    show($('acPaid'), !!a.paidOrder);
    show($('acFree'), !a.paidOrder);
    if (a.paidOrder) { show($('acLink'), false); $('acPaidKey').focus({ preventScroll: true }); }
    if (a.paidOrder) return say('');
    show($('acTrial'), a.trial && a.trial.available);
    show($('acFreeLead'), a.trial && a.trial.available);
    say(a.trial && a.trial.available ? '' : t('trialUsed'));
  }

  var chart = { days: [], total: '', at: -1 };
  function dayText(d) { return num(d.count) + ' · ' + day(d.day); }
  function pick(i) {
    var bars = $('acBars');
    var last = chart.days.length - 1;
    chart.at = i < 0 ? -1 : Math.min(i, last);
    var shown = chart.at < 0 ? last : chart.at;
    Array.prototype.forEach.call(bars.children, function (c, k) { c.classList.toggle('on', k === shown); });
    var line = $('acTotal');
    line.textContent = chart.at < 0 ? chart.total : ' · ' + day(chart.days[shown].day);
    if (chart.at >= 0) {
      var n = document.createElement('b');
      n.textContent = num(chart.days[shown].count);
      line.prepend(n);
    }
    if (last < 0) return;
    bars.setAttribute('aria-valuemax', last + 1);
    bars.setAttribute('aria-valuenow', shown + 1);
    bars.setAttribute('aria-valuetext', dayText(chart.days[shown]));
  }
  function pickAt(e) {
    var box = $('acBars').getBoundingClientRect();
    var end = $('acBars').lastElementChild.getBoundingClientRect().right;
    pick(Math.max(0, Math.floor((e.clientX - box.left) / (end - box.left) * chart.days.length)));
  }
  function monthOf(list) {
    var days = list.length ? list.slice() : [{ day: new Date().toISOString().slice(0, 10), count: 0 }];
    while (days.length < 30) days.unshift({ day: new Date(Date.parse(days[0].day) - 864e5).toISOString().slice(0, 10), count: 0 });
    return days;
  }
  function level(share) { return share >= 1 ? 'full' : share >= 0.8 ? 'near' : ''; }
  var counting = '';
  function enterDash(bar) {
    var to = bar.value;
    $('acUsed').textContent = num(to);
    if (document.hidden || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    $('acRoot').classList.add('acFirst');
    setTimeout(function () { $('acRoot').classList.remove('acFirst'); }, 1600);
    var from = 0;
    var step = function (now) {
      from = from || now;
      var share = Math.min(1, (now - from) / 700);
      var at = to * (1 - Math.pow(1 - share, 3));
      if (counting !== 'on') return;
      bar.value = share < 1 ? at : to;
      $('acUsed').textContent = num(share < 1 ? Math.round(at) : to);
      if (share < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function toPlans(e) {
    e.preventDefault();
    $('acPlansT').focus({ preventScroll: true });
    $('acPlans').scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  function renderDash(a) {
    if ('twoStep' in a) twoStep = a.twoStep;
    state('acDash');
    var p = a.plan || {};
    var trial = p.tier === 'trial';
    renewing = !!a.canManageBilling && !trial && p.status !== 'canceled' && !p.endsAt;
    var when = p.status === 'past_due' ? '' : p.renewsAt ? t('renewsOn', { d: day(p.renewsAt) }) : p.endsAt ? t('endsOn', { d: day(p.endsAt) }) : '';
    $('acPlan').textContent = t('tier_' + p.tier) || p.tier || '';
    $('acPlanMeta').textContent = when;
    $('acPlanSt').textContent = t('st_' + p.status) || p.status || '';
    $('acPlanSt').className = 'acPill ' + ({ active: 'up', past_due: 'down', blocked: 'down' }[p.status] || '');
    $('acDash').classList.toggle('acGold', p.tier === 'pro' || p.tier === 'business');
    var u = a.usage || {};
    var bar = $('acProgress');
    if (trial) {
      bar.max = a.trial.limit;
      bar.value = a.trial.used;
      $('acToday').textContent = t('trialLine', { limit: num(a.trial.limit) });
      show($('acResetLine'), false);
    } else {
      bar.max = u.limit || 1;
      bar.value = u.today || 0;
      var lines = t('todayLine', { limit: num(u.limit || 0), teh: resetAt('Asia/Tehran'), ber: resetAt('Europe/Berlin') }).split('\n');
      $('acToday').textContent = lines[0];
      $('acResetAt').textContent = lines[1];
      show($('acResetLine'), true);
    }
    bar.className = level(bar.value / bar.max);
    show($('acPaid'), !a.blocked && !!a.paidOrder);
    $('acCap').textContent = t(trial ? 'capTrial' : 'capToday');
    if (!counting) { counting = 'on'; enterDash(bar); } else { counting = 'done'; $('acUsed').textContent = num(bar.value); }
    $('acLeft').textContent = t('left', { n: num(bar.max - bar.value), p: new Intl.NumberFormat(root.getAttribute('lang') || 'en', { style: 'percent' }).format(bar.value / bar.max) });
    $('acHi').textContent = t('hi', { n: $('acName').textContent.split(' ')[0] });
    show($('acHi'), !!(load() || {}).name);
    var counts = (u.days || []).map(function (d) { return d.count; });
    var sum = function (list) { return list.reduce(function (n, c) { return n + c; }, 0); };
    $('acWeek').textContent = num(sum(counts.slice(-7)));
    $('acAvg').textContent = num(Math.round(sum(counts) / (counts.length || 1)));
    $('acMax').textContent = num(Math.max.apply(null, [0].concat(counts)));
    var days = monthOf(u.days || []);
    $('acFrom').textContent = new Intl.DateTimeFormat(LOCALE[lang()], { day: 'numeric', month: 'short', timeZone: 'UTC' }).format(new Date(days[0].day));
    var top = Math.max.apply(null, [1].concat(days.map(function (d) { return d.count; })));
    var bars = $('acBars');
    var table = $('acTable');
    bars.textContent = '';
    table.textContent = '';
    days.forEach(function (d, i) {
      var col = document.createElement('span');
      var b = document.createElement('span');
      b.className = 'bar ' + (trial ? '' : level(d.count / (u.limit || Infinity)));
      b.style.height = (d.count / top * 100) + '%';
      b.style.setProperty('--i', i);
      col.appendChild(b);
      bars.appendChild(col);
      var tr = document.createElement('tr');
      var th = document.createElement('th');
      th.scope = 'row';
      th.textContent = day(d.day);
      var td = document.createElement('td');
      td.textContent = num(d.count);
      tr.appendChild(th);
      tr.appendChild(td);
      table.insertBefore(tr, table.firstChild);
    });
    chart.days = days;
    chart.total = u.since ? t('totalLine', { n: num(u.total || 0), d: day(u.since) }) : '';
    pick(-1);
    $('acApiHint').textContent = $('acKeyHint').textContent = a.key.hint ? t('keyEnding', { h: '\u2066' + a.key.hint + '\u2069' }) : a.key.created ? t('keyCreated', { d: day(a.key.created) }) : t('keyNone');
    renderIps(a.ips || []);
    ipState.yours = a.yourIp || '';
    show($('acBilling'), !!a.canManageBilling);
    show($('acLate'), p.status === 'past_due' && !!a.canManageBilling);
    show($('acPlanHelp'), !a.blocked && !!p.tier && !trial && p.status !== 'canceled');
    show($('acInvoices'), !!a.canManageBilling);
    ['acUpgrade', 'acPlans'].forEach(function (x) { show($(x), canBuy(a)); });
    ['acNewSep', 'acNewKey'].forEach(function (x) { show($(x), !a.blocked && p.status !== 'canceled'); });
    show($('acLink'), trial && !a.blocked);
    show($('acTrial'), false);
    if (a.blocked) say(t('disabled'), 'err');
  }

  var ipState = { list: [], yours: '' };
  function renderIps(list) {
    ipState.list = list;
    var ul = $('acIps');
    ul.textContent = '';
    list.forEach(function (ip) {
      var li = $('acIpRow').content.firstElementChild.cloneNode(true);
      li.querySelector('.acIp').textContent = ip;
      var rm = li.querySelector('.acX');
      rm.setAttribute('aria-label', t('remove') + ' ' + ip);
      rm.disabled = ipBusy;
      rm.addEventListener('click', function () { saveIps(list.filter(function (x) { return x !== ip; }), function () { $('acIpOpen').focus(); }); });
      ul.appendChild(li);
    });
  }
  function asking(on) { busy($('acNewYes'), on); $('acNewNo').disabled = on; }
  function ipFocus() { $('acApi').open = false; $('acIpMore').open = true; $('acIpInput').scrollIntoView({ block: 'center' }); $('acIpInput').focus({ preventScroll: true }); }
  var ipBusy = false;
  function setIpBusy(on) {
    ipBusy = on;
    ['acIpAdd', 'acIpMine'].forEach(function (id) { $(id).disabled = on; });
    $('acIps').querySelectorAll('button').forEach(function (b) { b.disabled = on; });
  }
  function saveIps(list, onOk) {
    if (ipBusy) return;
    if (list.length > 10) return err('acIpErr', t('ipFull'));
    err('acIpErr', '');
    say('');
    $('acIpStatus').textContent = '';
    setIpBusy(true);
    worker('/v1/account/ips', 'PUT', { ips: list }).then(function (x) {
      if (x.s === 200) {
        renderIps(x.j.ips || []);
        note($('acIpStatus'), t('ipSaved'), 'ok');
        ipState.yours = x.j.yourIp || ipState.yours;
        if (onOk) onOk();
        return;
      }
      if (x.s === 401) return signedOut('sessionEnded');
      if (x.s === 400) return err('acIpErr', t('ipBad'));
      note($('acIpStatus'), t(x.s === 429 ? 'tooMany' : 'fail'), 'err');
    }).catch(failed).then(function () { setIpBusy(false); });
  }

  function showKey(key) {
    uncopied = true;
    $('acKey').textContent = key;
    $('acCurl').textContent = 'curl -H "Authorization: Bearer ' + key + '" ' + API + '/v1/rates';
    show($('acKeyBox'), true);
    $('acCopyStatus').textContent = '';
    $('acKeyBox').scrollIntoView({ block: 'center' });
    $('acCopy').focus({ preventScroll: true });
  }
  function keyCall(path) {
    return worker(path, 'POST').then(function (x) {
      if (x.s === 401) { signedOut('sessionEnded'); return null; }
      if (x.s === 403 && x.j.error === 'email_not_verified') { renderVerify(); return null; }
      return x;
    });
  }

  $('acInForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var email = $('acInEmail').value.trim();
    var pass = $('acInPass').value;
    var m = !email ? t('badEmail') : !pass ? t('needPass') : '';
    err('acInErr', m);
    if (m) return;
    var btn = $('acInSend');
    busy(btn, true);
    firebase('signInWithPassword', { email: email, password: pass, returnSecureToken: true }).then(function (j) {
      enter(j, email, true);
      return arrive();
    }, function (e2) {
      var c = e2.message;
      err('acInErr', c === 'INVALID_LOGIN_CREDENTIALS' || c === 'INVALID_PASSWORD' || c === 'EMAIL_NOT_FOUND' ? t('invalidCreds') : c === 'USER_DISABLED' ? t('disabled') : c === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? t('tooMany') : c === 'INVALID_EMAIL' ? t('badEmail') : t('fail'));
    }).then(function () { busy(btn, false); });
  });

  $('acUpForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var email = $('acUpEmail').value.trim();
    var pass = $('acUpPass').value;
    var m = !email ? t('badEmail') : pass.length < 8 ? t('weakPass') : '';
    err('acUpErr', m);
    if (m) return;
    var btn = $('acUpSend');
    busy(btn, true);
    firebase('signUp', { email: email, password: pass, returnSecureToken: true }).then(function (j) {
      enter(j, email, true);
      return sendMail('verify', email, j.idToken).then(arrive, function (e2) {
        $('acUpPass').value = '';
        return loadAccount().then(function (s) { if (s === 403) failed(e2); });
      });
    }, function (e2) {
      var c = e2.message;
      err('acUpErr', c === 'EMAIL_EXISTS' ? t('exists') : c === 'WEAK_PASSWORD' ? t('weakPass') : c === 'INVALID_EMAIL' ? t('badEmail') : c === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? t('tooMany') : t('fail'));
    }).then(function () { busy(btn, false); });
  });

  $('acResetForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var email = $('acResetEmail').value.trim();
    var m = !email ? t('badEmail') : '';
    err('acResetErr', m);
    if (m) return;
    var btn = $('acResetSend');
    busy(btn, true);
    sendMail('reset', email).then(function () {
      err('acResetErr', '');
      say(t('resetSent'), 'ok');
    }, function (e2) {
      var c = e2.message;
      if (c === 'INVALID_EMAIL') return err('acResetErr', t('badEmail'));
      if (c === 'EMAIL_NOT_FOUND') { mailed('reset', email); return say(t('resetSent'), 'ok'); }
      if (c === 'TOO_MANY_ATTEMPTS_TRY_LATER') return err('acResetErr', t('tooMany'));
      err('acResetErr', t('fail'));
    }).then(function () { busy(btn, false); });
  });

  $('acToReset').addEventListener('click', function () { $('acResetEmail').value = $('acInEmail').value; panel('acReset'); say(''); rests(); $('acResetEmail').focus(); });
  $('acResetEmail').addEventListener('input', rests);
  $('acResetBack').addEventListener('click', function () { panel('acIn'); say(''); $('acInEmail').focus(); });
  $('acToUp').addEventListener('click', function () { $('acUpEmail').value = $('acInEmail').value || $('acUpEmail').value; panel('acUp'); say(''); $('acUpEmail').focus(); });
  $('acToIn').addEventListener('click', function () { $('acInEmail').value = $('acUpEmail').value || $('acInEmail').value; panel('acIn'); say(''); $('acInEmail').focus(); });

  $('acResend').addEventListener('click', function () {
    var btn = $('acResend');
    busy(btn, true);
    fresh(false).then(function (s) {
      return sendMail('verify', s.email, s.idToken).then(function () { say(t('sentVerify'), 'ok'); });
    }).catch(failed).then(function () { busy(btn, false); });
  });

  $('acConfirmed').addEventListener('click', function () {
    var btn = $('acConfirmed');
    busy(btn, true);
    fresh(true).then(function () {
      return loadAccount().then(function (s) { if (s === 403) say(t('notYet'), 'err'); });
    }).catch(failed).then(function () { busy(btn, false); });
  });

  function askOut() { $('acMe').open = false; show($('acOutD'), !uncopied); show($('acOutKey'), uncopied); $('acOutConfirm').setAttribute('aria-describedby', uncopied ? 'acOutKey' : 'acOutD'); $('acOutConfirm').showModal(); }
  $('acSignOut').addEventListener('click', askOut);
  $('acErrOut').addEventListener('click', askOut);
  $('acOutYes').addEventListener('click', leave);
  $('acOutNo').addEventListener('click', function () { $('acOutConfirm').close(); });
  ['acOutConfirm', 'acDelConfirm', 'acProfile'].forEach(function (id) {
    $(id).addEventListener('close', function () { var at = document.activeElement; if (at === document.body || this.contains(at)) $('acMe').querySelector('summary').focus(); });
  });

  ['acBilling', 'acInvoices', 'acLatePay', 'acDelBill'].forEach(function (b) { $(b).addEventListener('click', billing); });
  $('acMProf').addEventListener('click', function () {
    var s = load();
    $('acMe').open = false;
    if (!s) return signedOut('sessionEnded');
    show($('acProfN'), !!s.name);
    $('acProfName').textContent = s.name;
    $('acProfMail').textContent = s.email;
    $('acProfWay').textContent = s.pw ? t('wayPass') : 'Google';
    rests();
    show($('acTwoRow'), twoStep === true || twoStep === false);
    $('acTwoState').textContent = t(twoStep ? 'on' : 'off');
    $('acTwoState').className = 'acPill' + (twoStep ? ' up' : '');
    $('acProfile').showModal();
  });
  $('acProfClose').addEventListener('click', function () { $('acProfile').close(); });
  $('acMPass').addEventListener('click', function () {
    var s = load();
    $('acProfile').close();
    if (!s) return signedOut('sessionEnded');
    busy($('acMPass'), true);
    say(t('loading'));
    sendMail('reset', s.email).then(function () { say(t('passSent'), 'ok'); }, function (e) {
      say(t(e.message === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? 'tooMany' : 'fail'), 'err');
    }).then(function () { busy($('acMPass'), false); });
  });

  function deleting(on) { busy($('acDelYes'), on); $('acDelNo').disabled = on; }
  function dropDoc(s, path) {
    return request(PROFILE + encodeURIComponent(s.localId) + path, { method: 'DELETE', headers: { authorization: 'Bearer ' + s.idToken } }).then(function (x) {
      if (x.s !== 200 && x.s !== 404) throw new Error('profile_failed');
    });
  }
  function eraseLogin() {
    return fresh(false).then(function (s) {
      return Promise.all([dropDoc(s, '/profile/avatar'), dropDoc(s, '')]).then(function () { return firebase('delete', { idToken: s.idToken }); });
    }).then(function () { return 'deleted'; }, function (e) {
      if (e.message === 'USER_NOT_FOUND') return 'deleted';
      if (e.message === 'CREDENTIAL_TOO_OLD_LOGIN_AGAIN' || e.message === 'TOKEN_EXPIRED' || e.message === 'INVALID_ID_TOKEN') return 'signAgain';
      throw e;
    });
  }
  $('acDelete').addEventListener('click', function () {
    $('acProfile').close();
    err('acDelErr', '');
    show($('acDelD'), !renewing);
    show($('acDelYes'), !renewing);
    show($('acDelPlan'), renewing);
    show($('acDelBill'), renewing);
    $('acDelConfirm').setAttribute('aria-describedby', renewing ? 'acDelPlan' : 'acDelD');
    $('acDelConfirm').showModal();
  });
  $('acDelNo').addEventListener('click', function () { $('acDelConfirm').close(); });
  $('acDelConfirm').addEventListener('cancel', function (e) { if ($('acDelYes').disabled) e.preventDefault(); });
  $('acDelYes').addEventListener('click', function () {
    deleting(true);
    err('acDelErr', '');
    worker('/v1/account', 'DELETE').then(function (x) {
      if (x.s === 200) return eraseLogin();
      if (x.s === 403 && x.j.error === 'recent_sign_in_required') return 'signAgain';
      if (x.s === 401) return 'sessionEnded';
      err('acDelErr', t(x.s === 409 ? (x.j.error === 'order_open' ? 'delOrder' : 'delPlan') : x.s === 429 ? 'tooMany' : 'fail'));
      return '';
    }).then(function (msg) {
      deleting(false);
      if (msg) { forget(); signedOut(msg); }
    }, function (e) {
      deleting(false);
      if (e.message === 'signed_out') return signedOut('sessionEnded');
      err('acDelErr', t(e.message === 'code_needed' ? 'needCode' : 'fail'));
    });
  });
  $('acRetry').addEventListener('click', function () { loadAccount(); });

  $('acTrial').addEventListener('click', function () {
    var btn = $('acTrial');
    busy(btn, true);
    keyCall('/v1/account/trial').then(function (x) {
      busy(btn, false);
      if (!x) return;
      if (x.s === 201) {
        showKey(x.j.key);
        return loadAccount().then(function (s) { if (s === 200) say(t('trialDone'), 'ok'); });
      }
      if (x.s === 409 && x.j.error === 'already_linked') return loadAccount();
      if (x.s === 409) return say(t('trialUsed'), 'err');
      say(t(x.s === 429 ? 'tooMany' : 'fail'), 'err');
    }).catch(function (e) { busy(btn, false); failed(e); });
  });

  function theme() { $('acMTheme').setAttribute('aria-checked', $('themeBtn').getAttribute('aria-pressed')); }
  theme();
  $('acMe').addEventListener('toggle', theme);
  $('acMTheme').addEventListener('click', function () { $('themeBtn').click(); theme(); });
  function atApi() { $('acApi').querySelector('summary').focus(); }
  ['acUpgrade', 'acSeePlans'].forEach(function (id) { $(id).addEventListener('click', toPlans); });
  $('acAll').addEventListener('click', function () { $('acDays').showModal(); });
  $('acDaysNo').addEventListener('click', function () { $('acDays').close(); });
  $('acNewKey').addEventListener('click', function () { $('acApi').open = false; $('acNewConfirm').showModal(); });
  $('acNewNo').addEventListener('click', function () { $('acNewConfirm').close(); atApi(); });
  $('acNewConfirm').addEventListener('cancel', function (e) { if ($('acNewYes').disabled) e.preventDefault(); });
  $('acNewYes').addEventListener('click', function () {
    asking(true);
    keyCall('/v1/account/key').then(function (x) {
      asking(false);
      $('acNewConfirm').close();
      if (!x) return;
      if (x.s !== 200) { atApi(); return say(t(x.s === 429 ? 'tooMany' : 'fail'), 'err'); }
      showKey(x.j.key);
      return loadAccount();
    }).catch(function (e) { asking(false); $('acNewConfirm').close(); failed(e); });
  });

  $('acPaidKey').addEventListener('click', function () {
    var btn = $('acPaidKey');
    busy(btn, true);
    keyCall('/v1/account/key').then(function (x) {
      busy(btn, false);
      if (!x) return;
      if (x.s !== 200) return say(t(x.s === 429 ? 'tooMany' : 'fail'), 'err');
      showKey(x.j.key);
      return loadAccount();
    }).catch(function (e) { busy(btn, false); failed(e); });
  });

  $('acBars').addEventListener('pointerdown', pickAt);
  $('acBars').addEventListener('pointermove', pickAt);
  $('acBars').addEventListener('pointercancel', function () { pick(-1); });
  $('acBars').addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') pick(-1); });
  $('acBars').addEventListener('focus', function () { if (chart.at < 0) pick(chart.days.length - 1); });
  $('acBars').addEventListener('blur', function () { pick(-1); });
  $('acBars').addEventListener('keydown', function (e) {
    var last = chart.days.length - 1;
    var from = chart.at < 0 ? last : chart.at;
    var to = { ArrowLeft: from - 1, ArrowDown: from - 1, ArrowRight: from + 1, ArrowUp: from + 1, Home: 0, End: last }[e.key];
    if (to === undefined || e.altKey || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    pick(Math.max(0, to));
  });
  document.addEventListener('pointerdown', function (e) { if (chart.at >= 0 && !$('acBars').contains(e.target)) pick(-1); });
  $('acGoIp').addEventListener('click', ipFocus);

  $('acCopy').addEventListener('click', function () {
    var v = $('acKey').textContent;
    var s = $('acCopyStatus');
    if (!navigator.clipboard) { note(s, t('copyFail'), 'err'); return; }
    navigator.clipboard.writeText(v).then(function () { uncopied = false; note(s, t('copied'), 'ok'); }, function () { note(s, t('copyFail'), 'err'); });
  });

  function ipValid(v) {
    return v.length <= 43 && /^[0-9A-Fa-f:.]+(\/\d{1,3})?$/.test(v) && (v.indexOf('.') > -1 || v.indexOf(':') > -1);
  }
  $('acIpForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var v = $('acIpInput').value.trim();
    if (!ipValid(v)) return err('acIpErr', t('ipBad'));
    if (ipState.list.indexOf(v) > -1) {
      err('acIpErr', '');
      $('acIpInput').value = '';
      return note($('acIpStatus'), t('ipSaved'), 'ok');
    }
    saveIps(ipState.list.concat([v]), function () { $('acIpInput').value = ''; });
  });
  $('acIpMine').addEventListener('click', function () {
    if (!ipState.yours) return;
    if (ipState.list.indexOf(ipState.yours) > -1) return $('acIpStatus').textContent = t('ipMine', { ip: '\u2066' + ipState.yours + '\u2069' });
    saveIps(ipState.list.concat([ipState.yours]));
  });

  function billing(e) {
    var btn = e.currentTarget;
    function done() { busy(btn, false); ['acDelConfirm', 'acProfile'].forEach(function (d) { $(d).close(); }); $('acMe').open = false; }
    busy(btn, true);
    worker('/v1/account/billing', 'POST', undefined).then(function (x) {
      done();
      if (gone) return;
      var url = x.s === 200 && typeof x.j.url === 'string' ? x.j.url : '';
      var host = '';
      try { var u = new URL(url); host = u.protocol === 'https:' ? u.hostname : ''; } catch (err2) { host = ''; }
      if (host === 'stripe.com' || host.slice(-11) === '.stripe.com') return window.location.assign(url);
      if (x.s === 401) return signedOut('sessionEnded');
      say(t('billFail'), 'err');
    }).catch(function (e2) { done(); failed(e2); });
  }

  $('acLinkForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var k = $('acLinkKey').value.trim();
    if (!k) return err('acLinkErr', t('linkFail'));
    err('acLinkErr', '');
    var btn = $('acLinkSend');
    busy(btn, true);
    worker('/v1/account/link', 'POST', { key: k }).then(function (x) {
      busy(btn, false);
      if (x.s === 401) return signedOut('sessionEnded');
      if (x.s === 200) { $('acLinkKey').value = ''; hideKey(); renderDash(x.j); say(t('linkOk'), 'ok'); return; }
      err('acLinkErr', t(x.s === 409 ? 'linkUsed' : x.s === 403 ? 'linkMail' : x.s === 429 ? 'tooMany' : x.s === 400 ? 'linkFail' : 'fail'));
    }).catch(function (e2) { busy(btn, false); failed(e2); });
  });

  function token() {
    var b = new Uint8Array(24);
    window.crypto.getRandomValues(b);
    return Array.prototype.map.call(b, function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
  }
  function googleStart(e) {
    var g = { state: token(), nonce: token(), back: window.location.pathname };
    try { sessionStorage.setItem(GOOGLE_KEY, JSON.stringify(g)); } catch (e) { return say(t('fail'), 'err'); }
    busy(e.currentTarget, true);
    window.location.assign(GOOGLE + '?' + new URLSearchParams({ client_id: googleId, redirect_uri: window.location.origin + '/account', response_type: 'id_token', scope: 'openid email', prompt: 'select_account', state: g.state, nonce: g.nonce }));
  }
  function nonceOf(jwt) {
    try { return JSON.parse(atob(jwt.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).nonce; } catch (e) { return ''; }
  }
  function googleReturn() {
    var h = new URLSearchParams(window.location.hash.slice(1));
    var g = null;
    if (!h.get('state')) return false;
    try { g = JSON.parse(sessionStorage.getItem(GOOGLE_KEY) || 'null'); } catch (e) { g = null; }
    var ours = !!g && g.state === h.get('state');
    if (ours && g.back !== window.location.pathname && /^\/(fa|de|tr)\/(account|login)$/.test(g.back)) {
      window.location.replace(g.back + window.location.hash);
      return true;
    }
    window.history.replaceState(null, '', window.location.pathname);
    if (!ours && load()) return false;
    try { sessionStorage.removeItem(GOOGLE_KEY); } catch (e) { }
    var jwt = h.get('id_token') || '';
    panel('acIn');
    state('acOut');
    if (!ours) { say(t('fail'), 'err'); return true; }
    if (!jwt) { if (h.get('error') !== 'access_denied') say(t('fail'), 'err'); return true; }
    if (nonceOf(jwt) !== g.nonce) { say(t('fail'), 'err'); return true; }
    say(t('loading'));
    firebase('signInWithIdp', { postBody: 'id_token=' + encodeURIComponent(jwt) + '&providerId=google.com', requestUri: window.location.origin + '/account', returnSecureToken: true, returnIdpCredential: false }).then(function (r) {
      if (!r.idToken) return say(t('exists'), 'err');
      enter(r, r.email);
      return loadAccount();
    }).catch(function (e) { say(t(e.message === 'USER_DISABLED' ? 'disabled' : 'fail'), 'err'); });
    return true;
  }
  document.querySelectorAll('.acGoogle').forEach(function (x) {
    show(x, !!googleId);
    var b = x.querySelector('button');
    b.addEventListener('click', googleStart);
    window.addEventListener('pageshow', function () { busy(b, false); });
  });

  var mailCode = '';
  function dropCode() { mailCode = ''; window.history.replaceState(null, '', window.location.pathname); }
  document.querySelectorAll('.langs a').forEach(function (a) {
    a.addEventListener('click', function () { if (mailCode && !window.location.hash) a.hash = 'mode=reset&code=' + encodeURIComponent(mailCode); });
  });
  function badLink(e, name) {
    var old = e.message === 'EXPIRED_OOB_CODE' || e.message === 'INVALID_OOB_CODE';
    var msg = old ? 'linkOld' : e.message === 'USER_DISABLED' ? 'disabled' : e.message === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? 'tooMany' : 'fail';
    if (old) dropCode();
    if (load()) return loadAccount().then(function (s) { if (s === 403 || (s === 200 && !(old && name === 'acIn'))) say(t(msg), 'err'); });
    state('acOut');
    panel(old ? name : 'acIn');
    rests();
    say(t(msg), 'err');
  }
  function mailReturn() {
    var h = new URLSearchParams(window.location.hash.slice(1));
    var mode = h.get('mode');
    mailCode = h.get('code') || '';
    if (!mailCode || (mode !== 'verify' && mode !== 'reset')) return false;
    $('acRoot').setAttribute('data-state', 'load');
    say(t('loading'));
    if (mode === 'reset') {
      firebase('resetPassword', { oobCode: mailCode }).then(function (j) {
        window.history.replaceState(null, '', window.location.pathname);
        state('acOut');
        panel('acSet');
        say('');
        $('acSetEmail').value = j.email || '';
        $('acSetPass').focus();
      }).catch(function (e) { badLink(e, 'acReset'); });
      return true;
    }
    firebase('update', { oobCode: mailCode }).then(function (j) {
      dropCode();
      var s = load();
      if (s && s.email.toLowerCase() === String(j.email || '').toLowerCase()) return fresh(true).then(loadAccount).catch(function (e) { state('acErr'); failed(e); });
      state('acDone');
      say('');
    }, function (e) { badLink(e, 'acIn'); });
    return true;
  }
  $('acDoneIn').addEventListener('click', function () { state('acOut'); panel('acIn'); $('acInEmail').focus(); });
  $('acSetForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var pass = $('acSetPass').value;
    var email = $('acSetEmail').value;
    var btn = $('acSetSend');
    err('acSetErr', pass.length < 8 ? t('weakPass') : '');
    if (pass.length < 8) return;
    busy(btn, true);
    firebase('resetPassword', { oobCode: mailCode, newPassword: pass }).then(function () {
      dropCode();
      clear();
      $('acSetForm').reset();
      state('acOut');
      panel('acIn');
      $('acInEmail').value = email;
      $('acInPass').focus();
      say(t('passSet'), 'ok');
    }, function (e2) {
      var c = e2.message;
      if (c === 'EXPIRED_OOB_CODE' || c === 'INVALID_OOB_CODE') return badLink(e2, 'acReset');
      err('acSetErr', t(c === 'WEAK_PASSWORD' ? 'weakPass' : c === 'TOO_MANY_ATTEMPTS_TRY_LATER' ? 'tooMany' : 'fail'));
    }).then(function () { busy(btn, false); });
  });
  window.addEventListener('hashchange', function () { if (/[#&]code=/.test(window.location.hash)) window.location.reload(); });

  window.addEventListener('beforeunload', function (e) { if (uncopied || unsaved) e.preventDefault(); });

  if (!firebaseKey) {
    clear();
    state('acSoon');
  } else if (googleReturn() || mailReturn()) {
    return;
  } else if (!load()) {
    state('acOut');
    panel(wanted() ? 'acUp' : 'acIn');
    if (wanted()) say(t('forPlan', { p: t('tier_' + wanted()) }));
  } else {
    $('acRoot').setAttribute('data-state', 'load');
    bar(true);
    loadAccount();
  }
})();
