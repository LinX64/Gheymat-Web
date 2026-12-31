(function () {
  var root = document.documentElement;
  root.classList.add('js');
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  var query = new URLSearchParams(location.search);
  var campaign = query.get('utm_campaign') || '';
  if (/^[\w-]{1,30}$/.test(campaign)) {
    var referrer = ['utm_source', 'utm_medium', 'utm_campaign'].filter(function (k) { return query.get(k); }).map(function (k) { return k + '=' + encodeURIComponent(query.get(k)); }).join('&');
    document.querySelectorAll('a[href^="https://apps.apple.com/"], a[href^="https://play.google.com/store/"]').forEach(function (a) {
      var url = new URL(a.href);
      if (url.hostname === 'apps.apple.com') url.searchParams.set('ct', campaign); else url.searchParams.set('referrer', referrer);
      a.href = url.href;
    });
  }

  var dark = window.matchMedia('(prefers-color-scheme: dark)');
  var themeBtn = document.getElementById('themeBtn');
  function isDark() { return root.hasAttribute('data-theme') ? root.getAttribute('data-theme') === 'dark' : dark.matches; }
  function press() { if (themeBtn) themeBtn.setAttribute('aria-pressed', String(isDark())); }
  function setTheme(t) {
    if (t === 'dark' || t === 'light') root.setAttribute('data-theme', t); else { root.removeAttribute('data-theme'); t = 'system'; }
    document.querySelectorAll('meta[name="theme-color"]').forEach(function (m) {
      if (!m.hasAttribute('data-auto')) m.setAttribute('data-auto', m.content);
      m.content = t === 'dark' ? '#0a0a0b' : t === 'light' ? '#f2f2f7' : m.getAttribute('data-auto');
    });
    press();
    try { sessionStorage.setItem('theme', t); } catch (e) {}
  }
  setTheme(root.getAttribute('data-theme'));

  if (themeBtn) themeBtn.addEventListener('click', function () {
    var next = !isDark();
    setTheme(next === dark.matches ? 'system' : next ? 'dark' : 'light');
  });
  if (dark.addEventListener) dark.addEventListener('change', press); else if (dark.addListener) dark.addListener(press);
  var nd = Array.prototype.slice.call(document.querySelectorAll('.ndd'));
  nd.forEach(function (d) {
    var sm = d.querySelector('summary');
    sm.setAttribute('aria-expanded', 'false');
    d.addEventListener('toggle', function () {
      sm.setAttribute('aria-expanded', d.open ? 'true' : 'false');
      if (!d.open) return;
      nd.forEach(function (o) { if (o !== d) o.open = false; });
    });
    d.addEventListener('focusout', function (e) { if (d.open && e.relatedTarget && !d.contains(e.relatedTarget)) d.open = false; });
  });
  document.addEventListener('click', function (e) { nd.forEach(function (d) { if (d.open && !d.contains(e.target)) d.open = false; }); });
  document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return; nd.forEach(function (d) { if (d.open) { e.preventDefault(); d.open = false; d.querySelector('summary').focus(); } }); });

  var nav = document.querySelector('.nav');
  var signedIn = false;
  try { signedIn = !!localStorage.getItem('gheymat-account'); } catch (e) { }
  var lng = root.getAttribute('data-lang') || 'en';
  if (nav && /^\/(?:(?:fa|de|tr)\/)?api(?:[-\/.]|$)/.test(location.pathname)) {
    var dash = document.createElement('a');
    dash.className = 'thm toDash' + (signedIn ? '' : ' toLogin');
    dash.href = (lng === 'en' ? '' : '/' + lng) + (signedIn ? '/account' : '/login');
    dash.innerHTML = '<svg class="gl" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg><span></span>';
    dash.lastChild.textContent = signedIn ? { fa: 'داشبورد', tr: 'Panel' }[lng] || 'Dashboard' : { fa: 'ورود', de: 'Anmelden', tr: 'Giriş' }[lng] || 'Sign in';
    nav.querySelector('.tools').prepend(dash);
    var links = nav.querySelector('.nav-links');
    if (links) {
      var item = dash.cloneNode(true);
      item.className = 'l navDash';
      item.firstChild.setAttribute('class', 'lu');
      links.prepend(item);
    }
  }
  if (nav) {
    var lastY = window.scrollY, turnY = lastY, down = true, ticking = false;
    var setHidden = function (hide) { nav.classList.toggle('nav-hidden', hide); };
    var update = function () {
      ticking = false;
      var y = Math.max(0, window.scrollY), h = nav.offsetHeight;
      var locked = !!nav.querySelector(':focus-visible') || nav.querySelector(".ndd[open]") || nav.classList.contains('menu-open');
      nav.classList.toggle('scrolled', y > 4);
      if (locked || y <= h) { setHidden(false); lastY = turnY = y; return; }
      if (y === lastY) return;
      if (y > lastY !== down) { down = !down; turnY = lastY; }
      if (Math.abs(y - turnY) >= (down ? 24 : 80)) setHidden(down);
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
    var emailRe = /^(?=.{6,120}$)(?=[^@]{1,64}@)[A-Za-z0-9_%+'-]+(\.[A-Za-z0-9_%+'-]+)*@([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+([A-Za-z]{2,63}|xn--[A-Za-z0-9-]{2,59})$/;
    var msgs = {
      en: { sending: 'Sending…', ok: 'Sent. Thank you.', needMessage: 'Write your message.', short: 'Please write a little more.', needEmail: 'Enter your email so we can reply.', email: 'That email looks wrong.', limit: 'Too many messages. Try again later.', fail: 'Something went wrong. Please try again, or write to support@gheymatapp.com.' },
      fa: { sending: 'در حال ارسال…', ok: 'فرستاده شد. ممنون.', needMessage: 'پیامت را بنویس.', short: 'کمی بیشتر بنویس.', needEmail: 'ایمیلت را بنویس تا جواب بدهیم.', email: 'ایمیل درست نیست.', limit: 'پیام‌ها زیاد شد. بعداً دوباره امتحان کن.', fail: 'مشکلی پیش آمد. دوباره امتحان کن یا به \u2066support@gheymatapp.com\u2069 بنویس.' },
      de: { sending: 'Wird gesendet…', ok: 'Gesendet. Danke dir.', needMessage: 'Schreib deine Nachricht.', short: 'Schreib bitte etwas mehr.', needEmail: 'Gib deine E-Mail-Adresse an, damit wir antworten können.', email: 'Die E-Mail-Adresse sieht falsch aus.', limit: 'Zu viele Nachrichten. Versuch es später noch einmal.', fail: 'Etwas ist schiefgelaufen. Bitte versuch es noch einmal oder schreib an support@gheymatapp.com.' },
      tr: { sending: 'Gönderiliyor…', ok: 'Gönderildi. Teşekkürler.', needMessage: 'Mesajınızı yazın.', short: 'Lütfen biraz daha uzun yazın.', needEmail: 'Size yanıt verebilmemiz için e-posta adresinizi girin.', email: 'E-posta adresi yanlış görünüyor.', limit: 'Çok fazla mesaj. Daha sonra tekrar deneyin.', fail: 'Bir şeyler ters gitti. Lütfen tekrar deneyin veya support@gheymatapp.com adresine yazın.' }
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
    a.addEventListener('click', function () { put('lang', a.lang); a.search = window.location.search; a.hash = window.location.hash; });
  });
  var COUNTRY_LANG = {
    IR: 'fa', AF: 'fa', TJ: 'fa',
    DE: 'de', AT: 'de', CH: 'de', LI: 'de',
    TR: 'tr', AZ: 'tr', TM: 'tr'
  };
  function twin(lang) {
    var l = document.querySelector('link[rel="alternate"][hreflang="' + lang + '"]');
    return l ? new URL(l.href).pathname + window.location.search + window.location.hash : '';
  }
  function open(lang) {
    var to = lang !== 'en' && twin(lang);
    if (to) window.location.replace(to);
  }
  var busyPage = /^\/api\/success/.test(window.location.pathname) || document.referrer.indexOf(window.location.origin + '/') === 0 || (document.getElementById('acRoot') && (window.location.hash || signedIn));
  if (lng === 'en' && !busyPage && !/bot|crawl|spider|lighthouse/i.test(navigator.userAgent)) {
    var mine = get('lang') || (get('langHint') === 'off' ? 'en' : '');
    var first = String(navigator.language || '').toLowerCase().split('-')[0];
    if (mine || /^(fa|de|tr)$/.test(first)) open(mine || first);
    else if (window.fetch) {
      fetch('/cdn-cgi/trace', { cache: 'no-store' }).then(function (r) { return r.ok ? r.text() : ''; }).then(function (txt) {
        open(COUNTRY_LANG[(/^loc=([A-Z]{2})$/m.exec(txt) || [])[1]] || 'en');
      }).catch(function () {});
    }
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
    nav.addEventListener('focusout', function (e) { if (e.relatedTarget && !nav.contains(e.relatedTarget)) set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('menu-open')) { set(false); btn.focus(); } });
    document.addEventListener('click', function (e) { if (nav.classList.contains('menu-open') && !nav.contains(e.target)) set(false); });
    var wide = window.matchMedia('(min-width: 961px)');
    var onWide = function (m) { if (m.matches) set(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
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
  var dlg = document.getElementById('dlDlg');
  var openers = document.querySelectorAll('#dlOpen, [data-dl]');
  if (!dlg || !openers.length || !dlg.showModal) return;
  var wide = window.matchMedia('(min-width: 961px)');
  openers.forEach(function (open) {
    open.addEventListener('click', function (e) {
      if (!wide.matches || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      dlg.showModal();
      dlg.focus();
    });
  });
  dlg.addEventListener('click', function (e) {
    if (e.target === dlg) dlg.close();
  });
  dlg.querySelector('[data-dlg-close]').addEventListener('click', function () {
    dlg.close();
  });
})();

(function () {
  if (!('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { e.target.classList.toggle('paint-on', e.isIntersecting); });
  });
  document.querySelectorAll('.paint:not(.paint-still), .h-stage').forEach(function (el) { io.observe(el); });
})();
