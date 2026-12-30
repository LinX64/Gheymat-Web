(function () {
  'use strict';
  var API = 'https://data.gheymatapp.com';
  var root = document.documentElement;
  var emailRe = /^(?=.{6,120}$)(?=[^@]{1,64}@)[A-Za-z0-9_%+-]+(\.[A-Za-z0-9_%+-]+)*@([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+([A-Za-z]{2,63})$/;
  var msgs = {
    en: { sending: 'Opening checkout…', signIn: 'Sign in to continue.', signInLink: 'Sign in', verify: 'Confirm your email first.', linked: 'This account already has a paid plan. To change it, or if you have no key, contact support.', accountLink: 'Open your account', needEmail: 'Enter your email.', email: 'That email looks wrong.', consent: 'Accept the terms to continue.', limit: 'Too many attempts. Try again later.', fail: 'Something went wrong. Please try again.', claiming: 'Creating your key…', ready: 'Your key is ready.', copied: 'Copied.', copyFail: 'Copy failed. Select the key and copy it by hand.', used: 'This key was already shown. If you do not have it, sign in and get a new one, or contact support.', unpaid: 'Payment is not confirmed yet. Wait a moment and reload this page.', canceled: 'This subscription is cancelled, so no key was issued.', bad: 'This link is not valid.', failClaim: 'We could not create your key. Reload this page, or contact support.', badInput: 'Check your email and plan, then try again.', origin: 'Open this page on gheymatapp.com to continue.', tooLong: 'Your note is too long. Shorten it and try again.', unavailable: 'The service is temporarily unavailable. Try again in a few minutes.', unknown: 'We could not find this payment. Check the link or contact support.', forbidden: 'This key can only be shown in the browser where you started checkout. If you switched browsers, contact support.', code: 'Enter your two-step code first.', codeLink: 'Enter code' },
    fa: { sending: 'در حال باز کردن صفحه پرداخت…', signIn: 'برای ادامه وارد شوید.', signInLink: 'ورود', verify: 'اول ایمیلتان را تأیید کنید.', linked: 'این حساب از قبل پلن پولی دارد. برای تغییر پلن، یا اگر کلید ندارید، با پشتیبانی تماس بگیرید.', accountLink: 'به حسابتان بروید', needEmail: 'ایمیل‌تان را وارد کنید.', email: 'ایمیل درست نیست.', consent: 'برای ادامه شرایط را بپذیرید.', limit: 'تلاش‌های زیاد. بعداً دوباره امتحان کنید.', fail: 'مشکلی پیش آمد. دوباره تلاش کنید.', claiming: 'در حال ساخت کلید شما…', ready: 'کلید شما آماده است.', copied: 'کپی شد.', copyFail: 'کپی نشد. کلید را انتخاب و دستی کپی کنید.', used: 'این کلید قبلاً نشان داده شده. اگر آن را ندارید، وارد حساب شوید و کلید تازه بگیرید، یا با پشتیبانی تماس بگیرید.', unpaid: 'پرداخت هنوز تأیید نشده. کمی صبر کنید و صفحه را دوباره باز کنید.', canceled: 'این اشتراک لغو شده، پس کلیدی صادر نشد.', bad: 'این پیوند معتبر نیست.', failClaim: 'نتوانستیم کلید شما را بسازیم. صفحه را دوباره باز کنید یا با پشتیبانی تماس بگیرید.', badInput: 'ایمیل و پلن را بررسی کنید و دوباره تلاش کنید.', origin: 'برای ادامه این صفحه را در gheymatapp.com باز کنید.', tooLong: 'توضیحتان خیلی بلند است. کوتاهش کنید و دوباره تلاش کنید.', unavailable: 'سرویس موقتاً در دسترس نیست. چند دقیقه بعد دوباره تلاش کنید.', unknown: 'این پرداخت پیدا نشد. پیوند را بررسی کنید یا با پشتیبانی تماس بگیرید.', forbidden: 'این کلید فقط در مرورگری نشان داده می‌شود که پرداخت را در آن شروع کرده‌اید. اگر مرورگر را عوض کرده‌اید، با پشتیبانی تماس بگیرید.', code: 'اول کد ورود دومرحله‌ای را وارد کنید.', codeLink: 'وارد کردن کد' },
    de: { sending: 'Zahlungsseite wird geöffnet…', signIn: 'Melden Sie sich an, um fortzufahren.', signInLink: 'Anmelden', verify: 'Bestätigen Sie zuerst Ihre E-Mail-Adresse.', linked: 'Dieses Konto hat bereits einen bezahlten Tarif. Für einen Tarifwechsel oder wenn Ihnen der Schlüssel fehlt, wenden Sie sich an den Support.', accountLink: 'Zu Ihrem Konto', needEmail: 'Geben Sie Ihre E-Mail-Adresse ein.', email: 'Die E-Mail-Adresse sieht falsch aus.', consent: 'Akzeptieren Sie die Bedingungen, um fortzufahren.', limit: 'Zu viele Versuche. Versuchen Sie es später noch einmal.', fail: 'Etwas ist schiefgelaufen. Bitte versuchen Sie es noch einmal.', claiming: 'Ihr Schlüssel wird erstellt…', ready: 'Ihr Schlüssel ist bereit.', copied: 'Kopiert.', copyFail: 'Kopieren fehlgeschlagen. Markieren Sie den Schlüssel und kopieren Sie ihn von Hand.', used: 'Dieser Schlüssel wurde bereits angezeigt. Falls er Ihnen fehlt, melden Sie sich an und holen Sie sich einen neuen, oder schreiben Sie dem Support.', unpaid: 'Die Zahlung ist noch nicht bestätigt. Warten Sie kurz und laden Sie die Seite neu.', canceled: 'Dieses Abonnement ist gekündigt, daher wurde kein Schlüssel ausgestellt.', bad: 'Dieser Link ist ungültig.', failClaim: 'Wir konnten Ihren Schlüssel nicht erstellen. Laden Sie die Seite neu oder wenden Sie sich an den Support.', badInput: 'Prüfen Sie E-Mail und Stufe und versuchen Sie es noch einmal.', origin: 'Öffnen Sie diese Seite auf gheymatapp.com, um fortzufahren.', tooLong: 'Ihr Hinweis ist zu lang. Kürzen Sie ihn und versuchen Sie es noch einmal.', unavailable: 'Der Dienst ist vorübergehend nicht verfügbar. Versuchen Sie es in einigen Minuten noch einmal.', unknown: 'Wir konnten diese Zahlung nicht finden. Prüfen Sie den Link oder wenden Sie sich an den Support.', forbidden: 'Dieser Schlüssel kann nur in dem Browser angezeigt werden, in dem Sie die Zahlung gestartet haben. Bei einem Browserwechsel wenden Sie sich an den Support.', code: 'Geben Sie zuerst Ihren Code für die Zwei-Schritt-Anmeldung ein.', codeLink: 'Code eingeben' },
    tr: { sending: 'Ödeme sayfası açılıyor…', signIn: 'Devam etmek için giriş yapın.', signInLink: 'Giriş yap', verify: 'Önce e-postanızı doğrulayın.', linked: 'Bu hesabın zaten ücretli bir planı var. Planı değiştirmek için veya anahtarınız yoksa destekle iletişime geçin.', accountLink: 'Hesabınıza gidin', needEmail: 'E-posta adresinizi girin.', email: 'E-posta adresi yanlış görünüyor.', consent: 'Devam etmek için koşulları kabul edin.', limit: 'Çok fazla deneme. Daha sonra tekrar deneyin.', fail: 'Bir şeyler ters gitti. Lütfen tekrar deneyin.', claiming: 'Anahtarınız oluşturuluyor…', ready: 'Anahtarınız hazır.', copied: 'Kopyalandı.', copyFail: 'Kopyalanamadı. Anahtarı seçip elle kopyalayın.', used: 'Bu anahtar daha önce gösterildi. Elinizde yoksa giriş yapıp yeni bir anahtar alın veya destekle iletişime geçin.', unpaid: 'Ödeme henüz onaylanmadı. Biraz bekleyip sayfayı yeniden yükleyin.', canceled: 'Bu abonelik iptal edildi, bu yüzden anahtar verilmedi.', bad: 'Bu bağlantı geçerli değil.', failClaim: 'Anahtarınız oluşturulamadı. Sayfayı yeniden yükleyin veya destekle iletişime geçin.', badInput: 'E-postanızı ve planı kontrol edip tekrar deneyin.', origin: 'Devam etmek için bu sayfayı gheymatapp.com üzerinde açın.', tooLong: 'Notunuz çok uzun. Kısaltıp tekrar deneyin.', unavailable: 'Hizmet geçici olarak kullanılamıyor. Birkaç dakika sonra tekrar deneyin.', unknown: 'Bu ödeme bulunamadı. Bağlantıyı kontrol edin veya destekle iletişime geçin.', forbidden: 'Bu anahtar yalnızca ödemeyi başlattığınız tarayıcıda gösterilebilir. Tarayıcı değiştirdiyseniz destekle iletişime geçin.', code: 'Önce iki adımlı giriş kodunuzu girin.', codeLink: 'Kodu gir' }
  };
  var checkoutErrors = { invalid_token: 'signIn', account_required: 'signIn', code_needed: 'code', email_not_verified: 'verify', already_linked: 'linked', bad_request: 'badInput', forbidden_origin: 'origin', method_not_allowed: 'fail', payload_too_large: 'tooLong', too_many_requests: 'limit', data_unavailable: 'unavailable' };
  var claimErrors = { bad_request: 'bad', forbidden_origin: 'origin', method_not_allowed: 'failClaim', unknown_session: 'unknown', payment_required: 'unpaid', not_active: 'canceled', already_claimed: 'used', forbidden: 'forbidden', too_many_requests: 'limit', data_unavailable: 'unavailable' };
  var NONCE_KEY = 'gheymat_claim_nonce';
  function newNonce() {
    var bytes = new Uint8Array(32);
    window.crypto.getRandomValues(bytes);
    var bin = '';
    for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return window.btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function storeNonce(n) { try { window.sessionStorage.setItem(NONCE_KEY, n); } catch (err) { return false; } return true; }
  function readNonce() { try { return window.sessionStorage.getItem(NONCE_KEY) || ''; } catch (err) { return ''; } }
  var LANG_KEY = 'gheymat_claim_lang';
  function keepLang() { try { window.sessionStorage.setItem(LANG_KEY, root.getAttribute('data-lang')); } catch (err) { } }
  function takeLang() {
    try {
      var l = window.sessionStorage.getItem(LANG_KEY) || '';
      window.sessionStorage.removeItem(LANG_KEY);
      return l;
    } catch (err) { return ''; }
  }
  var SESSION_KEY = 'gheymat_claim_session';
  function readSession() { try { return window.sessionStorage.getItem(SESSION_KEY) || ''; } catch (err) { return ''; } }
  function keepClaimState(id) {
    try { window.sessionStorage.setItem(SESSION_KEY, id); } catch (err) { }
    window.history.replaceState(null, '', window.location.pathname);
  }
  function clearClaimState() {
    try { window.sessionStorage.removeItem(NONCE_KEY); window.sessionStorage.removeItem(SESSION_KEY); } catch (err) { }
    window.history.replaceState(null, '', window.location.pathname);
  }
  function text() { return msgs[root.getAttribute('data-lang')] || msgs.en; }
  function request(url, options) {
    var ctl = 'AbortController' in window ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
    options.signal = ctl ? ctl.signal : undefined;
    return fetch(url, options).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (j) { return { s: r.status, j: j || {} }; });
    }).then(function (x) { clearTimeout(timer); return x; }, function (e) { clearTimeout(timer); throw e; });
  }

  var ACCOUNT_KEY = 'gheymat-account';
  var PLAN_KEY = 'gheymat-plan';
  var accountsOpen = !!(document.querySelector('meta[name="gheymat-firebase-web-key"]') || {}).content;
  function accountPage() { var l = root.getAttribute('data-lang') || 'en'; return (l === 'en' ? '' : '/' + l) + '/login'; }
  function keepPlan(tier) { try { window.sessionStorage.setItem(PLAN_KEY, tier || 'pro'); } catch (err) { } }
  function takePlan() {
    try {
      var p = window.sessionStorage.getItem(PLAN_KEY) || '';
      window.sessionStorage.removeItem(PLAN_KEY);
      return p;
    } catch (err) { return ''; }
  }
  function accountStored() { try { return !!window.localStorage.getItem(ACCOUNT_KEY); } catch (err) { return false; } }
  function accountSession() {
    try {
      var s = JSON.parse(window.localStorage.getItem(ACCOUNT_KEY) || 'null');
      return s && s.idToken && s.expiresAt > Date.now() + 60000 ? s : null;
    } catch (err) { return null; }
  }
  function owner(raw) { try { return JSON.parse(raw).localId; } catch (err) { return ''; } }
  var unsavedKey = '';
  function copied(t) { if (String(t).indexOf(unsavedKey) > -1) unsavedKey = ''; }
  var fillEmail = null;
  var form = document.getElementById('apiForm');
  if (form) {
    window.addEventListener('storage', function (e) { if (e.key === ACCOUNT_KEY && owner(e.oldValue) !== owner(e.newValue)) window.location.reload(); });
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
    var signedIn = null;
    fillEmail = function () {
      signedIn = accountSession();
      if (signedIn) form.email.value = signedIn.email;
      document.getElementById('aAsk').hidden = !!signedIn;
      document.getElementById('aPlan').hidden = !signedIn;
      document.getElementById('aPlan').textContent = form.tier.options[form.tier.selectedIndex].text;
    };
    fillEmail();
    var accountNote = function (msg, link) {
      var m = text();
      say('err', m[msg]);
      var a = document.createElement('a');
      a.href = accountPage();
      if (msg !== 'linked') a.addEventListener('click', function () { keepPlan(form.tier.value); });
      a.textContent = m[link];
      status.appendChild(document.createTextNode(' '));
      status.appendChild(a);
    };
    form.email.addEventListener('input', function () { fieldError(form.email, 'aEmailErr', ''); });
    form.consent.addEventListener('change', function () { fieldError(form.consent, 'aConsentErr', ''); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      var m = text();
      var email = form.email.value.trim();
      var tier = form.tier;
      var emailErr = !email ? m.needEmail : !signedIn && !emailRe.test(email) ? m.email : '';
      var consentErr = form.consent.checked ? '' : m.consent;
      fieldError(form.email, 'aEmailErr', emailErr);
      fieldError(form.consent, 'aConsentErr', consentErr);
      if (emailErr || consentErr || !tier) { say('', ''); (emailErr ? form.email : form.consent).focus(); return; }
      var headers = { 'content-type': 'application/json' };
      var session = accountSession();
      if (session) headers.authorization = 'Bearer ' + session.idToken;
      else if (accountStored()) { keepPlan(tier.value); window.location.assign(accountPage()); return; }
      if (session && session.proof) headers['x-gheymat-proof'] = session.proof;
      var nonce = newNonce();
      var body = { email: email, tier: tier.value, nonce: nonce };
      var use = form.useCase.value.trim();
      if (use) body.useCase = use;
      say('', '');
      setBusy(true, m.sending);
      request(API + '/v1/checkout', {
        method: 'POST',
        headers: headers,
        body: JSON.stringify(body)
      }).then(function (x) {
        var url = x.s === 200 && typeof x.j.url === 'string' ? x.j.url : '';
        var host = '';
        try { var u = new URL(url); host = u.protocol === 'https:' ? u.hostname : ''; } catch (err) { host = ''; }
        if (host === 'stripe.com' || host.slice(-11) === '.stripe.com') {
          if (!storeNonce(nonce)) { setBusy(false); say('err', m.fail); return; }
          keepLang();
          window.location.assign(url);
          return;
        }
        setBusy(false);
        var kind = checkoutErrors[x.j.error];
        if (kind === 'signIn') return accountNote('signIn', 'signInLink');
        if (kind === 'code') return accountNote('code', 'codeLink');
        if (kind === 'verify' || kind === 'linked') return accountNote(kind, 'accountLink');
        say('err', m[kind || 'fail']);
      }).catch(function () {
        setBusy(false);
        say('err', m.fail);
      });
    });
    window.addEventListener('pageshow', function (e) {
      if (e.persisted) { setBusy(false); say('', ''); }
    });
  }

  var keyBox = document.getElementById('sKeyBox');
  if (keyBox) {
    var paidIn = takeLang();
    if (root.getAttribute('data-lang') === 'en' && /^(fa|de|tr)$/.test(paidIn)) {
      window.location.replace('/' + paidIn + window.location.pathname + window.location.search);
      return;
    }
    var sStatus = document.getElementById('sStatus');
    var sLead = document.getElementById('sLead');
    var sKey = document.getElementById('sKey');
    var sCurl = document.getElementById('sCurl');
    var sCopy = document.getElementById('sCopy');
    var sayS = function (kind, t) { sStatus.textContent = t; sStatus.className = 'cstatus' + (kind ? ' ' + kind : ''); };
    var m0 = text();
    var id = new URLSearchParams(window.location.search).get('session_id') || readSession();
    var nonce = readNonce();
    var idOk = /^cs_[A-Za-z0-9_]{8,200}$/.test(id);
    if (!idOk || !/^[A-Za-z0-9_-]{43}$/.test(nonce)) {
      if (!idOk) clearClaimState();
      sLead.hidden = true;
      sayS('err', !id ? m0.used : idOk ? m0.forbidden : m0.bad);
    } else {
      sayS('', m0.claiming);
      var settled = { 200: 1, 400: 1, 403: 1, 404: 1, 409: 1, 410: 1 };
      var delays = [2000, 4000, 8000, 15000];
      var giveUp = function (t, retryable) {
        if (retryable) keepClaimState(id); else clearClaimState();
        sLead.hidden = true;
        sayS('err', t);
      };
      var attempt = function (n) {
        request(API + '/v1/checkout/claim', {
          method: 'POST',
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ session_id: id, nonce: nonce })
        }).then(function (x) {
          var m = text();
          if (x.s === 200 && typeof x.j.key === 'string' && x.j.key) {
            clearClaimState();
            sKey.textContent = x.j.key;
            unsavedKey = x.j.key;
            sCurl.textContent = 'curl -H "Authorization: Bearer ' + x.j.key + '" ' + API + '/v1/rates';
            keyBox.hidden = false;
            sayS('ok', m.ready);
            return;
          }
          if (!settled[x.s] && n < delays.length) { setTimeout(function () { attempt(n + 1); }, delays[n]); return; }
          giveUp(m[claimErrors[x.j.error] || 'failClaim'], !settled[x.s]);
        }).catch(function () {
          if (n < delays.length) { setTimeout(function () { attempt(n + 1); }, delays[n]); return; }
          giveUp(text().failClaim, true);
        });
      };
      attempt(0);
      sCopy.addEventListener('click', function () {
        var m = text();
        var value = sKey.textContent;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(value).then(function () { copied(value); sayS('ok', m.copied); }, function () { sayS('err', m.copyFail); });
        } else {
          sayS('err', m.copyFail);
        }
      });
      document.addEventListener('copy', function () { copied(window.getSelection()); });
      window.addEventListener('beforeunload', function (e) { if (unsavedKey) e.preventDefault(); });
    }
  }
  var copyLabels = { en: ['Copy', 'Copied', 'Copy failed'], fa: ['کپی', 'کپی شد', 'کپی نشد'], de: ['Kopieren', 'Kopiert', 'Fehlgeschlagen'], tr: ['Kopyala', 'Kopyalandı', 'Kopyalanamadı'] };
  var copyButtons = [];
  var copyLive = null;
  function copyLabel(i) { return (copyLabels[root.getAttribute('data-lang')] || copyLabels.en)[i]; }
  function copyName(b) { b.textContent = copyLabel(0); b.setAttribute('aria-label', copyLabel(0) + ': ' + b.getAttribute('data-hint')); }
  Array.prototype.forEach.call(document.querySelectorAll('.api.pg:not(.acct) pre'), function (pre) {
    var code = pre.querySelector('code');
    if (!code) return;
    if (!copyLive) {
      copyLive = document.createElement('span');
      copyLive.className = 'sr';
      copyLive.setAttribute('role', 'status');
      document.body.appendChild(copyLive);
    }
    var box = document.createElement('div');
    box.className = 'codebox';
    pre.parentNode.insertBefore(box, pre);
    box.appendChild(pre);
    if (window.ResizeObserver) new ResizeObserver(function () {
      if (pre.scrollWidth > pre.clientWidth) pre.tabIndex = 0;
      else pre.removeAttribute('tabindex');
    }).observe(pre);
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'copybtn';
    b.setAttribute('data-hint', code.textContent.split('\n')[0].slice(0, 40));
    copyName(b);
    b.addEventListener('click', function () {
      var done = function (ok) {
        b.textContent = copyLabel(ok ? 1 : 2);
        copyLive.textContent = copyLabel(ok ? 1 : 2);
        setTimeout(function () { b.textContent = copyLabel(0); }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(code.textContent).then(function () { copied(code.textContent); done(true); }, function () { done(false); });
      } else {
        done(false);
      }
    });
    pre.classList.add('hascopy');
    box.appendChild(b);
    copyButtons.push(b);
  });
  if (copyButtons.length && 'MutationObserver' in window) {
    new MutationObserver(function () {
      copyButtons.forEach(copyName);
    }).observe(root, { attributes: true, attributeFilter: ['data-lang'] });
  }
  var keyDlg = document.getElementById('keyDlg');
  if (keyDlg && keyDlg.showModal) {
    var openKey = function (tier) {
      var r = document.getElementById('aTier');
      if (r && tier) r.value = tier;
      fillEmail();
      if (!keyDlg.open) keyDlg.showModal();
      document.getElementById(accountSession() ? 'aConsent' : 'aEmail').focus();
    };
    Array.prototype.forEach.call(document.querySelectorAll('.tc .pick[data-tier]'), function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var tier = a.getAttribute('data-tier');
        if (accountsOpen && !accountSession()) { keepPlan(tier); window.location.assign(accountPage()); return; }
        openKey(tier);
      });
    });
    keyDlg.addEventListener('click', function (e) { if (e.target === keyDlg) keyDlg.close(); });
    keyDlg.querySelector('[data-dlg-close]').addEventListener('click', function () { keyDlg.close(); });
    if (location.hash === '#get-key') {
      var plan = takePlan();
      if (accountsOpen && !accountSession()) { keepPlan(plan); window.location.replace(accountPage()); } else openKey(plan);
    }
  }
  var terms = document.getElementById('termsDlg');
  if (terms && terms.showModal) {
    var openTerms = function (e) {
      if (e) e.preventDefault();
      if (!terms.open) { terms.showModal(); terms.focus(); }
    };
    Array.prototype.forEach.call(document.querySelectorAll('[data-terms-open]'), function (a) { a.addEventListener('click', openTerms); });
    terms.addEventListener('click', function (e) { if (e.target === terms) terms.close(); });
    terms.querySelector('[data-dlg-close]').addEventListener('click', function () { terms.close(); });
    if (location.hash === '#terms') openTerms();
  }
})();
