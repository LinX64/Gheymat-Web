(function () {
  var root = document.documentElement;
  root.classList.add('js');
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var names = { en: 'English', fa: 'فارسی' };
  var themeNames = { en: { system: 'System', dark: 'Dark', light: 'Light' }, fa: { system: 'سیستم', dark: 'تیره', light: 'روشن' } };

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
  function setLang(l) {
    if (l !== 'fa') l = 'en';
    root.setAttribute('data-lang', l);
    root.setAttribute('lang', l);
    root.setAttribute('dir', l === 'fa' ? 'rtl' : 'ltr');
    put('lang', l);
    mark('[data-lang-set]', 'data-lang-set', l);
    var cur = document.getElementById('langCur');
    if (cur) cur.textContent = names[l];
    setTheme(get('theme') || 'system');
  }
  var guess = (navigator.language || '').toLowerCase().indexOf('fa') === 0 ? 'fa' : 'en';
  setTheme(get('theme') || 'system');
  setLang(get('lang') || guess);

  document.querySelectorAll('[data-theme-set]').forEach(function (b) {
    b.addEventListener('click', function () { setTheme(b.getAttribute('data-theme-set')); var d = b.closest('details'); if (d) d.open = false; });
  });
  document.querySelectorAll('[data-lang-set]').forEach(function (b) {
    b.addEventListener('click', function () { setLang(b.getAttribute('data-lang-set')); var d = b.closest('details'); if (d) d.open = false; });
  });
  document.addEventListener('click', function (e) {
    document.querySelectorAll('details.dd[open]').forEach(function (d) { if (!d.contains(e.target)) d.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.querySelectorAll('details.dd[open]').forEach(function (d) { d.open = false; });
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
      fa: { sending: 'در حال ارسال…', ok: 'ارسال شد. سپاس.', short: 'کمی بیشتر بنویسید.', email: 'ایمیل درست نیست.', fast: 'کمی صبر کنید و دوباره بفرستید.', limit: 'پیام‌های زیاد. بعداً دوباره تلاش کنید.', fail: 'ارسال نشد. بعداً دوباره تلاش کنید.' }
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var l = root.getAttribute('data-lang') === 'fa' ? 'fa' : 'en';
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

  var faqAll = document.getElementById('faqAll');
  function openFaq() { if (faqAll && location.hash === '#faq') faqAll.open = true; }
  openFaq(); window.addEventListener('hashchange', openFaq);
  document.querySelectorAll('a[href$="#faq"]').forEach(function (a) { a.addEventListener('click', function () { if (faqAll) faqAll.open = true; }); });

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  items.forEach(function (e) { io.observe(e); });
})();
