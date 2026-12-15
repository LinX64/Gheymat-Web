(function () {
  var root = document.documentElement;
  root.classList.add('js');
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  function mark(sel, attr, value) {
    document.querySelectorAll(sel).forEach(function (b) { b.setAttribute('aria-checked', b.getAttribute(attr) === value ? 'true' : 'false'); });
  }
  function setTheme(t) {
    if (t === 'dark' || t === 'light') root.setAttribute('data-theme', t); else { root.removeAttribute('data-theme'); t = 'system'; }
    put('theme', t);
    document.querySelectorAll('meta[name="theme-color"]').forEach(function (m) {
      if (!m.hasAttribute('data-auto')) m.setAttribute('data-auto', m.content);
      m.content = t === 'dark' ? '#0a0a0b' : t === 'light' ? '#ffffff' : m.getAttribute('data-auto');
    });
    mark('[data-theme-set]', 'data-theme-set', t);
    document.querySelectorAll('[data-theme-set]').forEach(function (b) { b.tabIndex = b.getAttribute('data-theme-set') === t ? 0 : -1; });
  }
  setTheme(get('theme') || 'system');

  document.querySelectorAll('[data-theme-set]').forEach(function (b) {
    b.addEventListener('click', function () { setTheme(b.getAttribute('data-theme-set')); });
  });
  var dd = document.getElementById('ddTools');
  if (dd) {
    var sum = dd.querySelector('summary');
    var close = function (back) { dd.open = false; if (back) sum.focus(); };
    sum.setAttribute('aria-expanded', 'false');
    dd.addEventListener('toggle', function () {
      sum.setAttribute('aria-expanded', dd.open ? 'true' : 'false');
      if (dd.open) {
        var first = dd.querySelector('[data-theme-set][aria-checked="true"]') || dd.querySelector('.panel button, .panel a');
        if (first) first.focus();
      }
    });
    dd.querySelector('.scrim').addEventListener('click', function () { close(true); });
    document.addEventListener('click', function (e) { if (dd.open && !dd.contains(e.target)) close(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dd.open) { e.preventDefault(); close(true); } });
    dd.addEventListener('focusout', function (e) { if (dd.open && e.relatedTarget && !dd.contains(e.relatedTarget)) close(false); });
    dd.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dd.open) { e.preventDefault(); close(true); return; }
      var cur = document.activeElement;
      var radio = cur && cur.hasAttribute('data-theme-set');
      var items = Array.prototype.slice.call(dd.querySelectorAll(radio ? '[data-theme-set]' : '.langs a'));
      var i = items.indexOf(cur);
      if (i < 0) return;
      var fwd = radio ? { ArrowRight: root.dir === 'rtl' ? -1 : 1, ArrowLeft: root.dir === 'rtl' ? 1 : -1, ArrowDown: 1, ArrowUp: -1 } : { ArrowDown: 1, ArrowUp: -1 };
      var next = e.key === 'Home' ? 0 : e.key === 'End' ? items.length - 1 : fwd[e.key] ? (i + fwd[e.key] + items.length) % items.length : -1;
      if (next < 0) return;
      e.preventDefault();
      items[next].focus();
      if (radio) setTheme(items[next].getAttribute('data-theme-set'));
    });
  }

  var nd = Array.prototype.slice.call(document.querySelectorAll('.ndd'));
  nd.forEach(function (d) {
    var sm = d.querySelector('summary');
    sm.setAttribute('aria-expanded', 'false');
    d.addEventListener('toggle', function () {
      sm.setAttribute('aria-expanded', d.open ? 'true' : 'false');
      if (!d.open) return;
      nd.forEach(function (o) { if (o !== d) o.open = false; });
      if (dd) dd.open = false;
    });
    d.addEventListener('focusout', function (e) { if (d.open && e.relatedTarget && !d.contains(e.relatedTarget)) d.open = false; });
  });
  document.addEventListener('click', function (e) { nd.forEach(function (d) { if (d.open && !d.contains(e.target)) d.open = false; }); });
  document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return; nd.forEach(function (d) { if (d.open) { e.preventDefault(); d.open = false; d.querySelector('summary').focus(); } }); });
  if (dd) dd.addEventListener('toggle', function () { if (dd.open) nd.forEach(function (d) { d.open = false; }); });

  var strip = document.querySelector('.feats');
  if (strip) {
    var navBtns = document.querySelectorAll('[data-feats]');
    var sync = function () {
      var max = strip.scrollWidth - strip.clientWidth - 2, x = Math.abs(strip.scrollLeft);
      navBtns.forEach(function (b) { b.disabled = b.getAttribute('data-feats') === '-1' ? x <= 2 : x >= max; });
    };
    navBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        var card = strip.querySelector('.feat-card');
        var dir = Number(b.getAttribute('data-feats')) * (root.dir === 'rtl' ? -1 : 1);
        strip.scrollBy({ left: dir * (card ? card.offsetWidth + 16 : 300) * 2, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      });
    });
    strip.addEventListener('scroll', sync, { passive: true });
    sync();
  }
  var nav = document.querySelector('.nav');
  if (nav) {
    var lastY = window.scrollY, ticking = false, step = 8;
    var setHidden = function (hide) { nav.classList.toggle('nav-hidden', hide); };
    var update = function () {
      ticking = false;
      var y = Math.max(0, window.scrollY), dy = y - lastY, h = nav.offsetHeight;
      var locked = !!nav.querySelector(':focus-visible') || (dd && dd.open) || nav.querySelector(".ndd[open]") || nav.classList.contains('menu-open');
      nav.classList.toggle('scrolled', y > 4);
      if (locked || y <= h) { setHidden(false); lastY = y; return; }
      if (Math.abs(dy) < step) return;
      setHidden(dy > 0);
      lastY = y;
    };
    var onScroll = function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    nav.addEventListener('focusin', function () { setHidden(false); });
    window.addEventListener('hashchange', function () { setHidden(false); });
    update();
  }

  var form = document.getElementById('contactForm');
  if (form) {
    var opened = Date.now();
    var busy = false;
    var status = document.getElementById('cStatus');
    var bar = document.getElementById('cBar');
    var btn = document.getElementById('cSend');
    var emailRe = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/;
    var msgs = {
      en: { sending: 'Sending…', ok: 'Sent. Thank you.', needMessage: 'Write your message.', short: 'Please write a little more.', needEmail: 'Enter your email so we can reply.', email: 'That email looks wrong.', limit: 'Too many messages. Try again later.', fail: 'Something went wrong. Please try again.' },
      fa: { sending: 'در حال ارسال…', ok: 'ارسال شد. سپاس.', needMessage: 'پیام‌تان را بنویسید.', short: 'کمی بیشتر بنویسید.', needEmail: 'ایمیل‌تان را وارد کنید تا جواب بدهیم.', email: 'ایمیل درست نیست.', limit: 'پیام‌های زیاد. بعداً دوباره تلاش کنید.', fail: 'مشکلی پیش آمد. دوباره تلاش کنید.' },
      de: { sending: 'Wird gesendet…', ok: 'Gesendet. Danke dir.', needMessage: 'Schreib deine Nachricht.', short: 'Schreib bitte etwas mehr.', needEmail: 'Gib deine E-Mail-Adresse an, damit wir antworten können.', email: 'Die E-Mail-Adresse sieht falsch aus.', limit: 'Zu viele Nachrichten. Versuch es später noch einmal.', fail: 'Etwas ist schiefgelaufen. Bitte versuch es noch einmal.' },
      fr: { sending: 'Envoi en cours…', ok: 'Envoyé. Merci.', needMessage: 'Écris ton message.', short: 'Écris un peu plus, s\'il te plaît.', needEmail: 'Indique ton e-mail pour que nous puissions répondre.', email: 'Cette adresse e-mail semble incorrecte.', limit: 'Trop de messages. Réessaie plus tard.', fail: 'Un problème est survenu. Réessaie, s\'il te plaît.' },
      es: { sending: 'Enviando…', ok: 'Enviado. Gracias.', needMessage: 'Escribe tu mensaje.', short: 'Escribe un poco más, por favor.', needEmail: 'Indica tu correo para que podamos responderte.', email: 'Ese correo electrónico parece incorrecto.', limit: 'Demasiados mensajes. Inténtalo más tarde.', fail: 'Algo salió mal. Inténtalo de nuevo, por favor.' },
      it: { sending: 'Invio in corso…', ok: 'Inviato. Grazie.', needMessage: 'Scrivi il tuo messaggio.', short: 'Scrivi un po\' di più, per favore.', needEmail: 'Inserisci la tua email così possiamo risponderti.', email: 'Questo indirizzo email sembra sbagliato.', limit: 'Troppi messaggi. Riprova più tardi.', fail: 'Qualcosa è andato storto. Riprova, per favore.' },
      nl: { sending: 'Bezig met verzenden…', ok: 'Verzonden. Bedankt.', needMessage: 'Schrijf je bericht.', short: 'Schrijf wat meer, alsjeblieft.', needEmail: 'Vul je e-mailadres in, dan kunnen we antwoorden.', email: 'Dat e-mailadres lijkt niet te kloppen.', limit: 'Te veel berichten. Probeer het later opnieuw.', fail: 'Er ging iets mis. Probeer het opnieuw.' },
      tr: { sending: 'Gönderiliyor…', ok: 'Gönderildi. Teşekkürler.', needMessage: 'Mesajınızı yazın.', short: 'Lütfen biraz daha uzun yazın.', needEmail: 'Size yanıt verebilmemiz için e-posta adresinizi girin.', email: 'E-posta adresi yanlış görünüyor.', limit: 'Çok fazla mesaj. Daha sonra tekrar deneyin.', fail: 'Bir şeyler ters gitti. Lütfen tekrar deneyin.' }
    };
    function say(kind, text) { status.textContent = text; status.className = 'cstatus' + (kind ? ' ' + kind : ''); }
    function fieldError(el, text) {
      document.getElementById(el.id + 'Err').textContent = text || '';
      if (text) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
    }
    var btnHtml = btn.innerHTML;
    var btnIcon = btn.querySelector('svg') ? btn.querySelector('svg').outerHTML : '';
    function setBusy(on, label) {
      busy = on;
      btn.disabled = on;
      bar.hidden = !on;
      if (on) form.setAttribute('aria-busy', 'true'); else form.removeAttribute('aria-busy');
      btn.innerHTML = on && label ? btnIcon + '<span>' + label + '</span>' : btnHtml;
    }
    [form.email, form.message].forEach(function (el) {
      el.addEventListener('input', function () { fieldError(el, ''); });
    });
    function send(m, body) {
      var ctl = 'AbortController' in window ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 15000);
      fetch('/api/contact', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(body),
        signal: ctl ? ctl.signal : undefined
      }).then(function (r) {
        return r.json().catch(function () { return null; }).then(function (j) { return { s: r.status, ok: !!(j && j.ok), code: j && j.error }; });
      }).then(function (x) {
        if (x.s === 200 && x.ok) { say('ok', m.ok); form.reset(); opened = Date.now(); return; }
        say('', '');
        if (x.code === 'email_required' || x.code === 'email_invalid') { fieldError(form.email, x.code === 'email_required' ? m.needEmail : m.email); form.email.focus(); }
        else if (x.code === 'message_short') { fieldError(form.message, m.short); form.message.focus(); }
        else if (x.s === 429) say('err', m.limit);
        else say('err', m.fail);
      }).catch(function () {
        say('err', m.fail);
      }).then(function () {
        clearTimeout(timer);
        setBusy(false);
        if (document.activeElement === document.body) btn.focus();
      });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      var m = msgs[root.getAttribute('data-lang')] || msgs.en;
      var email = form.email.value.trim();
      var message = form.message.value.trim();
      var emailErr = !email ? m.needEmail : !emailRe.test(email) ? m.email : '';
      var messageErr = !message ? m.needMessage : message.length < 10 ? m.short : '';
      fieldError(form.email, emailErr);
      fieldError(form.message, messageErr);
      if (emailErr || messageErr) { say('', ''); (emailErr ? form.email : form.message).focus(); return; }
      setBusy(true, m.sending);
      say('', m.sending);
      var wait = Math.max(0, 2600 - (Date.now() - opened));
      setTimeout(function () {
        send(m, { name: form.name.value, email: email, message: message, website: form.website.value, elapsed: Date.now() - opened });
      }, wait);
    });
  }

  document.querySelectorAll('.langs a').forEach(function (a) {
    a.addEventListener('click', function () { put('langHint', 'off'); });
  });
  var COUNTRY_LANG = {
    IR: 'fa', AF: 'fa', TJ: 'fa',
    DE: 'de', AT: 'de', CH: 'de', LI: 'de',
    FR: 'fr', LU: 'fr', MC: 'fr', SN: 'fr', CI: 'fr', ML: 'fr', BF: 'fr', NE: 'fr', TG: 'fr', BJ: 'fr', GA: 'fr', CG: 'fr', CD: 'fr', CM: 'fr', MG: 'fr', HT: 'fr',
    ES: 'es', MX: 'es', AR: 'es', CO: 'es', CL: 'es', PE: 'es', VE: 'es', EC: 'es', GT: 'es', CU: 'es', BO: 'es', DO: 'es', HN: 'es', PY: 'es', SV: 'es', NI: 'es', CR: 'es', PA: 'es', UY: 'es', PR: 'es', AD: 'es',
    IT: 'it', SM: 'it', VA: 'it',
    NL: 'nl', BE: 'nl', SR: 'nl', CW: 'nl', AW: 'nl', SX: 'nl',
    TR: 'tr', AZ: 'tr', TM: 'tr'
  };
  var MULTI = { BE: ['nl', 'fr', 'de'], CH: ['de', 'fr', 'it'], LU: ['fr', 'de'] };
  var HINT = {
    en: ['This page is also in English.', 'View in English', 'Close'],
    fa: ['این صفحه به فارسی هم هست.', 'نمایش به فارسی', 'بستن'],
    de: ['Diese Seite gibt es auch auf Deutsch.', 'Auf Deutsch ansehen', 'Schließen'],
    fr: ['Cette page existe aussi en français.', 'Voir en français', 'Fermer'],
    es: ['Esta página también está en español.', 'Ver en español', 'Cerrar'],
    it: ['Questa pagina è disponibile anche in italiano.', 'Vedi in italiano', 'Chiudi'],
    nl: ['Deze pagina is er ook in het Nederlands.', 'Bekijk in het Nederlands', 'Sluiten'],
    tr: ['Bu sayfa Türkçe olarak da var.', 'Türkçe görüntüle', 'Kapat']
  };
  function twin(lang) {
    var l = document.querySelector('link[rel="alternate"][hreflang="' + lang + '"]');
    if (!l) return null;
    try { var u = new URL(l.href); return u.pathname + location.search + location.hash; } catch (e) { return null; }
  }
  function nearLang(country) {
    var prefs = (navigator.languages || [navigator.language || '']).map(function (x) { return String(x).toLowerCase().split('-')[0]; });
    var multi = MULTI[country];
    if (multi) for (var i = 0; i < prefs.length; i++) if (multi.indexOf(prefs[i]) >= 0) return prefs[i];
    if (COUNTRY_LANG[country]) return COUNTRY_LANG[country];
    for (var j = 0; j < prefs.length; j++) if (HINT[prefs[j]]) return prefs[j];
    return 'en';
  }
  function showHint(want) {
    var cur = root.getAttribute('data-lang') || 'en';
    if (want === cur || get('langHint') === 'off' || !HINT[want]) return;
    var href = twin(want);
    if (!href) return;
    var t = HINT[want];
    var bar = document.createElement('aside');
    bar.className = 'langhint';
    bar.lang = want;
    bar.dir = want === 'fa' ? 'rtl' : 'ltr';
    bar.setAttribute('aria-label', t[1]);
    var p = document.createElement('p');
    p.textContent = t[0];
    var a = document.createElement('a');
    a.href = href;
    a.hreflang = want;
    a.textContent = t[1];
    a.addEventListener('click', function () { put('langHint', 'off'); });
    var x = document.createElement('button');
    x.type = 'button';
    x.setAttribute('aria-label', t[2]);
    x.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
    x.addEventListener('click', function () { put('langHint', 'off'); bar.remove(); root.classList.remove('langhint-on'); root.style.removeProperty('--hintH'); });
    bar.appendChild(p); bar.appendChild(a); bar.appendChild(x);
    document.body.appendChild(bar);
    root.classList.add('langhint-on');
    var size = function () { root.style.setProperty('--hintH', bar.offsetHeight + 'px'); };
    size();
    if (window.ResizeObserver) new ResizeObserver(size).observe(bar);
  }
  if (window.fetch) {
    fetch('/cdn-cgi/trace', { cache: 'no-store' }).then(function (r) { return r.ok ? r.text() : ''; }).then(function (txt) {
      var kv = {};
      txt.split('\n').forEach(function (line) { var i = line.indexOf('='); if (i > 0) kv[line.slice(0, i)] = line.slice(i + 1).trim(); });
      var country = /^[A-Z]{2}$/.test(kv.loc || '') && kv.loc !== 'XX' && kv.loc !== 'T1' ? kv.loc : '';
      showHint(nearLang(country));
    }).catch(function () {});
  }

  (function () {
    var nav = document.querySelector('.nav');
    var btn = nav && nav.querySelector('.menu-btn');
    if (!btn) return;
    var set = function (open) {
      nav.classList.toggle('menu-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    btn.addEventListener('click', function () { set(!nav.classList.contains('menu-open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('menu-open')) { set(false); btn.focus(); } });
    document.addEventListener('click', function (e) { if (nav.classList.contains('menu-open') && !nav.contains(e.target)) set(false); });
    var wide = window.matchMedia('(min-width: 961px)');
    var onWide = function (m) { if (m.matches) set(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
  })();

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();
