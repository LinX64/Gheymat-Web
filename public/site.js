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
    var lang = root.lang || 'en', fa = lang === 'fa', loc = fa ? 'fa' : lang;
    var real = JSON.parse(hc.getAttribute('data-series')), END = real[real.length - 1][1];
    var DAYS = { '1W': 7, '1M': 30, '3M': 90, '1Y': 366 }, W = 440, X1 = 430, TOP = 22, BOTTOM = 182;
    var el = function (id) { return document.getElementById(id); };
    var all = function (s) { return Array.prototype.slice.call(hc.querySelectorAll(s)); };
    var ln = el('hcLn'), ar = el('hcAr'), cl = el('hcCl'), dot = el('hcDot'), pulse = el('hcPulse'), tip = el('hcTip'), ch = el('hcCh'), say = el('hcSay');
    var chips = all('.p-per button'), ax = el('hcAx').children;
    var cur = '1M', pts = [], xy = [], idx = -1;
    function fmt(o) { o.timeZone = 'UTC'; var f = new Intl.DateTimeFormat(loc, o); return f.format.bind(f); }
    var fD = fmt({ day: 'numeric', month: 'short' }), fM = fmt({ month: 'short', year: 'numeric' });
    function when(i) { var d = Date.parse(pts[i][0]); return cur === '1Y' ? fM(d) : fD(d); }
    function num(v, d) {
      var s = Math.abs(v).toLocaleString('en-US', { maximumFractionDigits: d || 0 });
      return fa ? s.replace(/\d/g, function (c) { return String.fromCharCode(1776 + Number(c)); }).replace(/,/g, '\u066c').replace('.', '\u066b') : s;
    }
    function place(node, x, y) { node.setAttribute('cx', x); node.setAttribute('cy', y); }
    function mark(node, i) {
      var p = xy[i];
      node.style.left = p[0] / W * 100 + '%';
      node.style.top = 'calc(' + p[1] / 2 + '% - ' + (node.id === 'hcLow' ? -2 : 20) + ' * var(--u))';
      node.classList.toggle('end', p[0] > W / 2);
      node.querySelector('b').textContent = num(pts[i][1]);
    }
    function show(k, announce) {
      cur = k; idx = -1; hide();
      var from = Date.parse(real[real.length - 1][0]) - DAYS[k] * 864e5;
      pts = real.filter(function (x) { return Date.parse(x[0]) >= from; });
      if (pts.length < 2) pts = real.slice(-2);
      var values = pts.map(function (x) { return x[1]; }), lo = Math.min.apply(0, values), hi = Math.max.apply(0, values), n = pts.length;
      xy = values.map(function (v, i) { return [i / (n - 1) * X1, hi === lo ? (TOP + BOTTOM) / 2 : BOTTOM - (v - lo) / (hi - lo) * (BOTTOM - TOP)]; });
      var d = xy.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('');
      ln.setAttribute('d', d);
      ar.setAttribute('d', d + 'L' + X1 + ' 200L0 200Z');
      place(dot, X1, xy[n - 1][1]); place(pulse, X1, xy[n - 1][1]);
      var diff = END - values[0];
      hc.setAttribute('data-dir', diff < 0 ? 'dn' : 'up');
      el('hcPct').textContent = (diff < 0 ? '\u25bc ' : '\u25b2 ') + num(diff / values[0] * 100, 1) + (fa ? '\u066a' : '%');
      el('hcAbs').textContent = (diff < 0 ? '\u2212' : '+') + num(diff);
      all('.pl').forEach(function (e) { e.hidden = e.getAttribute('data-p') !== k; });
      mark(el('hcHigh'), values.indexOf(hi)); mark(el('hcLow'), values.indexOf(lo));
      [0, .5, 1].forEach(function (f, j) { ax[j].textContent = when(Math.round(f * (n - 1))); });
      chips.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-p') === k ? 'true' : 'false'); });
      hc.classList.remove('go'); void hc.offsetWidth; hc.classList.add('go');
      if (announce) say.textContent = el('hcPx').textContent + ', ' + el('hcPct').textContent;
    }
    function hide() { cl.toggleAttribute('hidden', true); tip.hidden = true; }
    function scrub(i, announce) {
      var p = xy[i];
      idx = i;
      cl.setAttribute('d', 'M' + p[0] + ' 0V200');
      place(dot, p[0], p[1]);
      tip.textContent = num(pts[i][1]) + ' \u00b7 ' + when(i);
      tip.style.left = Math.min(78, Math.max(22, p[0] / W * 100)) + '%';
      cl.toggleAttribute('hidden', false); tip.hidden = false;
      if (announce) say.textContent = tip.textContent;
    }
    function at(e) { var r = ch.getBoundingClientRect(); return Math.round(Math.min(1, Math.max(0, (e.clientX - r.left) / r.width * W / X1)) * (xy.length - 1)); }
    function reset() { idx = -1; hide(); place(dot, X1, xy[xy.length - 1][1]); }
    ch.addEventListener('pointermove', function (e) { scrub(at(e)); });
    ch.addEventListener('pointerdown', function (e) { scrub(at(e)); });
    ch.addEventListener('pointerleave', reset);
    ch.addEventListener('pointerup', function (e) { if (e.pointerType !== 'mouse') reset(); });
    ch.addEventListener('pointercancel', reset);
    ch.addEventListener('blur', reset);
    ch.addEventListener('keydown', function (e) {
      var n = xy.length, k = e.key, i = idx < 0 ? n - 1 : idx;
      if (k === 'ArrowLeft') i--; else if (k === 'ArrowRight') i++; else if (k === 'Home') i = 0; else if (k === 'End') i = n - 1; else if (k === 'Escape') { reset(); return; } else return;
      e.preventDefault(); scrub(Math.min(n - 1, Math.max(0, i)), true);
    });
    chips.forEach(function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-p'), true); }); });

    function press(list, on) { list.forEach(function (x) { x.setAttribute('aria-pressed', x === on ? 'true' : 'false'); }); }
    var tabs = all('.p-tabs button'), views = all('.p-v');
    function open(v) {
      views.forEach(function (x) { x.hidden = x.getAttribute('data-v') !== v; });
      press(tabs, tabs.filter(function (x) { return x.getAttribute('data-v') === v; })[0]);
      hc.scrollTop = 0;
    }
    tabs.forEach(function (b) { b.addEventListener('click', function () { open(b.getAttribute('data-v')); }); });
    all('[data-go]').forEach(function (b) { b.addEventListener('click', function () { open(b.getAttribute('data-go')); }); });

    var find = el('hcFind'), filters = all('.p-filter button'), lists = all('.p-list'), cat = '';
    function search() {
      var q = find.value.trim().toLocaleLowerCase(lang);
      find.nextElementSibling.hidden = !!find.value;
      lists.forEach(function (card) {
        var shown = 0;
        Array.prototype.forEach.call(card.querySelectorAll('.p-row'), function (r) {
          r.hidden = !!q && r.textContent.toLocaleLowerCase(lang).indexOf(q) < 0;
          if (!r.hidden) shown++;
        });
        card.hidden = !shown || (!!cat && card.getAttribute('data-cat') !== cat);
      });
    }
    find.addEventListener('input', search);
    filters.forEach(function (b) { b.addEventListener('click', function () { cat = b.getAttribute('data-cat'); press(filters, b); search(); }); });

    var ranges = all('.p-seg button');
    ranges.forEach(function (b) {
      b.addEventListener('click', function () {
        press(ranges, b);
        all('.p-mv').forEach(function (g) { g.hidden = g.getAttribute('data-range') !== b.getAttribute('data-range'); });
      });
    });

    var conv = el('hcConv'), amt = el('hcAmt'), out = el('hcOutput'), usd = Number(conv.getAttribute('data-usd')), from = 'toman';
    function digits(t) { return Math.min(1e12, Number(t.replace(/[\u06f0-\u06f9]/g, function (c) { return c.charCodeAt(0) - 1776; }).replace(/\u066b/g, '.').replace(from === 'usd' ? /[^0-9.]/g : /\D/g, '')) || 0); }
    function short(v) { return num(v, v >= 100 || !v ? 0 : v >= 1 ? 2 : 6); }
    function convert(v) {
      var toman = from === 'toman' ? v : v * usd;
      amt.value = v ? num(v, 2) : '';
      out.textContent = short(from === 'toman' ? v / usd : toman);
      all('.p-outs .p-row').forEach(function (r) { r.querySelector('.p-pr b').textContent = short(toman / Number(r.getAttribute('data-rate'))); });
    }
    amt.addEventListener('input', function () { var typed = amt.value; convert(digits(typed)); if (from === 'usd' && /[.\u066b]\d{0,2}$/.test(typed)) amt.value = typed; });
    all('.p-quick button').forEach(function (b) {
      b.addEventListener('click', function () { if (from !== 'toman') swap(); convert(Number(b.getAttribute('data-v'))); });
    });
    function swap() {
      from = from === 'toman' ? 'usd' : 'toman';
      all('#hcConv [data-u]').forEach(function (x) { x.hidden = x.getAttribute('data-u') !== from; });
    }
    el('hcSwap').addEventListener('click', function () { swap(); convert(from === 'usd' ? 100 : 100000000); });
    convert(100000000);

    hc.addEventListener('scroll', function () { hc.classList.toggle('scrolled', hc.scrollTop > 4); }, { passive: true });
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
