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
      var locked = !!nav.querySelector(':focus-visible') || (dd && dd.open);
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

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();
