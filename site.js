(function () {
  var root = document.documentElement;
  root.classList.add('js');
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var themeNames = { en: { system: 'System', dark: 'Dark', light: 'Light' }, fa: { system: 'سیستم', dark: 'تیره', light: 'روشن' }, de: { system: 'System', dark: 'Dunkel', light: 'Hell' }, fr: { system: 'Système', dark: 'Sombre', light: 'Clair' }, es: { system: 'Sistema', dark: 'Oscuro', light: 'Claro' }, it: { system: 'Sistema', dark: 'Scuro', light: 'Chiaro' }, nl: { system: 'Systeem', dark: 'Donker', light: 'Licht' }, tr: { system: 'Sistem', dark: 'Koyu', light: 'Açık' } };

  function mark(sel, attr, value) {
    document.querySelectorAll(sel).forEach(function (b) { b.setAttribute('aria-checked', b.getAttribute(attr) === value ? 'true' : 'false'); });
  }
  function setTheme(t) {
    if (t === 'dark' || t === 'light') root.setAttribute('data-theme', t); else { root.removeAttribute('data-theme'); t = 'system'; }
    put('theme', t);
    mark('[data-theme-set]', 'data-theme-set', t);
    var l = root.getAttribute('data-lang') || 'en';
    var cur = document.getElementById('themeCur');
    if (cur) cur.textContent = themeNames[l][t];
  }
  setTheme(get('theme') || 'system');

  document.querySelectorAll('[data-theme-set]').forEach(function (b) {
    b.addEventListener('click', function () { setTheme(b.getAttribute('data-theme-set')); var d = b.closest('details'); if (d) d.open = false; });
  });
  document.addEventListener('click', function (e) {
    document.querySelectorAll('details.dd[open]').forEach(function (d) { if (!d.contains(e.target)) d.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.querySelectorAll('details.dd[open]').forEach(function (d) { d.open = false; var m = d.querySelector('summary'); if (m) m.focus(); });
  });
  document.querySelectorAll('details.dd').forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      document.querySelectorAll('details.dd[open]').forEach(function (o) { if (o !== d) o.open = false; });
      var first = d.querySelector('.menu [aria-checked="true"]') || d.querySelector('.menu button, .menu a');
      if (first) first.focus();
    });
    d.addEventListener('keydown', function (e) {
      var items = Array.prototype.slice.call(d.querySelectorAll('.menu button, .menu a'));
      var i = items.indexOf(document.activeElement);
      if (i < 0) return;
      var cols = d.id === 'ddLang' ? 2 : 1;
      var step = { ArrowDown: cols, ArrowUp: -cols, ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (root.dir === 'rtl' && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) step = -step;
      var next = e.key === 'Home' ? 0 : e.key === 'End' ? items.length - 1 : step ? Math.min(items.length - 1, Math.max(0, i + step)) : -1;
      if (next < 0) return;
      e.preventDefault();
      items[next].focus();
    });
  });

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
        strip.scrollBy({ left: dir * (card ? card.offsetWidth + 16 : 300) * 2, behavior: 'smooth' });
      });
    });
    strip.addEventListener('scroll', sync, { passive: true });
    sync();
  }
  var nav = document.querySelector('.nav');
  if (nav) {
    var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 4); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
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
    function setBusy(on) {
      busy = on;
      btn.disabled = on;
      bar.hidden = !on;
      if (on) form.setAttribute('aria-busy', 'true'); else form.removeAttribute('aria-busy');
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
      setBusy(true);
      say('', m.sending);
      var wait = Math.max(0, 2600 - (Date.now() - opened));
      setTimeout(function () {
        send(m, { name: form.name.value, email: email, message: message, website: form.website.value, elapsed: Date.now() - opened });
      }, wait);
    });
  }

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();
