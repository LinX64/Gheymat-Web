(function () {
  'use strict';
  var API = 'https://data.gheymatapp.com';
  var root = document.documentElement;
  var emailRe = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/;
  var msgs = {
    en: { sending: 'Opening checkout…', needEmail: 'Enter your email.', email: 'That email looks wrong.', consent: 'Accept the terms to continue.', limit: 'Too many attempts. Try again later.', fail: 'Something went wrong. Please try again.', claiming: 'Creating your key…', ready: 'Your key is ready.', copied: 'Copied.', copyFail: 'Copy failed. Select the key and copy it by hand.', used: 'This key was already shown. If you lost it, contact support.', unpaid: 'Payment is not confirmed yet. Wait a moment and reload this page.', canceled: 'This subscription is cancelled, so no key was issued.', bad: 'This link is not valid.', failClaim: 'We could not create your key. Reload this page, or contact support.' },
    fa: { sending: 'در حال باز کردن صفحه پرداخت…', needEmail: 'ایمیل‌تان را وارد کنید.', email: 'ایمیل درست نیست.', consent: 'برای ادامه شرایط را بپذیرید.', limit: 'تلاش‌های زیاد. بعداً دوباره امتحان کنید.', fail: 'مشکلی پیش آمد. دوباره تلاش کنید.', claiming: 'در حال ساخت کلید شما…', ready: 'کلید شما آماده است.', copied: 'کپی شد.', copyFail: 'کپی نشد. کلید را انتخاب و دستی کپی کنید.', used: 'این کلید قبلاً نشان داده شده. اگر گمش کرده‌اید، با پشتیبانی تماس بگیرید.', unpaid: 'پرداخت هنوز تأیید نشده. کمی صبر کنید و صفحه را دوباره باز کنید.', canceled: 'این اشتراک لغو شده، پس کلیدی صادر نشد.', bad: 'این پیوند معتبر نیست.', failClaim: 'نتوانستیم کلید شما را بسازیم. صفحه را دوباره باز کنید یا با پشتیبانی تماس بگیرید.' },
    de: { sending: 'Zahlungsseite wird geöffnet…', needEmail: 'Geben Sie Ihre E-Mail-Adresse ein.', email: 'Die E-Mail-Adresse sieht falsch aus.', consent: 'Akzeptieren Sie die Bedingungen, um fortzufahren.', limit: 'Zu viele Versuche. Versuchen Sie es später noch einmal.', fail: 'Etwas ist schiefgelaufen. Bitte versuchen Sie es noch einmal.', claiming: 'Ihr Schlüssel wird erstellt…', ready: 'Ihr Schlüssel ist bereit.', copied: 'Kopiert.', copyFail: 'Kopieren fehlgeschlagen. Markieren Sie den Schlüssel und kopieren Sie ihn von Hand.', used: 'Dieser Schlüssel wurde bereits angezeigt. Bei Verlust wenden Sie sich an den Support.', unpaid: 'Die Zahlung ist noch nicht bestätigt. Warten Sie kurz und laden Sie die Seite neu.', canceled: 'Dieses Abonnement ist gekündigt, daher wurde kein Schlüssel ausgestellt.', bad: 'Dieser Link ist ungültig.', failClaim: 'Wir konnten Ihren Schlüssel nicht erstellen. Laden Sie die Seite neu oder wenden Sie sich an den Support.' },
    tr: { sending: 'Ödeme sayfası açılıyor…', needEmail: 'E-posta adresinizi girin.', email: 'E-posta adresi yanlış görünüyor.', consent: 'Devam etmek için koşulları kabul edin.', limit: 'Çok fazla deneme. Daha sonra tekrar deneyin.', fail: 'Bir şeyler ters gitti. Lütfen tekrar deneyin.', claiming: 'Anahtarınız oluşturuluyor…', ready: 'Anahtarınız hazır.', copied: 'Kopyalandı.', copyFail: 'Kopyalanamadı. Anahtarı seçip elle kopyalayın.', used: 'Bu anahtar daha önce gösterildi. Kaybettiyseniz destekle iletişime geçin.', unpaid: 'Ödeme henüz onaylanmadı. Biraz bekleyip sayfayı yeniden yükleyin.', canceled: 'Bu abonelik iptal edildi, bu yüzden anahtar verilmedi.', bad: 'Bu bağlantı geçerli değil.', failClaim: 'Anahtarınız oluşturulamadı. Sayfayı yeniden yükleyin veya destekle iletişime geçin.' }
  };
  function text() { return msgs[root.getAttribute('data-lang')] || msgs.en; }
  function request(url, options) {
    var ctl = 'AbortController' in window ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
    options.signal = ctl ? ctl.signal : undefined;
    return fetch(url, options).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (j) { return { s: r.status, j: j || {} }; });
    }).then(function (x) { clearTimeout(timer); return x; }, function (e) { clearTimeout(timer); throw e; });
  }

  var form = document.getElementById('apiForm');
  if (form) {
    var busy = false;
    var status = document.getElementById('aStatus');
    var bar = document.getElementById('aBar');
    var btn = document.getElementById('aSend');
    var btnHtml = btn.innerHTML;
    var say = function (kind, t) { status.textContent = t; status.className = 'cstatus' + (kind ? ' ' + kind : ''); };
    var fieldError = function (el, id, t) {
      document.getElementById(id).textContent = t || '';
      if (t) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
    };
    var setBusy = function (on, label) {
      busy = on;
      btn.disabled = on;
      bar.hidden = !on;
      if (on) form.setAttribute('aria-busy', 'true'); else form.removeAttribute('aria-busy');
      btn.innerHTML = on && label ? '<span>' + label + '</span>' : btnHtml;
    };
    form.email.addEventListener('input', function () { fieldError(form.email, 'aEmailErr', ''); });
    form.consent.addEventListener('change', function () { fieldError(form.consent, 'aConsentErr', ''); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      var m = text();
      var email = form.email.value.trim();
      var tier = form.querySelector('input[name="tier"]:checked');
      var emailErr = !email ? m.needEmail : !emailRe.test(email) ? m.email : '';
      var consentErr = form.consent.checked ? '' : m.consent;
      fieldError(form.email, 'aEmailErr', emailErr);
      fieldError(form.consent, 'aConsentErr', consentErr);
      if (emailErr || consentErr || !tier) { say('', ''); (emailErr ? form.email : form.consent).focus(); return; }
      var body = { email: email, tier: tier.value };
      var use = form.useCase.value.trim();
      if (use) body.useCase = use;
      say('', '');
      setBusy(true, m.sending);
      request(API + '/v1/checkout', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(body)
      }).then(function (x) {
        var url = x.s === 200 && typeof x.j.url === 'string' ? x.j.url : '';
        var host = '';
        try { var u = new URL(url); host = u.protocol === 'https:' ? u.hostname : ''; } catch (err) { host = ''; }
        if (host === 'stripe.com' || host.slice(-11) === '.stripe.com') { window.location.assign(url); return; }
        setBusy(false);
        if (x.j.error === 'invalid_email') { fieldError(form.email, 'aEmailErr', m.email); form.email.focus(); }
        else if (x.s === 429) say('err', m.limit);
        else say('err', m.fail);
      }).catch(function () {
        setBusy(false);
        say('err', m.fail);
      });
    });
  }

  var keyBox = document.getElementById('sKeyBox');
  if (keyBox) {
    var sStatus = document.getElementById('sStatus');
    var sLead = document.getElementById('sLead');
    var sKey = document.getElementById('sKey');
    var sCurl = document.getElementById('sCurl');
    var sCopy = document.getElementById('sCopy');
    var sayS = function (kind, t) { sStatus.textContent = t; sStatus.className = 'cstatus' + (kind ? ' ' + kind : ''); };
    var m0 = text();
    var id = new URLSearchParams(window.location.search).get('session_id') || '';
    if (!/^cs_[A-Za-z0-9_]{8,200}$/.test(id)) {
      sLead.hidden = true;
      sayS('err', m0.bad);
    } else {
      sayS('', m0.claiming);
      window.history.replaceState(null, '', window.location.pathname);
      request(API + '/v1/checkout/claim?session_id=' + encodeURIComponent(id), { method: 'GET' }).then(function (x) {
        var m = text();
        if (x.s === 200 && typeof x.j.key === 'string' && x.j.key) {
          sKey.textContent = x.j.key;
          sCurl.textContent = 'curl -H "Authorization: Bearer ' + x.j.key + '" ' + API + '/v1/rates';
          keyBox.hidden = false;
          sayS('ok', m.ready);
          return;
        }
        sLead.hidden = true;
        if (x.s === 410) sayS('err', m.used);
        else if (x.j.error === 'canceled') sayS('err', m.canceled);
        else if (x.s === 402 || x.j.error === 'not_paid') sayS('err', m.unpaid);
        else sayS('err', m.failClaim);
      }).catch(function () {
        sLead.hidden = true;
        sayS('err', text().failClaim);
      });
      sCopy.addEventListener('click', function () {
        var m = text();
        var value = sKey.textContent;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(value).then(function () { sayS('ok', m.copied); }, function () { sayS('err', m.copyFail); });
        } else {
          sayS('err', m.copyFail);
        }
      });
    }
  }
})();
