/* MADE IN SEADICE: 完成図（型のプレビュー）・カート・注文コード。
   入れた内容はこの端末の中だけで使い、どこにも送らない（カートは localStorage に置くだけ）。
   カタログは scripts/build_made.py がページに埋め込む window.MADE。 */
(function () {
  var CAT = window.MADE || [], SHOP = window.MADE_SHOP || '', MAX = 30, KEY = 'made_cart';
  /* まとめ買いの値引き（合計金額から1回だけ引く）。5個以上で200円だけ（2026-12-08 ユーザー決定。引きすぎない） */
  function offAll(n) { return n >= 5 ? 200 : 0; }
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
    var fit = w && t ? Math.min(size, w / Math.max(1, [].reduce.call(t, function (a, ch) { var k = ch.charCodeAt(0); return a + (k > 255 ? 1 : /[A-Z0-9MW@&%]/.test(ch) ? .74 : ch === ' ' ? .3 : .6); }, 0))) : size;
    return '<text x="' + x + '" y="' + y + '" font-size="' + fit.toFixed(2) + '" fill="' + ink + '" text-anchor="middle" dominant-baseline="central" font-weight="800" font-family="-apple-system,\'Hiragino Sans\',sans-serif">' + esc(t) + '</text>';
  }

  /* ロゴ: 40×40 の1色の点（1ビット・base64url）。注文コードに文字のまま入るので、メルカリの取引メッセージでも届く */
  var LG = 40;
  function logo(b64, x, y, s, ink) {
    if (!b64) return '';
    var bin = atob(b64.replace(/-/g, '+').replace(/_/g, '/')), m = s / LG, out = '';
    for (var i = 0; i < LG * LG; i++) if ((bin.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1)
      out += 'M' + (x + (i % LG) * m).toFixed(2) + ' ' + (y + Math.floor(i / LG) * m).toFixed(2) + 'h' + m.toFixed(2) + 'v' + m.toFixed(2) + 'h-' + m.toFixed(2) + 'z';
    return '<path fill="' + ink + '" d="' + out + '"/>';
  }
  function mark(v, cx, cy, s, ink) { return v.logo ? logo(v.logo, cx - s * .6, cy - s * .6, s * 1.2, ink) : v.nonfc ? '' : nfc(cx, cy, s, ink); }
  /* NFC は注文ごとに選ぶ（n:0 = なし。n が無い古いカートは NFC あり） */
  function nOn(t, x) { return !!t.nfc_add && x.n !== 0; }
  function unit(t, x) { return t.price + (nOn(t, x) ? t.nfc_add : 0); }
  function vv(t, x) { var v = {}; for (var k in x.f) v[k] = x.f[k]; if (t.nfc_add && !nOn(t, x)) v.nonfc = 1; return v; }
  function logoFrom(file, cb) {
    var img = new Image();
    img.onload = function () {
      var cv = document.createElement('canvas'); cv.width = cv.height = LG; var g = cv.getContext('2d');
      g.fillStyle = '#fff'; g.fillRect(0, 0, LG, LG);
      var k = Math.min(LG / img.width, LG / img.height); g.drawImage(img, (LG - img.width * k) / 2, (LG - img.height * k) / 2, img.width * k, img.height * k);
      var px = g.getImageData(0, 0, LG, LG).data, lum = [], lo = 255, hi = 0;
      for (var i = 0; i < LG * LG; i++) { var l = px[i * 4] * .3 + px[i * 4 + 1] * .59 + px[i * 4 + 2] * .11; lum.push(l); lo = Math.min(lo, l); hi = Math.max(hi, l); }
      var th = (lo + hi) / 2, inv = lum.filter(function (l) { return l < th; }).length > LG * LG / 2, b = new Uint8Array(LG * LG / 8), x = '';
      lum.forEach(function (l, i) { if ((l < th) !== inv) b[i >> 3] |= 1 << (7 - (i & 7)); });
      b.forEach(function (c) { x += String.fromCharCode(c); }); URL.revokeObjectURL(img.src);
      cb(btoa(x).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''));
    };
    img.onerror = function () { cb(''); };
    img.src = URL.createObjectURL(file);
  }

  /* 型の完成図。v は入力（url・text・text2）、color は色の名前、d はデザインの id（無ければ最初のデザイン） */
  function render(it, v, color, d, solid) {
    var c = COL[color] || COL['白'], bg = c[0], ink = c[1], s = '';
    d = d || (it.designs && it.designs[0].id);
    switch (it.shape) {
      case 'plate':
        var top = d === 'top', fr = d === 'frame';
        s = '<svg viewBox="0 0 56 68"><rect x="5" y="5" width="46" height="58" rx="4" fill="#F2F3F5"/>' +
            (fr ? '<rect x="7" y="7" width="42" height="54" rx="3" fill="none" stroke="#05050C" stroke-width="2"/>' : '') +
            qr(v.url, fr ? 12 : 10, top ? 22 : (fr ? 12 : 10), fr ? 32 : 36, '#05050C') +
            (v.logo ? logo(v.logo, fr ? 11 : 9, (top ? 13 : (fr ? 53 : 55)) - 4.5, 9, '#05050C') : '') +
            txt(v.text, v.logo ? 32.5 : 28, top ? 13 : (fr ? 53 : 55), 6, '#05050C', v.logo ? (fr ? 26 : 30) : (fr ? 34 : 40)) + '</svg>'; break;
      case 'coaster':
        if (d === 'big') s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/>' + txt(v.text, 52.5, 50, 18, ink, 64) + mark(v, 52.5, 76, 12, ink) + '</svg>';
        else if (d === 'ring') s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/><circle cx="52.5" cy="52.5" r="42" fill="none" stroke="' + ink + '" stroke-width="2"/><circle cx="52.5" cy="52.5" r="37" fill="none" stroke="' + ink + '" stroke-width="1"/>' +
            mark(v, 52.5, 44, 20, ink) + txt(v.text, 52.5, 66, 8, ink, 54) + '</svg>';
        else s = '<svg viewBox="0 0 105 105"><circle cx="52.5" cy="52.5" r="47.5" fill="' + bg + '"/>' +
            mark(v, 52.5, 42, 26, ink) + txt(v.text, 52.5, 70, 10, ink, 64) + '</svg>';
        break;
      case 'sign':
        var sx = v.logo ? 79 : 65, sw = v.logo ? 88 : 112, sl = function (c) { return v.logo ? logo(v.logo, 8, 11, 26, c) : ''; };
        var face = sl(bg) + txt(v.text, sx, 24, 22, bg, sw), shadow = '<g transform="translate(1.4 1.4)">' + sl('#00000066') + txt(v.text, sx, 24, 22, '#00000066', sw) + '</g>';
        if (d === 'plate') s = '<svg viewBox="0 0 130 50"><rect x="3" y="6" width="124" height="36" rx="4" fill="' + bg + '"/>' + (v.logo ? logo(v.logo, 10, 12, 24, ink) : '') + txt(v.text, sx, 24, 20, ink, v.logo ? 84 : 108) + '</svg>';
        else s = '<svg viewBox="0 0 130 50">' + (d === 'plain' ? '' : '<rect x="8" y="38" width="114" height="5" rx="1.5" fill="' + bg + '" opacity=".75"/>') + shadow + face + '</svg>';
        break;
      case 'card':
        var qx = d === 'left' ? 9 : 62, tx = d === 'left' ? 66 : 32;
        if (d === 'center') s = '<svg viewBox="0 0 99 63"><rect x="4" y="4" width="91" height="55" rx="3" fill="' + bg + '"/>' + txt(v.text, 49.5, 17, 7, ink, 80) + txt(v.text2, 49.5, 26, 3.6, ink, 80) +
            '<rect x="38" y="31" width="23" height="23" rx="1.5" fill="#F2F3F5"/>' + qr(v.url, 39.5, 32.5, 20, '#05050C') + (v.logo ? logo(v.logo, 9, 44, 10, ink) : '') + '</svg>';
        else s = '<svg viewBox="0 0 99 63"><rect x="4" y="4" width="91" height="55" rx="3" fill="' + bg + '"/>' + txt(v.text, tx, 25, 8, ink, 46) + txt(v.text2, tx, 36, 4, ink, 46) +
            '<rect x="' + qx + '" y="15" width="28" height="28" rx="1.5" fill="#F2F3F5"/>' + qr(v.url, qx + 2, 17, 24, '#05050C') + mark(v, d === 'left' ? 84 : 15, 50, 7, ink) + '</svg>';
        break;
      case 'door':
        var R = d === 'round', L = !!v.logo, wy = L ? 52 : (v.shop ? 41 : 45);
        s = '<svg viewBox="0 0 90 100">' + (R ? '<circle cx="45" cy="45" r="40" fill="' + bg + '"/>' : '<rect x="5" y="5" width="80" height="80" rx="6" fill="' + bg + '"/>') +
            (d === 'frame' ? '<rect x="11" y="11" width="68" height="68" rx="3" fill="none" stroke="' + ink + '" stroke-width="2"/>' : R ? '<circle cx="45" cy="45" r="34.5" fill="none" stroke="' + ink + '" stroke-width="1"/>' : '') +
            '<circle cx="45" cy="8" r="1.7" fill="#ECEDEF"/>' +
            (L ? logo(v.logo, 34, R ? 15 : 14, 22, ink) : '') + txt(v.text, 45, wy, 17, ink, R ? 54 : 60) +
            (v.shop ? '<line x1="' + (R ? 33 : 30) + '" x2="' + (R ? 57 : 60) + '" y1="' + (wy + 11) + '" y2="' + (wy + 11) + '" stroke="' + ink + '" stroke-width=".6"/>' + txt(v.shop, 45, wy + 17, 5.5, ink, R ? 40 : 56) : '') +
            (solid ? '' : txt('裏：' + (v.text2 || ''), 45, 95, 6, '#8A909C', 80)) + '</svg>'; break;
      case 'stand':
        var sw = d === 'wide' ? 104 : 64, sz = d === 'wide' ? 9 : 7;
        s = '<svg viewBox="0 0 ' + (sw + 6) + ' 34"><rect x="3" y="3" width="' + sw + '" height="28" rx="3" fill="' + bg + '"/>' +
            (solid ? '' : '<rect x="6" y="8" width="' + (sw - 6) + '" height="1.4" rx=".7" fill="#05050C" opacity=".35"/>') +
            (v.logo ? logo(v.logo, 8, 13, 12, ink) + txt(v.text, 3 + (sw + 17) / 2, 19, sz, ink, sw - 26) : txt(v.text, 3 + sw / 2, 19, sz, ink, sw - 12)) + '</svg>'; break;
      case 'tag':
        var shape = d === 'square' ? '<rect x="9" y="18" width="32" height="32" rx="5" fill="' + bg + '"/>' :
                    d === 'drop' ? '<path d="M25 14C36 24 41.5 30 41.5 37A16.5 16.5 0 0 1 8.5 37C8.5 30 14 24 25 14z" fill="' + bg + '"/>' :
                    '<circle cx="25" cy="34" r="16.5" fill="' + bg + '"/>';
        s = '<svg viewBox="0 0 50 60"><circle cx="25" cy="10" r="5" fill="none" stroke="' + bg + '" stroke-width="3"/><rect x="23.5" y="14" width="3" height="6" fill="' + bg + '"/>' + shape + mark(v, 25, d === 'drop' ? 38 : 34, 16, ink) + '</svg>'; break;
      case 'keybar':   /* 横長のキーホルダー 64×22・左に穴（made_build.py の keybar と同じ数字） */
        s = '<svg viewBox="0 0 70 28"><rect x="3" y="3" width="64" height="22" rx="' + (d === 'pill' ? 11 : 3) + '" fill="' + bg + '"/><circle cx="10" cy="14" r="2.6" fill="#ECEDEF"/>' +
            (d === 'frame' ? '<rect x="5" y="5" width="60" height="18" rx="2" fill="none" stroke="' + ink + '" stroke-width="1"/>' : '') +
            (v.logo ? logo(v.logo, 16, 6, 16, ink) + txt(v.text, 48.5, 14, 8, ink, 29) : txt(v.text, 39.5, 14, 9, ink, 45)) + '</svg>'; break;
    }
    return s;
  }
  window.MADE_RENDER = render;

  /* 3Dで見る: three.js は押したときだけ読む。完成図を立体の上面に貼り、横になぞると回る */
  function three(cb) {
    if (window.THREE) return cb();
    var sc = document.createElement('script'); sc.src = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
    sc.onload = cb; sc.onerror = function () { alert('3D を読み込めませんでした。通信を確かめてください'); }; document.head.appendChild(sc);
  }
  function rr(x, y, w, h, r) { var s = new THREE.Shape(); y = -y - h;
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; }
  function ci(cx, cy, r) { var s = new THREE.Shape(); s.absarc(cx, -cy, r, 0, Math.PI * 2, false); return s; }
  function drop() { var s = new THREE.Shape(); s.moveTo(25, -14); s.bezierCurveTo(36, -24, 41.5, -30, 41.5, -37); s.absarc(25, -37, 16.5, 0, Math.PI, true); s.bezierCurveTo(8.5, -30, 14, -24, 25, -14); return s; }
  function vbox(svg) { return svg.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number); }
  function parts(it, v, color, d) {
    var c = COL[color] || COL['白'], bg = c[0]; d = d || it.designs[0].id;
    var o = { front: render(it, v, color, d, true), body: [], tilt: -.6 }, B = function (sh, dep, z, col) { o.body.push({ s: sh, d: dep, z: z || 0, c: col || bg }); };
    switch (it.shape) {
      case 'plate': B(rr(5, 5, 46, 58, 4), 2.4, 0, '#F2F3F5'); break;
      case 'coaster': B(ci(52.5, 52.5, 47.5), 4.4); break;
      case 'card': B(rr(4, 4, 91, 55, 3), 1.6); break;
      case 'door': B(d === 'round' ? ci(45, 45, 40) : rr(5, 5, 80, 80, 6), 4); o.back = render(it, { text: v.text2 || '', shop: v.shop, logo: v.logo }, color, d, true); break;
      case 'stand': B(rr(3, 3, d === 'wide' ? 104 : 64, 28, 3), 10); o.tilt = -.9; break;
      case 'keybar': var kb = rr(3, 3, 64, 22, d === 'pill' ? 11 : 3), kh = new THREE.Path(); kh.absarc(10, -14, 2.6, 0, Math.PI * 2, true); kb.holes.push(kh); B(kb, 3); o.tilt = -.4; break;
      case 'tag': B(d === 'square' ? rr(9, 18, 32, 32, 5) : d === 'drop' ? drop() : ci(25, 34, 16.5), 3); o.ring = [25, 10]; break;
      case 'sign': o.tilt = -.12;
        if (d === 'plate') B(rr(3, 6, 124, 36, 4), 4);
        else { o.layers = '<svg viewBox="0 0 130 50">' + (v.logo ? logo(v.logo, 8, 11, 26, bg) : '') + txt(v.text, v.logo ? 79 : 65, 24, 22, bg, v.logo ? 88 : 112) + '</svg>'; o.front = null; if (d !== 'plain') B(rr(8, 38, 114, 5, 1.5), 24, -12); }
        break;
    }
    o.vb = vbox(o.front || o.layers); return o;
  }
  function tex(svg, cb) {
    var vb = vbox(svg), img = new Image();
    img.onload = function () { var k = 1024 / Math.max(vb[2], vb[3]), cv = document.createElement('canvas'); cv.width = Math.round(vb[2] * k); cv.height = Math.round(vb[3] * k);
      cv.getContext('2d').drawImage(img, 0, 0, cv.width, cv.height); var t = new THREE.CanvasTexture(cv); t.anisotropy = 4; t.encoding = THREE.sRGBEncoding; cb(t, vb); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '));
  }
  function viewer(el) {
    var R = new THREE.WebGLRenderer({ antialias: true }); R.setPixelRatio(Math.min(2, window.devicePixelRatio || 1)); R.outputEncoding = THREE.sRGBEncoding;
    el.innerHTML = ''; el.appendChild(R.domElement);
    var S = new THREE.Scene(); S.background = new THREE.Color('#ECEDEF');
    S.add(new THREE.HemisphereLight(0xffffff, 0x445066, .95)); var L = new THREE.DirectionalLight(0xffffff, .75); L.position.set(60, 90, 140); S.add(L);
    var C = new THREE.PerspectiveCamera(35, 1, 1, 5000), G = new THREE.Group(); S.add(G);
    var rx = -.6, ry = 0, touched = false, drag = null, fit = 100, gen = 0;
    function size() { var w = el.clientWidth, h = el.clientHeight; R.setSize(w, h, false); R.domElement.style.width = '100%'; R.domElement.style.height = '100%';
      C.aspect = w / h; C.updateProjectionMatrix(); C.position.set(0, 0, fit / (2 * Math.tan(17.5 * Math.PI / 180)) / Math.min(1, C.aspect) * .95); }
    el.addEventListener('pointerdown', function (e) { drag = [e.clientX, ry]; touched = true; });
    el.addEventListener('pointermove', function (e) { if (drag) ry = drag[1] + (e.clientX - drag[0]) * .012; });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (n) { el.addEventListener(n, function () { drag = null; }); });
    window.addEventListener('resize', size);
    (function loop(t) { if (!el.isConnected) return; if (!touched) ry = Math.sin(t / 1600) * .55; G.rotation.set(rx, ry, 0); if (!el.hidden) R.render(S, C); requestAnimationFrame(loop); })(0);
    function plane(t, vb, z, flip, col) {
      var m = new THREE.Mesh(new THREE.PlaneGeometry(vb[2], vb[3]), new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: .4, roughness: .75, color: col || 0xffffff, side: flip ? THREE.BackSide : THREE.FrontSide }));
      m.position.set(vb[0] + vb[2] / 2, -(vb[1] + vb[3] / 2), z); if (flip) m.scale.x = -1; return m;
    }
    return { set: function (list) {
      var my = ++gen; while (G.children.length) G.remove(G.children[0]);
      var P = list.map(function (x) { return parts(x.it, x.v, x.c, x.d); }), n = P.length, cols = Math.ceil(Math.sqrt(n)), rows = Math.ceil(n / cols);
      var cw = Math.max.apply(null, P.map(function (o) { return o.vb[2]; })) + 10, ch = Math.max.apply(null, P.map(function (o) { return o.vb[3]; })) + 10;
      fit = Math.max(cols * cw, rows * ch * 1.1); rx = Math.min.apply(null, P.map(function (o) { return o.tilt; })) === -.12 ? -.12 : -.6; size();
      P.forEach(function (o, k) {
        var g = new THREE.Group(), cx = (k % cols - (cols - 1) / 2) * cw, cy = -(Math.floor(k / cols) - (rows - 1) / 2) * ch;
        g.position.set(cx - (o.vb[0] + o.vb[2] / 2), cy + (o.vb[1] + o.vb[3] / 2), 0); G.add(g);
        var top = 0;
        o.body.forEach(function (b) { var m = new THREE.Mesh(new THREE.ExtrudeGeometry(b.s, { depth: b.d, bevelEnabled: false, curveSegments: 48 }), new THREE.MeshStandardMaterial({ color: b.c, roughness: .8 }));
          m.position.z = b.z; g.add(m); if (!b.z) top = Math.max(top, b.d); });
        if (o.ring) { var tr = new THREE.Mesh(new THREE.TorusGeometry(5, 1.5, 16, 40), new THREE.MeshStandardMaterial({ color: o.body[0].c, roughness: .8 })); tr.position.set(o.ring[0], -o.ring[1], 1.5); g.add(tr); }
        if (o.front) tex(o.front, function (t, vb) { if (my === gen) g.add(plane(t, vb, top + .05)); });
        if (o.back) tex(o.back, function (t, vb) { if (my === gen) g.add(plane(t, vb, -.05, true)); });
        if (o.layers) tex(o.layers, function (t, vb) { if (my !== gen) return; for (var i = 0; i < 16; i++) g.add(plane(t, vb, i * .55, false, i < 15 ? 0x8a8f99 : 0xffffff)); });
      });
    } };
  }
  function view3d(el, list) { three(function () { if (!el._v) el._v = viewer(el); el._v.set(list); }); }

  /* 一覧: 見本の入力で完成図を描く・業種で絞る */
  document.querySelectorAll('[data-preview]').forEach(function (el) {
    var it = item(el.dataset.preview); if (it) el.innerHTML = render(it, it.sample, it.colors[0]);
  });
  document.querySelectorAll('.scenes button').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.scenes button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      document.querySelectorAll('.made-item').forEach(function (a) { a.hidden = b.dataset.scene !== 'all' && (a.dataset.who || a.dataset.scene).split('|').indexOf(b.dataset.scene) < 0; });
    });
  });

  /* 品のページ: 入力→完成図→カート */
  var form = $('made-form');
  if (form) {
    var it = item(form.dataset.id);
    var color = function () { var r = form.querySelector('input[name=color]:checked'); return r ? r.value : it.colors[0]; };
    var design = function () { var r = form.querySelector('input[name=design]:checked'); return r ? r.value : it.designs[0].id; };
    var nfcOn = function () { var r = form.querySelector('input[name=nfc]:checked'); return !!it.nfc_add && (!r || r.value === '1'); };
    var skip = function (f) { return f.nfc_only && !nfcOn(); };
    var vals = function () { var v = {}; it.fields.forEach(function (f) { v[f.key] = skip(f) ? '' : f.type === 'logo' ? (form.dataset.logo || '') : $('f-' + f.key).value.trim(); }); return v; };
    var mode3d = false, timer = 0, last = null;
    var logoIn = $('f-logo');
    if (logoIn) {
      logoIn.addEventListener('change', function () { var fl = logoIn.files[0]; if (!fl) return; logoFrom(fl, function (b) { form.dataset.logo = b; $('f-logo-x').hidden = !b; check(); }); });
      $('f-logo-x').addEventListener('click', function () { form.dataset.logo = ''; logoIn.value = ''; $('f-logo-x').hidden = true; check(); });
    }
    document.querySelectorAll('[data-view]').forEach(function (b) { b.addEventListener('click', function () {
      mode3d = b.dataset.view === '3d'; document.querySelectorAll('[data-view]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      $('made-pv').hidden = mode3d; $('made-3d').hidden = !mode3d; if (mode3d) view3d($('made-3d'), [last]);
    }); });
    var check = function () {
      var v = vals(), msg = '', ok = true;
      it.fields.forEach(function (f) {
        var x = v[f.key];
        if (skip(f)) return;
        if (f.required && !x) ok = false;
        if (x && f.type === 'url' && !/^https:\/\/[^\s]+\.[^\s]+$/.test(x)) { ok = false; msg = 'https:// から始まるページのURLを入れてください。'; }
        if (x && f.nfc && nfcOn() && new TextEncoder().encode(x).length > 120) { ok = false; msg = 'URLが長すぎて NFC に入りません。短いURLを使ってください。'; }
        if (x && f.max && [...x].length > f.max) { ok = false; msg = f.label + 'は' + f.max + '字までです。'; }
      });
      var show = {}; it.fields.forEach(function (f) { show[f.key] = v[f.key] || (skip(f) ? '' : it.sample[f.key]) || ''; });
      if (it.nfc_add && !nfcOn()) show.nonfc = 1;
      form.querySelectorAll('[data-nfc-only]').forEach(function (el) { el.hidden = !nfcOn(); });
      if ($('made-price')) $('made-price').textContent = (it.price + (nfcOn() ? it.nfc_add : 0)).toLocaleString() + '円';
      $('made-pv').innerHTML = render(it, show, color(), design());
      last = { it: it, v: show, c: color(), d: design() };
      if (mode3d) { clearTimeout(timer); timer = setTimeout(function () { view3d($('made-3d'), [last]); }, 250); }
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
      var row = { i: it.id, d: design(), c: color(), q: q, f: vals() }; if (it.nfc_add) row.n = nfcOn() ? 1 : 0;
      cart.push(row); save(cart);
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
    var line = function (x) { var t = item(x.i); return t.name + ' / ' + dname(t, x.d) + ' / ' + x.c + ' / ' + x.q + '個' + (t.nfc_add ? (nOn(t, x) ? ' / NFCあり' : ' / NFCなし') : '') + Object.keys(x.f).map(function (k) { return x.f[k] ? ' / ' + (k === 'logo' ? 'ロゴあり' : x.f[k]) : ''; }).join(''); };
    var draw = function () {
      var cart = load(), n = cart.reduce(function (a, x) { return a + x.q; }, 0);
      list.innerHTML = cart.length ? cart.map(function (x, k) {
        var t = item(x.i); return '<li><div class="pv-s">' + render(t, vv(t, x), x.c, x.d) + '</div><span><b>' + esc(t.name) + '</b> ' + esc(dname(t, x.d)) + ' / ' + esc(x.c) + (t.nfc_add ? (nOn(t, x) ? ' / NFCあり' : ' / NFCなし') : '') + ' × ' + x.q +
          '<small>' + Object.keys(x.f).map(function (key) { return key === 'logo' ? (x.f[key] ? 'ロゴあり' : '') : esc(x.f[key]); }).filter(Boolean).join(' ・ ') + '</small></span><button type="button" data-k="' + k + '">削除</button></li>';
      }).join('') : '<li class="none">まだ入っていません。<a href="/made/">カタログから選ぶ</a></li>';
      $('made-count').textContent = n; $('made-order').disabled = !cart.length; $('made-result').hidden = true;
      list.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { var c = load(); c.splice(+b.dataset.k, 1); save(c); draw(); }); });
      $('made-3dall').hidden = !cart.length; if (!cart.length) $('made-3d').hidden = true;
      if (!$('made-3d').hidden) all3d();
    };
    var all3d = function () { view3d($('made-3d'), load().map(function (x) { return { it: item(x.i), v: vv(item(x.i), x), c: x.c, d: x.d }; })); };
    $('made-3dall').addEventListener('click', function () { $('made-3d').hidden = false; all3d(); $('made-3d').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
    $('made-order').addEventListener('click', function () {
      var cart = load(); if (!cart.length) return;
      var b = enc(JSON.stringify({ v: 3, items: cart })), chk = sum(b), no = 'SC-' + chk;
      var short = cart.map(function (x) { return item(x.i).name + '（' + dname(item(x.i), x.d) + '）' + x.c + (item(x.i).nfc_add ? (nOn(item(x.i), x) ? '・NFCあり' : '・NFCなし') : '') + ' ×' + x.q; }).join('、') + '（合計' + cart.reduce(function (a, x) { return a + x.q; }, 0) + '個）';
      $('made-no').textContent = no; $('made-lines').textContent = short;
      $('made-code').textContent = '【MADE IN SEADICE 注文】\n注文番号: ' + no + '\n' + cart.map(line).join('\n') + '\n注文コード: SC1.' + b + '.' + chk;
      var n = cart.reduce(function (a, x) { return a + x.q; }, 0);   // 注文はすべて専用出品（商品名＝注文番号）
      var yen = cart.every(function (x) { return item(x.i).price; }) ? cart.reduce(function (a, x) { return a + unit(item(x.i), x) * x.q; }, 0) - offAll(n) : 0;
      $('made-total').textContent = yen ? '合計 ' + yen.toLocaleString() + '円（税込・送料込）' + (offAll(n) ? '。まとめ買いで ' + offAll(n).toLocaleString() + '円引き' : '') : '値段は準備中です';
      $('made-code').dataset.memo = no + ' ' + short + (yen ? ' ' + yen.toLocaleString() + '円' : '');
      $('made-result').hidden = false; $('made-result').scrollIntoView({ behavior: 'smooth', block: 'start' });
      try { localStorage.setItem('made_last_order', $('made-code').textContent); } catch (e) {}
      send(no, $('made-code').textContent, short, yen);
    });
    /* 注文を SEADICE に届ける（Firestore made_orders・書くだけ。同じ注文は1回だけ） */
    var send = function (no, code, lines, yen) {
      var st = $('made-sent'), sent = {}; try { sent = JSON.parse(localStorage.getItem('made_sent')) || {}; } catch (e) {}
      var key = no + code.length; if (sent[key]) { st.textContent = '注文は SEADICE に届いています'; return; }
      st.textContent = '注文を SEADICE に送っています…';
      fetch('https://firestore.googleapis.com/v1/projects/seadiceweb/databases/(default)/documents/made_orders?key=AIzaSyDlskgg5EZdoEcj9wP-UxXxXmf-s4JJpcI', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fields: { no: { stringValue: no }, code: { stringValue: code }, lines: { stringValue: lines }, yen: { integerValue: String(yen || 0) } } })
      }).then(function (r) {
        if (!r.ok) throw 0; sent[key] = 1; try { localStorage.setItem('made_sent', JSON.stringify(sent)); } catch (e) {}
        st.textContent = '注文は SEADICE に届きました。すぐに作りはじめます';
      }).catch(function () { st.textContent = '注文を送れませんでした。通信を確かめて、もう一度「注文する」を押してください'; });
    };
    var copy = function (btn, t, label) { navigator.clipboard.writeText(t).then(function () { btn.textContent = 'コピーしました'; setTimeout(function () { btn.textContent = label; }, 1500); }); };
    $('made-copy').addEventListener('click', function () { copy($('made-copy'), $('made-code').textContent, 'コピー'); });
    $('made-copyno').addEventListener('click', function () { copy($('made-copyno'), $('made-code').dataset.memo, '注文番号をコピーして、メルカリでコメント'); if (SHOP) window.open(SHOP, '_blank', 'noopener'); });
    /* 保存: スマホは共有シート（メモ・ファイルに保存）、ほかはテキストを書き出す。中身は注文番号＋注文コード */
    $('made-save').addEventListener('click', function () {
      var t = $('made-code').textContent, name = $('made-no').textContent + '.txt', f = window.File && new File([t], name, { type: 'text/plain' });
      if (f && navigator.canShare && navigator.canShare({ files: [f] })) { navigator.share({ files: [f], title: $('made-no').textContent }).catch(function () {}); return; }
      var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([t], { type: 'text/plain' })); a.download = name; a.click();
    });
    try { var last = localStorage.getItem('made_last_order'); if (last) { $('made-last').hidden = false; $('made-lastcode').textContent = last; } } catch (e) {}
    draw();
  }
  badge();
})();
