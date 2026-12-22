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
    document.querySelectorAll('meta[name="theme-color"]').forEach(function (m) {
      if (!m.hasAttribute('data-auto')) m.setAttribute('data-auto', m.content);
      m.content = t === 'dark' ? '#0a0a0b' : t === 'light' ? '#ffffff' : m.getAttribute('data-auto');
    });
    mark('[data-theme-set]', 'data-theme-set', t);
    document.querySelectorAll('[data-theme-set]').forEach(function (b) { b.tabIndex = b.getAttribute('data-theme-set') === t ? 0 : -1; });
    try { sessionStorage.setItem('theme', t); } catch (e) {}
  }
  setTheme(root.getAttribute('data-theme'));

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
    TR: 'tr', AZ: 'tr', TM: 'tr'
  };
  var MULTI = { CH: ['de'], LU: ['de'] };
  var HINT = {
    en: ['This page is also in English.', 'View in English', 'Close'],
    fa: ['این صفحه به فارسی هم هست.', 'نمایش به فارسی', 'بستن'],
    de: ['Diese Seite gibt es auch auf Deutsch.', 'Auf Deutsch ansehen', 'Schließen'],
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

  document.querySelectorAll('.rconv').forEach(function (box) {
    var input = box.querySelector('input'), out = box.querySelector('output'), rate = Number(box.getAttribute('data-rate'));
    var format = new Intl.NumberFormat(document.documentElement.lang === 'fa' ? 'fa-IR' : document.documentElement.lang, { maximumFractionDigits: 0 });
    input.addEventListener('input', function () { out.textContent = format.format(Math.max(0, Number(input.value) || 0) * rate); });
  });

  var hc = document.getElementById('hc');
  if (hc) (function () {
    var lang = root.lang || 'en', fa = lang === 'fa', real = JSON.parse(hc.getAttribute('data-series') || 'null'), END = real ? real[real.length - 1][1] : 265200, W = 560, H = 262, X1 = 546;
    var P = {
      '1D': { n: 96, span: 864e5, a: 262830, vol: .006, t: 1 },
      '1W': { n: 84, span: 6048e5, a: 259300, vol: .012 },
      '1M': { n: 60, span: 2592e6, a: 268500, vol: .02 },
      '3M': { n: 90, span: 7776e6, a: 249800, vol: .035 },
      '1Y': { n: 120, span: 31536e6, a: 191000, vol: .08, y: 1 },
      'All': { n: 150, span: 252288e6, a: 7900, vol: .25, y: 1 }
    };
    var el = function (id) { return document.getElementById(id); };
    var ln = el('hcLn'), ar = el('hcAr'), cl = el('hcCl'), dot = el('hcDot'), tip = el('hcTip'), ch = el('hcCh'), say = el('hcSay');
    var chips = hc.querySelectorAll('.hc-chips button'), ax = el('hcAx').children;
    var now = Date.now(), cur = real ? '1M' : '1D', ser = {}, idx = -1, endY = 0, loc = fa ? 'fa' : lang;
    function fmt(o) { try { return new Intl.DateTimeFormat(loc, o).format.bind(new Intl.DateTimeFormat(loc, o)); } catch (e) { return String; } }
    var fT = fmt({ hour: '2-digit', minute: '2-digit', hour12: false });
    var fD = fmt({ day: 'numeric', month: 'short' });
    var fDT = fmt({ day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false });
    var fM = fmt({ month: 'short', year: 'numeric' });
    function num(v, d) {
      var s = Math.abs(v).toLocaleString('en-US', { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 });
      return fa ? s.replace(/\d/g, function (c) { return '\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9'.charAt(c); }).replace(/,/g, '\u066c').replace('.', '\u066b') : s;
    }
    function sgn(v) { return v < 0 ? '\u2212' : '+'; }
    function since(k) {
      var from = Date.parse(real[real.length - 1][0]) - P[k].span;
      return real.filter(function (x) { return Date.parse(x[0]) >= from; });
    }
    function time(k, i) { return real ? Date.parse(since(k)[i][0]) : now - P[k].span * (1 - i / (P[k].n - 1)); }
    function build(k) {
      if (real) return since(k).map(function (x) { return x[1]; });
      var p = P[k], seed = 7 + k.length * 131 + k.charCodeAt(0), w = 0, ws = [], i, t;
      function rnd() { seed = (seed + 0x6D2B79F5) | 0; t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
      for (i = 0; i < p.n; i++) { ws.push(w); w += (rnd() + rnd() + rnd() - 1.5) * 2 * p.vol / Math.sqrt(p.n); }
      var wl = ws[p.n - 1];
      return ws.map(function (x, j) { var f = j / (p.n - 1); return p.a * Math.pow(END / p.a, f) * Math.exp(x - wl * f); });
    }
    function when(k, i) {
      var p = P[k], d = time(k, i);
      return k === '1D' ? fDT(d) : p.y ? fM(d) : fD(d);
    }
    function pos(v, lo, hi) { return 40 + (1 - (v - lo) / (hi - lo)) * (H - 56); }
    function show(k, announce) {
      var p = P[k], s = ser[k] || (ser[k] = build(k)), lo = Math.min.apply(0, s), hi = Math.max.apply(0, s), d = '', i;
      cur = k; idx = -1; hide(); el('hcPx').textContent = num(END);
      for (i = 0; i < s.length; i++) d += (i ? 'L' : 'M') + (i / (s.length - 1) * X1).toFixed(1) + ' ' + pos(s[i], lo, hi).toFixed(1);
      ln.setAttribute('d', d);
      ar.setAttribute('d', d + 'L' + X1 + ' ' + H + 'L0 ' + H + 'Z');
      endY = pos(END, lo, hi).toFixed(1); dot.setAttribute('cx', X1); dot.setAttribute('cy', endY);
      var diff = END - s[0], pct = diff / s[0] * 100;
      hc.setAttribute('data-dir', diff < 0 ? 'dn' : 'up');
      el('hcPct').textContent = num(pct, Math.abs(pct) < 100 ? 1 : 0) + (fa ? '\u066a' : '%');
      el('hcAbs').textContent = sgn(diff) + num(diff);
      hc.querySelectorAll('.pl').forEach(function (e) { e.hidden = e.getAttribute('data-p') !== k; });
      [.28, .64, .93].forEach(function (f, j) { var i2 = Math.round(f * (s.length - 1)); ax[j].textContent = k === '1D' ? fT(time(k, i2)) : when(k, i2); });
      el('hcPulse').setAttribute('cx', X1); el('hcPulse').setAttribute('cy', endY);
      chips.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-p') === k ? 'true' : 'false'); });
      hc.classList.remove('go'); void hc.offsetWidth; hc.classList.add('go');
      if (announce) say.textContent = el('hcPx').textContent + ' ' + hc.querySelector('.hc-tm').textContent + (fa ? '\u060c ' : ', ') + sgn(diff) + num(diff) + ' (' + el('hcPct').textContent + ') ' + hc.querySelector('.pl:not([hidden])').textContent;
    }
    function hide() { cl.toggleAttribute('hidden', true); tip.hidden = true; }
    function scrub(i, announce) {
      var s = ser[cur], n = s.length, lo = Math.min.apply(0, s), hi = Math.max.apply(0, s), x = i / (n - 1) * X1;
      idx = i;
      cl.setAttribute('d', 'M' + x + ' 36V' + H);
      dot.setAttribute('cx', x); dot.setAttribute('cy', pos(s[i], lo, hi).toFixed(1));
      tip.textContent = num(s[i]) + ' \u00b7 ' + when(cur, i);
      tip.style.left = Math.min(78, Math.max(22, x / W * 100)) + '%';
      cl.toggleAttribute('hidden', false); tip.hidden = false;
      if (announce) say.textContent = tip.textContent;
    }
    function at(e) { var r = ch.getBoundingClientRect(), n = ser[cur].length; return Math.round(Math.min(1, Math.max(0, (e.clientX - r.left) / r.width * W / X1)) * (n - 1)); }
    function reset() { idx = -1; hide(); dot.setAttribute('cx', X1); dot.setAttribute('cy', endY); }
    ch.addEventListener('pointermove', function (e) { scrub(at(e)); });
    ch.addEventListener('pointerdown', function (e) { scrub(at(e)); });
    ch.addEventListener('pointerleave', reset);
    ch.addEventListener('pointerup', function (e) { if (e.pointerType !== 'mouse') reset(); });
    ch.addEventListener('pointercancel', reset);
    ch.addEventListener('blur', reset);
    ch.addEventListener('keydown', function (e) {
      var n = ser[cur].length, k = e.key, i = idx < 0 ? n - 1 : idx;
      if (k === 'ArrowLeft') i--; else if (k === 'ArrowRight') i++; else if (k === 'Home') i = 0; else if (k === 'End') i = n - 1; else if (k === 'Escape') { reset(); return; } else return;
      e.preventDefault(); scrub(Math.min(n - 1, Math.max(0, i)), true);
    });
    chips.forEach(function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-p'), true); }); });
    function plain(t) {
      return Number(t.replace(/[\u06f0-\u06f9]/g, function (c) { return c.charCodeAt(0) - 1776; }).replace(/\u066b/g, '.').replace(/[^0-9.]/g, ''));
    }
    function node(tag, cls, text) {
      var n = document.createElement(tag);
      if (cls) n.className = cls;
      if (text) n.textContent = text;
      return n;
    }
    function flag(svg) {
      var c = svg.cloneNode(true);
      c.querySelectorAll('clipPath').forEach(function (x) { x.remove(); });
      c.querySelectorAll('[clip-path]').forEach(function (x) { x.removeAttribute('clip-path'); });
      c.classList.add('hc-rnd');
      return c;
    }
    var rows = Array.prototype.map.call(hc.querySelectorAll('.hc-mk .hc-row'), function (r) {
      var i = r.querySelector('.hc-pr i'), price = r.querySelector('.hc-pr b').textContent;
      return { name: r.querySelector('.hc-nm b').textContent.trim(), code: r.querySelector('.hc-nm > span').textContent.trim(), usd: price.indexOf('$') > -1, price: plain(price), change: (i.classList.contains('d') ? -1 : 1) * plain(i.textContent), text: i.textContent.trim(), flag: r.querySelector('.hc-fl') };
    });
    function badge(r) { return node('i', r.change < 0 ? 'd' : 'u', (r.change < 0 ? '\u25bc ' : '\u25b2 ') + r.text); }

    el('hcBrief').textContent = hc.querySelector('.hc-bt > span').textContent;
    ['USD', '18K', 'EUR'].forEach(function (code) {
      rows.forEach(function (r) {
        if (r.code !== code) return;
        var b = badge(r); b.textContent += ' ' + r.code; el('hcGc').appendChild(b);
      });
    });
    rows.slice().sort(function (a, b) { return b.change - a.change; }).slice(0, 8).forEach(function (r) {
      var c = node('span');
      c.appendChild(flag(r.flag)); c.appendChild(node('b', '', r.name)); c.appendChild(badge(r));
      el('hcMv').appendChild(c);
    });

    var filter = el('hcFilter'), secs = Array.prototype.slice.call(hc.querySelectorAll('.hc-mk .hc-sec'));
    function pick(sec) {
      var on = !sec;
      Array.prototype.forEach.call(secs[0].parentNode.children, function (c) {
        if (c === filter || c.classList.contains('hc-fh')) return;
        if (sec && c.classList.contains('hc-sec')) on = c === sec;
        c.hidden = !on;
      });
      Array.prototype.forEach.call(filter.children, function (b, j) { b.setAttribute('aria-pressed', (sec ? secs[j - 1] === sec : j === 0) ? 'true' : 'false'); });
    }
    [null].concat(secs).forEach(function (sec) {
      var b = node('button', '', sec ? sec.textContent : { fa: '\u0647\u0645\u0647', de: 'Alle', tr: 'T\u00fcm\u00fc' }[lang] || 'All');
      b.type = 'button';
      b.addEventListener('click', function () { pick(sec); });
      filter.appendChild(b);
    });
    if (secs.length) pick(null);

    var amt = el('hcAmt'), out = el('hcOut');
    var targets = rows.filter(function (r) { return !r.usd && r.price; }).map(function (r) {
      var line = node('div', 'hc-row m'), label = node('span', 'hc-nm'), value = node('b');
      label.appendChild(node('b', '', r.name)); label.appendChild(node('span', '', r.code));
      line.appendChild(flag(r.flag)); line.appendChild(label); line.appendChild(value); out.appendChild(line);
      return { price: r.price, value: value };
    });
    function convert(v) {
      amt.value = v ? num(v) : '';
      targets.forEach(function (t) { var q = v / t.price; t.value.textContent = num(q, q >= 100 || !q ? 0 : q >= 1 ? 2 : 4); });
    }
    amt.addEventListener('input', function () { convert(Math.min(1e12, plain(amt.value))); });
    [1e6, 5e6, 1e7, 5e7, 1e8, 5e8].forEach(function (v) {
      var b = node('button', '', num(v));
      b.type = 'button';
      b.addEventListener('click', function () { convert(v); });
      el('hcQuick').appendChild(b);
    });
    convert(1e8);

    var tabs = hc.querySelectorAll('.hc-tabs button'), views = hc.querySelectorAll('.hc-v');
    tabs.forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-v');
        views.forEach(function (x) { x.hidden = x.getAttribute('data-v') !== v; });
        tabs.forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        hc.scrollTop = 0;
      });
    });

    show(cur);
    hc.parentNode.classList.add('live-on');
  })();

  var fmt = new Intl.NumberFormat(document.documentElement.lang);
  function countUp(el) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var to = Number(el.getAttribute('data-to')), t0 = performance.now();
    el.style.minWidth = el.getBoundingClientRect().width + 'px';
    requestAnimationFrame(function step(now) {
      var p = Math.min(1, (now - t0) / 900);
      el.textContent = fmt.format(p < 1 ? Math.round(to * (1 - Math.pow(1 - p, 3))) : to);
      if (p < 1) requestAnimationFrame(step); else el.style.minWidth = '';
    });
  }

  var items = document.querySelectorAll('.reveal, .cnt[data-to]');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      if (e.target.hasAttribute('data-to')) countUp(e.target); else e.target.classList.add('in');
      io.unobserve(e.target);
    });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();

(function () {
  var fan = document.querySelector('.fan');
  if (!fan || !window.matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)').matches) return;
  var phones = fan.querySelectorAll('.phone');
  var ticking = false;
  function move() {
    ticking = false;
    var r = fan.getBoundingClientRect();
    var p = Math.max(-1, Math.min(1, (window.innerHeight / 2 - (r.top + r.height / 2)) / window.innerHeight));
    phones.forEach(function (ph) { ph.style.translate = '0 ' + (p * (ph.classList.contains('c') ? 12 : 24)).toFixed(1) + 'px'; });
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(move); } }, { passive: true });
  move();
})();
(function () {
  var dlg = document.getElementById('dlDlg');
  var open = document.getElementById('dlOpen');
  if (!dlg || !open || !dlg.showModal) return;
  var wide = window.matchMedia('(min-width: 961px)');
  open.addEventListener('click', function (e) {
    if (!wide.matches) return;
    e.preventDefault();
    dlg.showModal();
    dlg.focus();
  });
  dlg.addEventListener('click', function (e) {
    if (e.target === dlg) dlg.close();
  });
  dlg.querySelector('[data-dlg-close]').addEventListener('click', function () {
    dlg.close();
  });
})();
