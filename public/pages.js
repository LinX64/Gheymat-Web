(function () {
  'use strict';
  var L = Math.max(0, ['en', 'fa', 'de', 'tr'].indexOf(document.documentElement.lang));
  var locale = ['en-US', 'fa-IR', 'de-DE', 'tr-TR'][L];
  var format = [0, 2].reduce(function (all, d) { all[d] = new Intl.NumberFormat(locale, { maximumFractionDigits: d }); return all; }, {});
  var cards = [].slice.call(document.querySelectorAll('.cv'));
  if (!cards.length) return;

  function show(v) { return format[v !== 0 && Math.abs(v) < 1000 ? 2 : 0].format(v); }
  function read(text) {
    var s = text.replace(/[۰-۹٠-٩]/g, function (c) { return c.charCodeAt(0) & 15; }).replace(/٬/g, '').replace(/٫/g, '.');
    s = L > 1 ? s.replace(/\./g, '').replace(/,/g, '.') : s.replace(/,/g, '');
    return Math.min(1e12, Number(s.replace(/[^\d.]/g, '')) || 0);
  }
  function halfTyped(text) { return (L > 1 ? /,\d{0,2}$/ : /[.٫][\d۰-۹]{0,2}$/).test(text); }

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
      box.addEventListener('input', function () {
        self.last = box;
        if (!halfTyped(box.value)) box.value = box.value ? show(read(box.value)) : '';
        self.draw();
      });
    });
    el.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.amount) { from.value = show(Number(b.dataset.amount)); self.last = from; }
      else { form.classList.toggle('swapped'); self.last = form.classList.contains('swapped') ? to : from; self.last.focus(); }
      self.draw();
    });
    from.value = show(read(from.value));
    self.draw();
    return self;
  });

  function pull() {
    if (document.hidden) return;
    fetch('/live/rates.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (next) {
      if (!next || !next.rates) return;
      all.forEach(function (c) {
        var v = next.rates[c.el.dataset.code];
        if (!c.el.hasAttribute('data-live') || typeof v !== 'number' || !(v > 0) || v === c.price) return;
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
