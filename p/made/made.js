/* MADE IN SEADICE: 完成図（型のプレビュー）・カート・注文コード。
   入れた内容はこの端末の中だけで使い、どこにも送らない（カートは localStorage に置くだけ）。
   カタログは scripts/build_made.py がページに埋め込む window.MADE。 */
(function () {
  var CAT = window.MADE || [], SHOP = window.MADE_SHOP || '', MAX = 30, KEY = 'made_cart';
  var COL = { '白': ['#F2F3F5', '#05050C'], '黒': ['#1E2026', '#F2F3F5'], '青': ['#2F7BFF', '#05050C'],
              'グレー': ['#9AA1AC', '#05050C'], '白地に黒': ['#F2F3F5', '#05050C'] };
  function $(id) { return document.getElementById(id); }
  function item(id) { return CAT.filter(function (c) { return c.id === id; })[0]; }
  function esc(t) { var d = document.createElement('div'); d.textContent = t == null ? '' : t; return d.innerHTML; }
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function save(c) { try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) {} badge(); }
  function badge() { var n = load().reduce(function (a, x) { return a + x.q; }, 0);
    document.querySelectorAll('[data-cart-count]').forEach(function (b) { b.textContent = n; b.hidden = !n; }); }

  /* QR を SVG の四角で描く（x, y, 一辺 mm） */
  function qr(u, x, y, s, ink) {
    if (!window.qrcode || !u) return '';
    var q = qrcode(0, 'L'); q.addData(u); q.make();
    var n = q.getModuleCount(), m = s / n, out = '';
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++)
      if (q.isDark(r, c)) out += 'M' + (x + c * m).toFixed(2) + ' ' + (y + r * m).toFixed(2) + 'h' + m.toFixed(2) + 'v' + m.toFixed(2) + 'h-' + m.toFixed(2) + 'z';
    return '<path fill="' + ink + '" d="' + out + '"/>';
  }
  function nfc(cx, cy, s, ink) {
    return '<g fill="none" stroke="' + ink + '" stroke-width="' + (s * .09) + '" stroke-linecap="round">' +
      '<circle cx="' + (cx - s * .3) + '" cy="' + cy + '" r="' + (s * .08) + '" fill="' + ink + '" stroke="none"/>' +
      '<path d="M' + (cx - s * .08) + ' ' + (cy - s * .22) + 'a' + (s * .3) + ' ' + (s * .3) + ' 0 0 1 0 ' + (s * .44) + '"/>' +
      '<path d="M' + (cx + s * .12) + ' ' + (cy - s * .38) + 'a' + (s * .5) + ' ' + (s * .5) + ' 0 0 1 0 ' + (s * .76) + '"/></g>';
  }
  function txt(t, x, y, size, ink, w) {
    var fit = w && t ? Math.min(size, w / Math.max(1, [].reduce.call(t, function (a, ch) { return a + (ch.charCodeAt(0) > 255 ? 1 : .62); }, 0))) : size;
    return '<text x="' + x + '" y="' + y + '" font-size="' + fit.toFixed(2) + '" fill="' + ink + '" text-anchor="middle" dominant-baseline="central" font-weight="800" font-family="-apple-system,\'Hiragino Sans\',sans-serif">' + esc(t) + '</text>';
  }

  /* 型の完成図。v は入力（url・text・text2）、color は色の名前、d はデザインの id（無ければ最初のデザイン） */
  function render(it, v, color, d) {
    var c = COL[color] || COL['白'], bg = c[0], ink = c[1], s = '';
    d = d || (it.designs && it.designs[0].id);
    switch (it.shape) {
      case 'plate':
        var top = d === 'top', fr = d === 'frame';
        s = '<svg viewBox="0 0 56 68"><rect x="5" y="5" width="46" height="58" rx="4" fill="#F2F3F5"/>' +
            (fr ? '<rect x="7" y="7" width="42" height="54" rx="3" fill="none" stroke="#05050C" stroke-width="2"/>' : '') +
            qr(v.url, fr ? 12 : 10, top ? 22 : (fr ? 12 : 10), fr ? 32 : 36, '#05050C') +
            txt(v.text, 28, top ? 13 : (fr ? 53 : 55), 6, '#05050C', fr ? 34 : 40) + '</svg>'; break;
      case 'coaster':
        if (d === 'big') s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/>' + txt(v.text, 52.5, 50, 18, ink, 64) + nfc(52.5, 76, 12, ink) + '</svg>';
        else if (d === 'ring') s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/><circle cx="52.5" cy="52.5" r="42" fill="none" stroke="' + ink + '" stroke-width="2"/><circle cx="52.5" cy="52.5" r="37" fill="none" stroke="' + ink + '" stroke-width="1"/>' +
            nfc(52.5, 44, 20, ink) + txt(v.text, 52.5, 66, 8, ink, 54) + '</svg>';
        else s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/><circle cx="52.5" cy="52.5" r="43" fill="none" stroke="' + ink + '" stroke-opacity=".35" stroke-width="1"/>' +
            nfc(52.5, 42, 26, ink) + txt(v.text, 52.5, 70, 10, ink, 64) + '</svg>';
        break;
      case 'sign':
        var face = txt(v.text, 65, 24, 22, bg, 112), shadow = '<g transform="translate(1.4 1.4)">' + txt(v.text, 65, 24, 22, '#00000066', 112) + '</g>';
        if (d === 'plate') s = '<svg viewBox="0 0 130 50"><rect x="3" y="6" width="124" height="36" rx="4" fill="' + bg + '"/>' + txt(v.text, 65, 24, 20, ink, 108) + '</svg>';
        else s = '<svg viewBox="0 0 130 50">' + (d === 'plain' ? '' : '<rect x="8" y="38" width="114" height="5" rx="1.5" fill="' + bg + '" opacity=".75"/>') + shadow + face + '</svg>';
        break;
      case 'card':
        var qx = d === 'left' ? 9 : 62, tx = d === 'left' ? 66 : 32;
        if (d === 'center') s = '<svg viewBox="0 0 99 63"><rect x="4" y="4" width="91" height="55" rx="3" fill="' + bg + '"/>' + txt(v.text, 49.5, 17, 7, ink, 80) + txt(v.text2, 49.5, 26, 3.6, ink, 80) +
            '<rect x="38" y="31" width="23" height="23" rx="1.5" fill="#F2F3F5"/>' + qr(v.url, 39.5, 32.5, 20, '#05050C') + '</svg>';
        else s = '<svg viewBox="0 0 99 63"><rect x="4" y="4" width="91" height="55" rx="3" fill="' + bg + '"/>' + txt(v.text, tx, 25, 8, ink, 46) + txt(v.text2, tx, 36, 4, ink, 46) +
            '<rect x="' + qx + '" y="15" width="28" height="28" rx="1.5" fill="#F2F3F5"/>' + qr(v.url, qx + 2, 17, 24, '#05050C') + nfc(d === 'left' ? 84 : 15, 50, 7, ink) + '</svg>';
        break;
      case 'door':
        var body = d === 'round' ? '<circle cx="35" cy="35" r="30" fill="' + bg + '"/>' : '<rect x="5" y="5" width="60" height="60" rx="5" fill="' + bg + '"/>';
        s = '<svg viewBox="0 0 70 80">' + body + (d === 'frame' ? '<rect x="9" y="9" width="52" height="52" rx="3" fill="none" stroke="' + ink + '" stroke-width="2"/>' : '') +
            txt(v.text, 35, 35, 14, ink, d === 'round' ? 44 : 48) + txt('裏：' + (v.text2 || ''), 35, 74, 5, '#7c8aa0') + '</svg>'; break;
      case 'tag':
        var shape = d === 'square' ? '<rect x="9" y="18" width="32" height="32" rx="5" fill="' + bg + '"/>' :
                    d === 'drop' ? '<path d="M25 14C36 24 41.5 30 41.5 37A16.5 16.5 0 0 1 8.5 37C8.5 30 14 24 25 14z" fill="' + bg + '"/>' :
                    '<circle cx="25" cy="34" r="16.5" fill="' + bg + '"/>';
        s = '<svg viewBox="0 0 50 60"><circle cx="25" cy="10" r="5" fill="none" stroke="' + bg + '" stroke-width="3"/>' + shape + nfc(25, d === 'drop' ? 38 : 34, 16, ink) + '</svg>'; break;
    }
    return s;
  }
  window.MADE_RENDER = render;

  /* 一覧: 見本の入力で完成図を描く・場面で絞る */
  document.querySelectorAll('[data-preview]').forEach(function (el) {
    var it = item(el.dataset.preview); if (it) el.innerHTML = render(it, it.sample, it.colors[0]);
  });
  document.querySelectorAll('.scenes button').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.scenes button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      document.querySelectorAll('.made-item').forEach(function (a) { a.hidden = b.dataset.scene !== 'all' && a.dataset.scene !== b.dataset.scene; });
    });
  });

  /* 品のページ: 入力→完成図→カート */
  var form = $('made-form');
  if (form) {
    var it = item(form.dataset.id);
    var color = function () { var r = form.querySelector('input[name=color]:checked'); return r ? r.value : it.colors[0]; };
    var design = function () { var r = form.querySelector('input[name=design]:checked'); return r ? r.value : it.designs[0].id; };
    var vals = function () { var v = {}; it.fields.forEach(function (f) { v[f.key] = $('f-' + f.key).value.trim(); }); return v; };
    var check = function () {
      var v = vals(), msg = '', ok = true;
      it.fields.forEach(function (f) {
        var x = v[f.key];
        if (f.required && !x) ok = false;
        if (x && f.type === 'url' && !/^https:\/\/[^\s]+\.[^\s]+$/.test(x)) { ok = false; msg = 'https:// から始まるページのURLを入れてください。'; }
        if (x && f.nfc && new TextEncoder().encode(x).length > 120) { ok = false; msg = 'URLが長すぎて NFC に入りません。短いURLを使ってください。'; }
        if (x && f.max && [...x].length > f.max) { ok = false; msg = f.label + 'は' + f.max + '字までです。'; }
      });
      var show = {}; it.fields.forEach(function (f) { show[f.key] = v[f.key] || it.sample[f.key] || ''; });
      $('made-pv').innerHTML = render(it, show, color(), design());
      form.querySelectorAll('[data-dpv]').forEach(function (el) { el.innerHTML = render(it, show, color(), el.dataset.dpv); });
      $('made-warn').textContent = msg; $('made-add').disabled = !ok; return ok;
    };
    form.addEventListener('input', check);
    $('made-minus').addEventListener('click', function () { $('made-qty').value = Math.max(1, (+$('made-qty').value || 1) - 1); });
    $('made-plus').addEventListener('click', function () { $('made-qty').value = Math.min(MAX, (+$('made-qty').value || 1) + 1); });
    $('made-add').addEventListener('click', function () {
      if (!check()) return;
      var cart = load(), q = Math.max(1, Math.min(MAX, +$('made-qty').value || 1));
      if (cart.reduce(function (a, x) { return a + x.q; }, 0) + q > MAX) { $('made-warn').textContent = '1回の注文は合計' + MAX + '個までです。'; return; }
      cart.push({ i: it.id, d: design(), c: color(), q: q, f: vals() }); save(cart);
      $('made-added').hidden = false; $('made-qty').value = 1;
    });
    check();
  }

  /* カート: 一覧・削除・注文コード */
  var list = $('made-cart');
  if (list) {
    var enc = function (s) { var u = new TextEncoder().encode(s), x = ''; for (var i = 0; i < u.length; i++) x += String.fromCharCode(u[i]); return btoa(x).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
    var sum = function (s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return ('000' + (h % 65536).toString(16).toUpperCase()).slice(-4); };
    var dname = function (t, d) { var m = (t.designs || []).filter(function (y) { return y.id === d; })[0]; return m ? m.name : ''; };
    var line = function (x) { var t = item(x.i); return t.name + ' / ' + dname(t, x.d) + ' / ' + x.c + ' / ' + x.q + '個' + Object.keys(x.f).map(function (k) { return x.f[k] ? ' / ' + x.f[k] : ''; }).join(''); };
    var draw = function () {
      var cart = load(), n = cart.reduce(function (a, x) { return a + x.q; }, 0);
      list.innerHTML = cart.length ? cart.map(function (x, k) {
        var t = item(x.i); return '<li><div class="pv-s">' + render(t, x.f, x.c, x.d) + '</div><span><b>' + esc(t.name) + '</b> ' + esc(dname(t, x.d)) + ' / ' + esc(x.c) + ' × ' + x.q +
          '<small>' + Object.keys(x.f).map(function (key) { return esc(x.f[key]); }).filter(Boolean).join(' ・ ') + '</small></span><button type="button" data-k="' + k + '">削除</button></li>';
      }).join('') : '<li class="none">まだ入っていません。<a href="/made/">カタログから選ぶ</a></li>';
      $('made-count').textContent = n; $('made-order').disabled = !cart.length; $('made-result').hidden = true;
      list.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { var c = load(); c.splice(+b.dataset.k, 1); save(c); draw(); }); });
    };
    $('made-order').addEventListener('click', function () {
      var cart = load(); if (!cart.length) return;
      var b = enc(JSON.stringify({ v: 3, items: cart })), chk = sum(b), no = 'SC-' + chk;
      var short = cart.map(function (x) { return item(x.i).name + '（' + dname(item(x.i), x.d) + '）' + x.c + ' ×' + x.q; }).join('、') + '（合計' + cart.reduce(function (a, x) { return a + x.q; }, 0) + '個）';
      $('made-no').textContent = no; $('made-lines').textContent = short;
      $('made-code').textContent = '【MADE IN SEADICE 注文】\n注文番号: ' + no + '\n' + cart.map(line).join('\n') + '\n注文コード: SC1.' + b + '.' + chk;
      $('made-result').hidden = false; $('made-result').scrollIntoView({ behavior: 'smooth', block: 'start' });
      try { localStorage.setItem('made_last_order', $('made-code').textContent); } catch (e) {}
    });
    var copy = function (btn, t, label) { navigator.clipboard.writeText(t).then(function () { btn.textContent = 'コピーしました'; setTimeout(function () { btn.textContent = label; }, 1500); }); };
    $('made-copy').addEventListener('click', function () { copy($('made-copy'), $('made-code').textContent, '注文コードをコピー'); });
    $('made-copyno').addEventListener('click', function () { copy($('made-copyno'), $('made-no').textContent + ' ' + $('made-lines').textContent, '注文番号と中身をコピー'); if (SHOP) window.open(SHOP, '_blank', 'noopener'); });
    $('made-save').addEventListener('click', function () { var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([$('made-code').textContent], { type: 'text/plain' })); a.download = $('made-no').textContent + '.txt'; a.click(); });
    try { var last = localStorage.getItem('made_last_order'); if (last) { $('made-last').hidden = false; $('made-lastcode').textContent = last; } } catch (e) {}
    draw();
  }
  badge();
})();
