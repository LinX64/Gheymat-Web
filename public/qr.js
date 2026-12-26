(function () {
  var ECC = [10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24];
  var BLOCKS = [1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10];
  var MASKS = [
    function (x, y) { return (x + y) % 2 === 0; },
    function (x, y) { return y % 2 === 0; },
    function (x) { return x % 3 === 0; },
    function (x, y) { return (x + y) % 3 === 0; },
    function (x, y) { return (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0; },
    function (x, y) { return x * y % 2 + x * y % 3 === 0; },
    function (x, y) { return (x * y % 2 + x * y % 3) % 2 === 0; },
    function (x, y) { return ((x + y) % 2 + x * y % 3) % 2 === 0; }
  ];

  function rawWords(v) {
    var n = (16 * v + 128) * v + 64;
    if (v > 1) { var a = Math.floor(v / 7) + 2; n -= (25 * a - 10) * a - 55; }
    if (v > 6) n -= 36;
    return n >> 3;
  }

  function mul(a, b) {
    var r = 0;
    for (var i = 7; i >= 0; i--) {
      r = (r << 1) ^ ((r >>> 7) * 0x11d);
      r ^= ((b >>> i) & 1) * a;
    }
    return r;
  }

  function divisor(len) {
    var d = [], root = 1, i, j;
    for (i = 1; i < len; i++) d.push(0);
    d.push(1);
    for (i = 0; i < len; i++) {
      for (j = 0; j < len; j++) d[j] = mul(d[j], root) ^ (j + 1 < len ? d[j + 1] : 0);
      root = mul(root, 2);
    }
    return d;
  }

  function remainder(data, div) {
    var r = div.map(function () { return 0; });
    data.forEach(function (b) {
      var f = b ^ r.shift();
      r.push(0);
      div.forEach(function (c, i) { r[i] ^= mul(c, f); });
    });
    return r;
  }

  function codewords(bytes, v, size) {
    var bits = [], data = [], i, j;
    function add(val, len) { for (var k = len - 1; k >= 0; k--) bits.push((val >>> k) & 1); }
    add(4, 4);
    add(bytes.length, v < 10 ? 8 : 16);
    bytes.forEach(function (b) { add(b, 8); });
    add(0, Math.min(4, size * 8 - bits.length));
    while (bits.length % 8) bits.push(0);
    for (i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2));
    for (i = 0; data.length < size; i++) data.push(i % 2 ? 0x11 : 0xec);

    var count = BLOCKS[v - 1], div = divisor(ECC[v - 1]);
    var short = Math.floor(size / count), longFrom = count - size % count;
    var blocks = [], eccs = [], out = [], at = 0;
    for (i = 0; i < count; i++) {
      var block = data.slice(at, at += short + (i < longFrom ? 0 : 1));
      blocks.push(block);
      eccs.push(remainder(block, div));
    }
    for (j = 0; j <= short; j++) for (i = 0; i < count; i++) if (j < blocks[i].length) out.push(blocks[i][j]);
    for (j = 0; j < ECC[v - 1]; j++) for (i = 0; i < count; i++) out.push(eccs[i][j]);
    return out;
  }

  function layout(v, words) {
    var n = v * 4 + 17, m = [], fixed = [], i, x, y;
    for (i = 0; i < n; i++) { m.push(new Array(n).fill(0)); fixed.push(new Array(n).fill(0)); }
    function set(px, py, dark) { m[py][px] = dark ? 1 : 0; fixed[py][px] = 1; }
    function square(cx, cy, r, light) {
      for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
        var px = cx + dx, py = cy + dy, d = Math.max(Math.abs(dx), Math.abs(dy));
        if (px >= 0 && px < n && py >= 0 && py < n) set(px, py, light.indexOf(d) < 0);
      }
    }
    for (i = 0; i < n; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
    square(3, 3, 4, [2, 4]);
    square(n - 4, 3, 4, [2, 4]);
    square(3, n - 4, 4, [2, 4]);
    if (v > 1) {
      var num = Math.floor(v / 7) + 2, step = Math.ceil((v * 4 + 4) / (num * 2 - 2)) * 2, pos = [6];
      for (i = n - 7; pos.length < num; i -= step) pos.splice(1, 0, i);
      pos.forEach(function (py, a) {
        pos.forEach(function (px, b) {
          if ((a === 0 && b === 0) || (a === 0 && b === num - 1) || (a === num - 1 && b === 0)) return;
          square(px, py, 2, [1]);
        });
      });
    }
    if (v > 6) {
      var rem = v;
      for (i = 0; i < 12; i++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
      var info = (v << 12) | rem;
      for (i = 0; i < 18; i++) {
        x = n - 11 + i % 3; y = Math.floor(i / 3);
        set(x, y, (info >>> i) & 1);
        set(y, x, (info >>> i) & 1);
      }
    }
    format(set, n, 0);

    var bit = 0, up = true;
    for (var right = n - 1; right > 0; right -= 2) {
      if (right === 6) right = 5;
      for (i = 0; i < n; i++) {
        y = up ? n - 1 - i : i;
        for (x = right; x > right - 2; x--) {
          if (fixed[y][x]) continue;
          if (bit < words.length * 8) m[y][x] = (words[bit >> 3] >>> (7 - (bit & 7))) & 1;
          bit++;
        }
      }
      up = !up;
    }
    return { n: n, m: m, fixed: fixed, set: set };
  }

  function format(set, n, mask) {
    var rem = mask, i;
    for (i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >>> 9) * 0x537);
    var f = ((mask << 10) | rem) ^ 0x5412;
    function b(k) { return (f >>> k) & 1; }
    for (i = 0; i < 6; i++) set(8, i, b(i));
    set(8, 7, b(6));
    set(8, 8, b(7));
    set(7, 8, b(8));
    for (i = 9; i < 15; i++) set(14 - i, 8, b(i));
    for (i = 0; i < 8; i++) set(n - 1 - i, 8, b(i));
    for (i = 8; i < 15; i++) set(8, n - 15 + i, b(i));
    set(8, n - 8, 1);
  }

  function penalty(m, n) {
    var score = 0, dark = 0, x, y;
    [false, true].forEach(function (turned) {
      for (var a = 0; a < n; a++) {
        var run = 0, last = -1, win = 0;
        for (var b = 0; b < n; b++) {
          var c = turned ? m[b][a] : m[a][b];
          if (c === last) run++; else { run = 1; last = c; }
          if (run === 5) score += 3; else if (run > 5) score++;
          win = ((win << 1) | c) & 0x7ff;
          if (b >= 10 && (win === 0x5d0 || win === 0x05d)) score += 40;
        }
      }
    });
    for (y = 0; y < n; y++) for (x = 0; x < n; x++) {
      dark += m[y][x];
      if (x && y && m[y][x] === m[y][x - 1] && m[y][x] === m[y - 1][x] && m[y][x] === m[y - 1][x - 1]) score += 3;
    }
    return score + Math.floor(Math.abs(dark * 20 - n * n * 10) / (n * n)) * 10;
  }

  function svg(m, n) {
    var d = '';
    for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) {
      if (!m[y][x]) continue;
      var w = 1;
      while (x + w < n && m[y][x + w]) w++;
      d += 'M' + (x + 4) + ' ' + (y + 4) + 'h' + w + 'v1h-' + w + 'z';
      x += w;
    }
    var s = n + 8;
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + s + ' ' + s + '" shape-rendering="crispEdges">' +
      '<rect width="' + s + '" height="' + s + '" fill="#fff"/><path fill="#000" d="' + d + '"/></svg>';
  }

  window.gheymatQr = function (text) {
    var utf;
    try { utf = unescape(encodeURIComponent(text)); } catch (e) { return null; }
    var bytes = utf.split('').map(function (c) { return c.charCodeAt(0); });
    for (var v = 1; v <= 15; v++) {
      var size = rawWords(v) - ECC[v - 1] * BLOCKS[v - 1];
      if (4 + (v < 10 ? 8 : 16) + bytes.length * 8 > size * 8) continue;
      var q = layout(v, codewords(bytes, v, size)), best = null, low = Infinity;
      for (var k = 0; k < 8; k++) {
        var m = q.m.map(function (row, y) {
          return row.map(function (c, x) { return !q.fixed[y][x] && MASKS[k](x, y) ? c ^ 1 : c; });
        });
        format(function (px, py, on) { m[py][px] = on ? 1 : 0; }, q.n, k);
        var score = penalty(m, q.n);
        if (score < low) { low = score; best = m; }
      }
      return svg(best, q.n);
    }
    return null;
  };
})();
