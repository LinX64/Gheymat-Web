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
      if (d.open) document.querySelectorAll('details.dd[open]').forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  var form = document.getElementById('contactForm');
  if (form) {
    var opened = Date.now();
    var status = document.getElementById('cStatus');
    var msgs = {
      en: { sending: 'Sending…', ok: 'Sent. Thank you.', short: 'Please write a little more.', email: 'That email looks wrong.', fast: 'Please wait a moment and send again.', limit: 'Too many messages. Try again later.', fail: 'Could not send. Try again later.' },
      fa: { sending: 'در حال ارسال…', ok: 'ارسال شد. سپاس.', short: 'کمی بیشتر بنویسید.', email: 'ایمیل درست نیست.', fast: 'کمی صبر کنید و دوباره بفرستید.', limit: 'پیام‌های زیاد. بعداً دوباره تلاش کنید.', fail: 'ارسال نشد. بعداً دوباره تلاش کنید.' },
      de: { sending: 'Wird gesendet…', ok: 'Gesendet. Danke dir.', short: 'Schreib bitte etwas mehr.', email: 'Die E-Mail-Adresse sieht falsch aus.', fast: 'Warte kurz und sende es dann noch einmal.', limit: 'Zu viele Nachrichten. Versuch es später noch einmal.', fail: 'Senden fehlgeschlagen. Versuch es später noch einmal.' },
      fr: { sending: 'Envoi en cours…', ok: 'Envoyé. Merci.', short: 'Écris un peu plus, s\'il te plaît.', email: 'Cette adresse e-mail semble incorrecte.', fast: 'Attends un instant puis renvoie-le.', limit: 'Trop de messages. Réessaie plus tard.', fail: 'Envoi impossible. Réessaie plus tard.' },
      es: { sending: 'Enviando…', ok: 'Enviado. Gracias.', short: 'Escribe un poco más, por favor.', email: 'Ese correo electrónico parece incorrecto.', fast: 'Espera un momento y vuelve a enviarlo.', limit: 'Demasiados mensajes. Inténtalo más tarde.', fail: 'No se pudo enviar. Inténtalo más tarde.' },
      it: { sending: 'Invio in corso…', ok: 'Inviato. Grazie.', short: 'Scrivi un po\' di più, per favore.', email: 'Questo indirizzo email sembra sbagliato.', fast: 'Attendi un momento e invia di nuovo.', limit: 'Troppi messaggi. Riprova più tardi.', fail: 'Invio non riuscito. Riprova più tardi.' },
      nl: { sending: 'Bezig met verzenden…', ok: 'Verzonden. Bedankt.', short: 'Schrijf wat meer, alsjeblieft.', email: 'Dat e-mailadres lijkt niet te kloppen.', fast: 'Wacht even en stuur het opnieuw.', limit: 'Te veel berichten. Probeer het later opnieuw.', fail: 'Verzenden mislukt. Probeer het later opnieuw.' },
      tr: { sending: 'Gönderiliyor…', ok: 'Gönderildi. Teşekkürler.', short: 'Lütfen biraz daha uzun yazın.', email: 'E-posta adresi yanlış görünüyor.', fast: 'Lütfen biraz bekleyip yeniden gönderin.', limit: 'Çok fazla mesaj. Daha sonra tekrar deneyin.', fail: 'Gönderilemedi. Daha sonra tekrar deneyin.' }
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var l = root.getAttribute('data-lang') || 'en';
      if (!msgs[l]) l = 'en';
      var btn = document.getElementById('cSend');
      status.textContent = msgs[l].sending;
      btn.disabled = true;
      fetch('/api/contact', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ name: form.name.value, email: form.email.value, message: form.message.value, website: form.website.value, elapsed: Date.now() - opened })
      }).then(function (r) { return r.json().then(function (j) { return { s: r.status, j: j }; }); }).then(function (x) {
        if (x.s === 200) { status.textContent = msgs[l].ok; form.reset(); opened = Date.now(); }
        else if (x.j && x.j.error === 'message_short') status.textContent = msgs[l].short;
        else if (x.j && x.j.error === 'email_invalid') status.textContent = msgs[l].email;
        else if (x.j && x.j.error === 'too_fast') status.textContent = msgs[l].fast;
        else if (x.s === 429) status.textContent = msgs[l].limit;
        else status.textContent = msgs[l].fail;
      }).catch(function () { status.textContent = msgs[l].fail; }).then(function () { btn.disabled = false; });
    });
  }

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();

(function () {
  var hero = document.querySelector(".hero");
  if (!hero || !window.matchMedia("(hover: hover) and (pointer: fine)").matches || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var tx = 0, ty = 0, x = 0, y = 0, raf = 0, started = false;
  function step() {
    x += (tx - x) * 0.12; y += (ty - y) * 0.12;
    hero.style.setProperty("--gx", x.toFixed(1) + "px"); hero.style.setProperty("--gy", y.toFixed(1) + "px");
    raf = Math.abs(tx - x) + Math.abs(ty - y) > 0.5 ? requestAnimationFrame(step) : 0;
  }
  hero.addEventListener("pointermove", function (e) {
    var b = hero.getBoundingClientRect(); tx = e.clientX - b.left; ty = e.clientY - b.top;
    if (!started) { started = true; x = tx; y = ty; }
    hero.style.setProperty("--go", "1");
    if (!raf) raf = requestAnimationFrame(step);
  });
  hero.addEventListener("pointerleave", function () { hero.style.setProperty("--go", "0"); });
})();
