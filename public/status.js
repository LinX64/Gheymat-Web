(function () {
  'use strict';
  var L = Math.max(0, ['en', 'fa', 'de', 'tr'].indexOf(document.documentElement.lang));
  var lang = ['en', 'fa', 'de', 'tr'][L];
  var locale = ['en-GB', 'fa-IR', 'de-DE', 'tr-TR'][L];
  var STALE = 15 * 60000, DAY = 86400000;
  var T = {
    operational: ['All systems operational', 'همهٔ سرویس‌ها کار می‌کنند', 'Alle Systeme funktionieren', 'Tüm sistemler çalışıyor'],
    degraded: ['Some services have problems', 'بعضی سرویس‌ها مشکل دارند', 'Einige Dienste sind gestört', 'Bazı hizmetlerde sorun var'],
    outage: ['All services are down', 'همهٔ سرویس‌ها قطع‌اند', 'Alle Dienste sind ausgefallen', 'Tüm hizmetler kapalı'],
    unknown: ['Status is unavailable right now', 'وضعیت سرویس‌ها الان در دسترس نیست', 'Der Status ist gerade nicht verfügbar', 'Durum şu anda alınamıyor'],
    rowOperational: ['Operational', 'فعال', 'In Betrieb', 'Çalışıyor'],
    rowDegraded: ['Partly down', 'اختلال در بخشی', 'Teilweise gestört', 'Kısmen kapalı'],
    rowOutage: ['Down', 'قطع', 'Ausgefallen', 'Kapalı'],
    rowPaused: ['Market closed, prices paused', 'بازار بسته است، قیمت‌ها متوقف‌اند', 'Markt geschlossen, Preise pausiert', 'Piyasa kapalı, fiyatlar durduruldu'],
    rowUnknown: ['Unknown', 'نامشخص', 'Unbekannt', 'Bilinmiyor'],
    checked: ['Last checked {t}', 'آخرین بررسی: {t}', 'Zuletzt geprüft: {t}', 'Son kontrol: {t}'],
    span: ['Uptime over the last 90 days', 'درصد دسترس‌پذیری در ۹۰ روز گذشته', 'Verfügbarkeit der letzten 90 Tage', 'Son 90 gündeki erişilebilirlik'],
    since: ['Uptime since {t}', 'درصد دسترس‌پذیری از {t}', 'Verfügbarkeit seit {t}', '{t} tarihinden beri erişilebilirlik'],
    noUptime: ['No data yet', 'هنوز داده‌ای نیست', 'Noch keine Daten', 'Henüz veri yok'],
    ago: ['90 days ago', '۹۰ روز پیش', 'Vor 90 Tagen', '90 gün önce'],
    today: ['Today', 'امروز', 'Heute', 'Bugün'],
    bars: ['Last 90 days: {ok} without failed checks, {bad} with failed checks, {none} without data', '۹۰ روز گذشته: {ok} روز بدون خطا، {bad} روز با خطا، {none} روز بدون داده', 'Letzte 90 Tage: {ok} ohne Fehler, {bad} mit Fehlern, {none} ohne Daten', 'Son 90 gün: {ok} gün hatasız, {bad} gün hatalı, {none} gün verisiz'],
    dayNone: ['{t}: no data', '{t}: بدون داده', '{t}: keine Daten', '{t}: veri yok'],
    dayOk: ['{t}: no failed checks', '{t}: بدون خطا', '{t}: keine Fehler', '{t}: hata yok'],
    dayBad: ['{t}: {bad} of {all} checks failed', '{t}: {bad} از {all} بررسی ناموفق بود', '{t}: {bad} von {all} Prüfungen fehlgeschlagen', '{t}: {all} kontrolden {bad} tanesi başarısız'],
    endpoints: ['Endpoints ({n})', 'نقاط دسترسی ({n})', 'Endpunkte ({n})', 'Uç noktalar ({n})'],
    badDays: ['Days with failed checks', 'روزهای دارای خطا', 'Tage mit Fehlern', 'Hatalı günler'],
    noIncidents: ['No incidents in the last 90 days', 'در ۹۰ روز گذشته رخدادی ثبت نشده است', 'Keine Vorfälle in den letzten 90 Tagen', 'Son 90 günde olay yok'],
    noIncidentsSince: ['No incidents since {t}', 'از {t} رخدادی ثبت نشده است', 'Keine Vorfälle seit {t}', '{t} tarihinden beri olay yok'],
    ongoing: ['Ongoing since {t}', 'از {t} ادامه دارد', 'Dauert an seit {t}', '{t} tarihinden beri sürüyor']
  };
  var ICON = { operational: 'M5 12.5l4.5 4.5L19 7.5', degraded: 'M12 6v7M12 17.5v.01', outage: 'M6.5 6.5l11 11M17.5 6.5l-11 11', paused: 'M9 7v10M15 7v10', unknown: 'M6 12h12' };
  var number = new Intl.NumberFormat(locale);
  var percent = new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 2 });
  var dayFormat = new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
  var clock = new Intl.DateTimeFormat(locale, { hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'UTC' });
  var $ = function (id) { return document.getElementById(id); };
  var rows = {}, last = null, incidentsKey = '';

  function t(key, values) { return T[key][L].replace(/\{(\w+)\}/g, function (_, k) { return values[k]; }); }
  function rowText(state) { return t('row' + state[0].toUpperCase() + state.slice(1)); }
  function name(x) { return x.name[lang] || x.name.en; }
  function stamp(at) { return '\u2068' + dayFormat.format(at) + (L === 1 ? '، ' : ', ') + clock.format(at) + ' UTC\u2069'; }
  function put(el, text) { if (el.textContent !== text) el.textContent = text; }
  function make(tag, cls, text) {
    var el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text) el.textContent = text;
    return el;
  }
  function mark(el, state) {
    el.dataset.s = state;
    el.querySelector('path').setAttribute('d', ICON[state]);
  }
  function badge(state) {
    var el = make('span', 'st-state');
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('aria-hidden', 'true');
    svg.appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'path'));
    el.append(svg, make('span', '', rowText(state)));
    mark(el, state);
    return el;
  }

  function valid(j) {
    return Boolean(j) && ['operational', 'degraded', 'outage', 'unknown'].indexOf(j.state) >= 0 && Array.isArray(j.services) && j.services.length > 0 && Array.isArray(j.incidents) && Date.parse(j.checkedAt) > 0 &&
      j.services.every(function (s) { return ICON[s.state] && s.name && Array.isArray(s.days) && Array.isArray(s.endpoints) && s.endpoints.every(function (e) { return ICON[e.state] && e.name; }); });
  }
  function fresh(j) {
    var age = Date.now() - Date.parse(j.checkedAt);
    return age <= STALE && age > -10 * 60000;
  }

  function days(service) {
    var known = {}, today = Math.floor(Date.now() / DAY) * DAY, out = [];
    service.days.forEach(function (d) { known[d.d] = d; });
    for (var i = 89; i >= 0; i--) {
      var at = today - i * DAY, d = known[new Date(at).toISOString().slice(0, 10)], all = d ? d.ok + d.bad : 0;
      var kind = !all ? 'none' : !d.bad ? 'ok' : d.bad / all < 0.1 ? 'some' : 'many';
      out.push({ kind: kind, text: t(kind === 'none' ? 'dayNone' : kind === 'ok' ? 'dayOk' : 'dayBad', { t: dayFormat.format(at), bad: d && number.format(d.bad), all: number.format(all) }) });
    }
    return out;
  }

  function newRow() {
    var el = make('li', 'st-row'), head = make('div', 'st-head'), foot = make('div', 'st-foot'), more = make('details');
    var row = { el: el, name: make('h3'), state: make('span'), bars: make('div', 'st-bars'), uptime: make('b'), more: make('summary'), list: make('ul'), bad: make('div', 'st-bad') };
    row.bars.setAttribute('role', 'img');
    head.append(row.name, row.state);
    foot.append(make('span', '', t('ago')), row.uptime, make('span', '', t('today')));
    more.append(row.more, row.list, row.bad);
    el.append(head, row.bars, foot, more);
    return row;
  }

  function drawRow(service, isFresh) {
    var row = rows[service.id];
    if (!row) {
      row = rows[service.id] = newRow();
      $('stList').append(row.el);
    }
    var key = JSON.stringify([service, isFresh, Math.floor(Date.now() / DAY)]);
    if (key === row.key) return;
    row.key = key;
    var seen = days(service), failed = seen.filter(function (d) { return d.kind === 'some' || d.kind === 'many'; });
    var count = function (kind) { return seen.filter(function (d) { return d.kind === kind; }).length; };
    var state = badge(isFresh ? service.state : 'unknown');
    row.state.replaceWith(state);
    row.state = state;
    put(row.name, name(service));
    put(row.uptime, typeof service.uptime === 'number' ? percent.format(service.uptime / 100) : t('noUptime'));
    row.bars.setAttribute('aria-label', t('bars', { ok: number.format(count('ok')), bad: number.format(failed.length), none: number.format(count('none')) }));
    row.bars.replaceChildren.apply(row.bars, seen.map(function (d) {
      var bar = make('span');
      bar.dataset.d = d.kind;
      bar.title = d.text;
      return bar;
    }));
    put(row.more, t('endpoints', { n: number.format(service.endpoints.length) }));
    row.list.replaceChildren.apply(row.list, service.endpoints.map(function (e) {
      var li = make('li'), label = make('div'), path = make('code', '', e.method + ' ' + e.path);
      path.dir = 'ltr';
      label.append(make('span', '', name(e)), path);
      li.append(label, badge(isFresh ? e.state : 'unknown'));
      return li;
    }));
    row.bad.replaceChildren();
    if (failed.length) {
      var ul = make('ul');
      failed.reverse().forEach(function (d) { ul.append(make('li', '', d.text)); });
      row.bad.append(make('p', '', t('badDays')), ul);
    }
  }

  function range(x) {
    var from = Date.parse(x.startedAt), to = x.endedAt && Date.parse(x.endedAt);
    if (!to) return t('ongoing', { t: stamp(from) });
    return dayFormat.format(from) === dayFormat.format(to) ? clock.format(from) + '–' + clock.format(to) + ' UTC' : stamp(from) + ' – ' + stamp(to);
  }

  function drawIncidents(j, young) {
    var key = JSON.stringify([j.incidents, j.since, young]);
    if (key === incidentsKey) return;
    incidentsKey = key;
    var box = $('stInc'), day = '', ul;
    box.replaceChildren();
    if (!j.incidents.length) box.append(make('p', 'st-none', young ? t('noIncidentsSince', { t: young }) : t('noIncidents')));
    j.incidents.forEach(function (x) {
      var service = j.services.find(function (s) { return s.id === x.service; });
      var endpoint = service && service.endpoints.find(function (e) { return e.id === x.endpoint; });
      var on = dayFormat.format(Date.parse(x.startedAt)), li = make('li');
      if (on !== day) {
        day = on;
        ul = make('ul');
        box.append(make('h3', '', on), ul);
      }
      li.append(make('strong', '', (service ? name(service) : x.service) + (endpoint && name(endpoint) !== name(service) ? ': ' + name(endpoint) : '')), make('span', '', range(x)));
      ul.append(li);
    });
  }

  function draw(failed) {
    var isFresh = !failed && Boolean(last) && fresh(last), state = isFresh ? last.state : 'unknown';
    mark($('stBan'), state);
    put($('stText'), t(state));
    $('stIncidents').hidden = !isFresh;
    if (!last) return;
    var since = last.since && Date.parse(last.since), young = since && Date.now() - since < 89 * DAY ? dayFormat.format(since) : '';
    put($('stAt'), t('checked', { t: stamp(Date.parse(last.checkedAt)) }));
    put($('stSpan'), young ? t('since', { t: young }) : t('span'));
    last.services.forEach(function (s) { drawRow(s, isFresh); });
    Object.keys(rows).forEach(function (id) {
      if (last.services.some(function (s) { return s.id === id; })) return;
      rows[id].el.remove();
      delete rows[id];
    });
    if (isFresh) drawIncidents(last, young);
    $('stServices').hidden = false;
  }

  function pull() {
    if (document.hidden) return;
    if (last && !fresh(last)) draw(false);
    var stop = new AbortController(), timer = setTimeout(function () { stop.abort(); }, 10000);
    fetch('/live/status.json', { signal: stop.signal }).then(function (r) {
      if (!r.ok) throw new Error('status');
      return r.json();
    }).then(function (j) {
      if (!valid(j)) throw new Error('status');
      last = j;
      draw(false);
    }).catch(function () { draw(true); }).finally(function () { clearTimeout(timer); });
  }
  pull();
  setInterval(pull, 60000);
  document.addEventListener('visibilitychange', pull);
})();
