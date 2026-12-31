(function () {
  'use strict';
  var L = Math.max(0, ['en', 'fa', 'de', 'tr'].indexOf(document.documentElement.lang));
  var locale = ['en-US', 'fa-IR', 'de-DE', 'tr-TR'][L];
  var format = [0, 2, 6].reduce(function (all, d) { all[d] = new Intl.NumberFormat(locale, { maximumFractionDigits: d }); return all; }, {});
  var stamp = new Intl.DateTimeFormat(['en-GB', 'fa-IR', 'de-DE', 'tr-TR'][L], { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'Asia/Tehran' });
  var cards = [].slice.call(document.querySelectorAll('.cv'));
  if (!cards.length) return;

  function show(v) { return format[v === 0 || v >= 1000 ? 0 : v >= 1 ? 2 : 6].format(v); }
  function read(text) {
    var s = text.replace(/[۰-۹٠-٩]/g, function (c) { return c.charCodeAt(0) & 15; }).replace(/٬/g, '').replace(/٫/g, '.');
    s = L > 1 ? s.replace(/\./g, '').replace(/,/g, '.') : s.replace(/,/g, '');
    return Math.min(1e12, Number(s.replace(/[^\d.]/g, '')) || 0);
  }
  function halfTyped(text) { return (L > 1 ? /,\d{0,6}$/ : /[.٫][\d۰-۹]{0,6}$/).test(text); }

  function pasted(e) {
    var box = e.target, text = e.clipboardData ? e.clipboardData.getData('text').trim() : '';
    if (box.type !== 'text' || box.selectionStart > 0 || box.selectionEnd < box.value.length) return;
    if (!(L > 1 ? /^([0۰]?\.[\d۰-۹]+|[\d۰-۹,]+\.([\d۰-۹]{1,2}|[\d۰-۹]{4,}))$/ : /^([0۰]?,[\d۰-۹]+|[\d۰-۹.]+,([\d۰-۹]{1,2}|[\d۰-۹]{4,}))$/).test(text)) return;
    e.preventDefault();
    box.dataset.typed = '';
    box.value = L > 1 ? text.replace(/,/g, '').replace('.', ',') : text.replace(/\./g, '').replace(',', '.');
    box.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function sign(e) {
    var box = e.target, end = box.selectionStart, point = L > 1 ? /,/ : /[.٫]/, typed = box.dataset.typed, mark = L > 1 ? '.' : ',';
    if (box.value.length < 2) typed = box.dataset.typed = '';
    if (e.inputType === 'insertText' && typed === mark && end === box.value.length && /^[1-9۱-۹][\d۰-۹]{0,2}[.٫,][\d۰-۹]{3}$/.test(box.value)) {
      box.value = box.value.replace(point, '');
      box.dataset.typed = 'group' + mark;
      return;
    }
    if (e.inputType !== 'insertText' || !/^[.,٫]$/.test(e.data)) return;
    var head = box.value.slice(0, end - 1), tail = box.value.slice(end), add = ['.', '٫', ',', ','][L];
    if (!tail && typed && typed !== '٫' && point.test(head) && /^[1-9۱-۹][\d۰-۹]{0,2}[.٫,][\d۰-۹]{3}$/.test(head)) {
      head = head.replace(point, '');
      if (e.data === typed) {
        add = '';
        typed = box.dataset.typed = 'group' + e.data;
      }
    }
    if (point.test(head + tail) || typed === 'group' + e.data) add = '';
    if (add) box.dataset.typed = e.data;
    box.value = head + add + tail;
    box.setSelectionRange(head.length + add.length, head.length + add.length);
  }

  var all = cards.map(function (el) {
    var from = el.querySelector('[data-from]'), to = el.querySelector('[data-to]'), now = el.querySelector('[data-now]'), form = el.querySelector('.cv-form');
    var self = { el: el, price: Number(el.dataset.price), last: from };
    self.draw = function () {
      var back = self.last === to, v = read(self.last.value);
      (back ? from : to).value = show(back ? v / self.price : v * self.price);
      el.querySelectorAll('[data-amount]').forEach(function (b) { b.setAttribute('aria-pressed', String(Number(b.dataset.amount) === read(from.value))); });
      if (now) now.textContent = show(self.price);
    };
    [from, to].forEach(function (box) {
      box.addEventListener('input', function (e) {
        self.last = box;
        sign(e);
        if (box.selectionStart === box.value.length && !halfTyped(box.value)) box.value = box.value ? show(read(box.value)) : '';
        self.draw();
      });
      box.addEventListener('paste', pasted);
      box.addEventListener('blur', function () { box.dataset.typed = ''; if (box.value && self.last === box) box.value = format[6].format(read(box.value)); });
    });
    el.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      from.dataset.typed = to.dataset.typed = '';
      if (b.dataset.amount) { from.value = show(Number(b.dataset.amount)); self.last = from; }
      else { form.classList.toggle('swapped'); self.last = form.classList.contains('swapped') ? to : from; self.last.focus(); }
      self.draw();
    });
    from.value = show(read(from.value));
    self.draw();
    return self;
  });

  function figures(box, v, buy) {
    if (!box) return;
    box.querySelectorAll('[data-times]').forEach(function (e) { e.textContent = show(v * Number(e.dataset.times)); });
    var paired = !box.querySelector('[data-stat="buy"]') || buy > 0;
    box.querySelectorAll('[data-stat]').forEach(function (e) {
      var kind = e.dataset.stat, old = Number(e.dataset.value);
      var now = kind === 'high' ? Math.max(old, v) : kind === 'low' ? Math.min(old, v) : !paired ? old : kind === 'buy' ? buy : v;
      if (now === old) return;
      e.dataset.value = now;
      e.textContent = show(now);
    });
  }

  function pull() {
    if (document.hidden) return;
    fetch('/live/rates.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (next) {
      var at = next && Date.parse(next.updatedAt);
      if (!next || !next.rates || !(at > 0) || at > Date.now() + 6e5) return;
      all.forEach(function (c) {
        var v = next.rates[c.el.dataset.code];
        var time = c.el.querySelector('.cv-when time');
        if (!c.el.hasAttribute('data-live') || !time || typeof v !== 'number' || !(v > 0) || at <= Date.parse(time.dateTime)) return;
        time.dateTime = next.updatedAt;
        time.textContent = stamp.format(at);
        figures(c.el.closest('.rate'), v, next.buy && next.buy[c.el.dataset.code]);
        if (v === c.price) return;
        c.price = v;
        c.draw();
      });
    }).catch(function () {});
  }
  if (cards.some(function (c) { return c.hasAttribute('data-live'); })) {
    pull();
    setInterval(pull, 60000);
    document.addEventListener('visibilitychange', pull);
  }
})();
