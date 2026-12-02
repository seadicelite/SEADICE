/* SEADICE MEDIA の記事で BGM を流すボタン（全メディア共通）。
   - 右下の丸ボタン → パネル: ON/OFF・曲の選択・音量
   - 曲は SEADICE のオリジナル。ONにするまで曲は読み込まない
   - 設定（ON/OFF・曲・音量・再生位置）は端末にだけ残す。*.seadice.win では全メディア共通のクッキー、それ以外は localStorage。どこにも送らない
   - ページを移ると止まるので、ONのまま次の記事を開いたら、最初のタップで続きから流す（ブラウザの決まりで、タップ前は鳴らせない）
   - iPhone は audio.volume を変えられないので、Web Audio の GainNode で音量を変える（曲側に CORS が要る: firebase.json の /bgm/**）
   - 記事側は <script src="https://seadice.win/bgm/bgm.js" defer></script> を置くだけ */
(function () {
  if (window.__sdBgm) return;
  window.__sdBgm = 1;
  var me = document.currentScript, base = me ? me.src.replace(/[^/]*$/, '') : 'https://seadice.win/bgm/';
  var TRACKS = [ // 1曲終わると次へ。最後のあとは最初に戻る
    { f: 'after-hours-at-the-lobby.m4a', n: 'After Hours at the Lobby' },
    { f: 'gravitys-gentle-pull.m4a', n: "Gravity's Gentle Pull" },
    { f: 'midnight-at-the-window.m4a', n: 'Midnight at the Window' },
    { f: 'salt-and-citrus.m4a', n: 'Salt and Citrus' },
    { f: 'steam-on-the-windowpane.m4a', n: 'Steam on the Windowpane' },
    { f: 'where-the-orchard-ends.m4a', n: 'Where the Orchard Ends' }
  ];
  var KEY = 'sdbgm', SHARED = /(^|\.)seadice\.win$/.test(location.hostname);
  var st = { on: 0, t: 0, v: 40, pos: 0 };

  function readStore() {
    var raw = '';
    try {
      if (SHARED) { var m = document.cookie.match(/(?:^|; )sdbgm=([^;]*)/); raw = m ? decodeURIComponent(m[1]) : ''; }
      else raw = localStorage.getItem(KEY) || '';
    } catch (e) {}
    var a = raw.split('.');
    if (a.length === 4) { st.on = a[0] === '1' ? 1 : 0; st.t = Math.max(0, Math.min(TRACKS.length - 1, parseInt(a[1], 10) || 0)); st.v = Math.max(0, Math.min(100, +a[2] || 0)); st.pos = Math.max(0, +a[3] || 0); }
  }
  function save() {
    if (audio && !audio.paused) st.pos = Math.floor(audio.currentTime);
    var raw = [st.on, st.t, st.v, st.pos].join('.');
    try {
      if (SHARED) document.cookie = 'sdbgm=' + raw + ';domain=seadice.win;path=/;max-age=31536000;SameSite=Lax;Secure';
      else localStorage.setItem(KEY, raw);
    } catch (e) {}
  }
  readStore();

  var A = '#00FFD1';
  var css = '.sdbgm{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:50;font:14px/1.4 -apple-system,BlinkMacSystemFont,"Hiragino Sans",sans-serif;color:var(--text,#e2e8f0)}' +
    '.sdbgm button{all:unset;box-sizing:border-box;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.sdbgm button:focus-visible,.sdbgm input:focus-visible{outline:2px solid var(--accent,' + A + ');outline-offset:2px}' +
    '.sdbgm .m{width:48px;height:48px;border-radius:50%;display:grid;place-items:center;background:var(--card,#0C0C1A);border:1px solid var(--border,#1a1a2e);box-shadow:0 4px 16px rgba(0,0,0,.25)}' +
    '.sdbgm.on .m{color:var(--bg,#05050C);background:var(--accent,' + A + ');border-color:var(--accent,' + A + ')}' +
    '.sdbgm.wait .m{border-color:var(--accent,' + A + ');animation:sdbgmp 1.6s ease-in-out infinite}' +
    '.sdbgm svg{width:22px;height:22px;fill:currentColor;display:block}' +
    '.sdbgm .bars{display:none;gap:3px;align-items:flex-end;height:16px}.sdbgm.on .m .bars{display:flex}.sdbgm.on .m .note{display:none}' +
    '.sdbgm .bars i{width:3px;height:100%;background:currentColor;border-radius:2px;transform-origin:bottom;animation:sdbgmb 1s ease-in-out infinite}' +
    '.sdbgm .bars i:nth-child(2){animation-delay:-.4s}.sdbgm .bars i:nth-child(3){animation-delay:-.7s}' +
    '.sdbgm .p{position:absolute;right:0;bottom:60px;width:248px;max-width:calc(100vw - 32px);box-sizing:border-box;padding:14px;border-radius:16px;background:var(--card,#0C0C1A);border:1px solid var(--border,#1a1a2e);box-shadow:0 8px 32px rgba(0,0,0,.35);display:none}' +
    '.sdbgm.open .p{display:block}' +
    '.sdbgm .row{display:flex;align-items:center;gap:10px}.sdbgm .row+.row{margin-top:12px}' +
    '.sdbgm .h{flex:1;font-weight:700;letter-spacing:.08em}' +
    '.sdbgm .sw{width:52px;height:30px;border-radius:15px;background:var(--border,#1a1a2e);position:relative;transition:background .2s}' +
    '.sdbgm .sw::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:var(--text,#e2e8f0);transition:transform .2s}' +
    '.sdbgm .sw[aria-checked=true]{background:var(--accent,' + A + ')}.sdbgm .sw[aria-checked=true]::after{transform:translateX(22px);background:var(--bg,#05050C)}' +
    '.sdbgm .seg{display:flex;flex-direction:column;width:100%;gap:2px}' +
    '.sdbgm .seg button{display:flex;align-items:center;gap:8px;padding:0 10px;min-height:40px;border-radius:10px;color:var(--muted,#8592a6);font-size:13px}' +
    '.sdbgm .seg button::before{content:"";flex:none;width:6px;height:6px;border-radius:50%;background:transparent}' +
    '.sdbgm .seg button:hover{color:var(--text,#e2e8f0)}' +
    '.sdbgm .seg button[aria-checked=true]{background:var(--border,#1a1a2e);color:var(--text,#e2e8f0);font-weight:700}' +
    '.sdbgm .seg button[aria-checked=true]::before{background:var(--accent,' + A + ')}' +
    '.sdbgm .row svg{width:18px;height:18px;flex:none;color:var(--muted,#8592a6)}' +
    '.sdbgm input[type=range]{flex:1;min-width:0;height:28px;accent-color:var(--accent,' + A + ');margin:0}' +
    '.sdbgm .s{margin:12px 0 0;font-size:12px;color:var(--muted,#8592a6)}' +
    '@keyframes sdbgmb{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}' +
    '@keyframes sdbgmp{0%,100%{box-shadow:0 0 0 0 rgba(0,255,209,.35)}50%{box-shadow:0 0 0 8px rgba(0,255,209,0)}}' +
    '@media (prefers-reduced-motion:reduce){.sdbgm *{animation:none!important;transition:none!important}}' +
    '@media print{.sdbgm{display:none}}';
  var NOTE = '<svg class="note" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3v12.3A3.5 3.5 0 1 0 11 18.5V8h8V3H9z"/></svg>';
  var BARS = '<span class="bars" aria-hidden="true"><i></i><i></i><i></i></span>';
  var LO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 5V4L8 9H4z"/></svg>';
  var HI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';

  var box, main, sw, segs, range, audio, ctx, gain, fade, cur = 0;

  function ui() {
    var stl = document.createElement('style'); stl.textContent = css; document.head.appendChild(stl);
    box = document.createElement('div'); box.className = 'sdbgm';
    box.innerHTML =
      '<div class="p" role="dialog" aria-label="BGM">' +
        '<div class="row"><span class="h">BGM</span><button type="button" class="sw" role="switch" aria-label="BGM"></button></div>' +
        '<div class="row"><div class="seg" role="radiogroup" aria-label="曲">' +
          TRACKS.map(function (t, i) { return '<button type="button" role="radio" data-i="' + i + '">' + t.n + '</button>'; }).join('') +
        '</div></div>' +
        '<div class="row">' + LO + '<input type="range" min="0" max="100" step="1" aria-label="音量">' + HI + '</div>' +
        '<p class="s">SEADICE オリジナル曲</p>' +
      '</div>' +
      '<button type="button" class="m" aria-haspopup="dialog" aria-expanded="false">' + NOTE + BARS + '</button>';
    main = box.querySelector('.m'); sw = box.querySelector('.sw'); range = box.querySelector('input');
    segs = box.querySelectorAll('.seg button');
    range.value = st.v;
    document.body.appendChild(box);

    main.addEventListener('click', function () { toggle(!box.classList.contains('open')); });
    sw.addEventListener('click', function () { playing() ? stop() : play(); });
    for (var i = 0; i < segs.length; i++) segs[i].addEventListener('click', function () { pick(+this.getAttribute('data-i')); });
    range.addEventListener('input', function () { st.v = +range.value; setVol(st.v / 100); });
    range.addEventListener('change', save);
    document.addEventListener('click', function (e) { if (!box.contains(e.target)) toggle(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box.classList.contains('open')) { toggle(false); main.focus(); } });
    paint();
  }
  function toggle(open) { box.classList.toggle('open', open); main.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  function playing() { return !!(audio && !audio.paused); }
  function paint(wait) {
    var on = playing();
    box.classList.toggle('on', on);
    box.classList.toggle('wait', !!wait && !on);
    sw.setAttribute('aria-checked', on ? 'true' : 'false');
    main.setAttribute('aria-label', 'BGM（' + (on ? 'ON・' + TRACKS[st.t].n : (wait ? 'タップで続きから' : 'OFF')) + '）');
    main.title = main.getAttribute('aria-label');
    for (var i = 0; i < segs.length; i++) segs[i].setAttribute('aria-checked', i === st.t ? 'true' : 'false');
  }

  function setVol(v) {
    cur = v;
    if (gain) gain.gain.value = v * v; // 耳の感じ方に近づける
    else if (audio) try { audio.volume = v * v; } catch (e) {}
  }
  function ramp(to, done) { // 端末の volume は読み返さず、自分の値で数えて必ず終わらせる
    clearInterval(fade);
    var from = cur, i = 0, n = to > from ? 24 : 10;
    fade = setInterval(function () {
      i++; setVol(from + (to - from) * Math.min(1, i / n));
      if (i >= n) { clearInterval(fade); if (done) done(); }
    }, 50);
  }
  function wire() { // 音量のために Web Audio を通す。失敗したら audio.volume に任せる
    if (gain || !audio) return;
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (navigator.audioSession) try { navigator.audioSession.type = 'playback'; } catch (e) {} // iPhone のマナーモードでも鳴らす
      ctx = ctx || new AC();
      gain = ctx.createGain(); gain.gain.value = 0;
      ctx.createMediaElementSource(audio).connect(gain); gain.connect(ctx.destination);
    } catch (e) { gain = null; }
  }
  function load() {
    if (audio && +audio.getAttribute('data-t') === st.t) return;
    if (audio) audio.pause();
    gain = null;
    audio = new Audio();
    audio.crossOrigin = 'anonymous';
    audio.setAttribute('data-t', st.t); audio.preload = 'auto';
    audio.src = base + TRACKS[st.t].f;
    audio.addEventListener('pause', function () { paint(); });
    audio.addEventListener('play', function () { paint(); });
    audio.addEventListener('ended', function () { if (st.on) pick((st.t + 1) % TRACKS.length, 1); });
    wire();
  }
  function play() {
    load();
    if (st.pos && !audio.currentTime) {
      var p = st.pos;
      audio.addEventListener('loadedmetadata', function () { try { audio.currentTime = p % (audio.duration || p + 1); } catch (e) {} }, { once: true });
    }
    if (ctx && ctx.state === 'suspended') ctx.resume();
    setVol(0);
    var r = audio.play();
    st.on = 1; st.pos = 0; save();
    if (r && r.catch) r.catch(function () { waitTap(); });
    ramp(st.v / 100);
    if ('mediaSession' in navigator && window.MediaMetadata) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({ title: TRACKS[st.t].n, artist: 'SEADICE' });
        navigator.mediaSession.setActionHandler('nexttrack', function () { pick((st.t + 1) % TRACKS.length, 1); });
        navigator.mediaSession.setActionHandler('previoustrack', function () { pick((st.t + TRACKS.length - 1) % TRACKS.length, 1); });
      } catch (e) {}
    }
  }
  function stop() { st.on = 0; save(); paint(); ramp(0, function () { if (!st.on && audio) audio.pause(); }); }
  function pick(i, auto) {
    if (i === st.t && !auto) { if (!playing()) play(); return; }
    st.t = i; st.pos = 0;
    if (audio) { audio.pause(); audio = null; gain = null; }
    play(); paint();
  }
  function waitTap() { // ONのまま来たページ: 最初のタップで続きから
    paint(true);
    var evs = ['pointerup', 'touchend', 'keydown'];
    function go(e) { clean(); if (box.contains(e.target)) return; if (st.on && !playing()) play(); }
    function clean() { evs.forEach(function (n) { document.removeEventListener(n, go, true); }); }
    evs.forEach(function (n) { document.addEventListener(n, go, true); });
  }
  window.addEventListener('pagehide', save);
  document.addEventListener('visibilitychange', function () { if (document.hidden) save(); });

  function init() { ui(); if (st.on) waitTap(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
