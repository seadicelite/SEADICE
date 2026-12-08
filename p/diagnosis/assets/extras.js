// 全診断共通: シェア（リンクのコピー・端末の共有）と「要望を送る」。送信はしない（リンクを開くだけ）
(function(){
  function el(tag, cls, html){ var e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; }
  function copyBtn(){
    var b = el('button', 'share-btn share-copy', navigator.share ? '共有する' : 'リンクをコピー');
    b.type = 'button';
    b.addEventListener('click', function(){
      var url = location.href.split('#')[0];
      if (navigator.share) {
        navigator.share({title: document.title, url: url}).catch(function(){});
        return;
      }
      var done = function(){ b.textContent = 'コピーしました'; setTimeout(function(){ b.textContent = 'リンクをコピー'; }, 1800); };
      try {
        navigator.clipboard.writeText(url).then(done, function(){ prompt('このリンクをコピーしてください', url); });
      } catch (e) { prompt('このリンクをコピーしてください', url); }
    });
    return b;
  }

  var rows = document.querySelectorAll('.share-row');
  rows.forEach(function(r){
    var retry = r.querySelector('.retry-btn');
    r.insertBefore(copyBtn(), retry || null);
  });

  var main = document.querySelector('main');
  if (!main) return;
  var box = el('section', 'sd-feedback');
  var html = '';
  if (!rows.length) {
    var t = encodeURIComponent(document.title.replace(/ \|.*$/, ''));
    var u = encodeURIComponent(location.href.split('#')[0]);
    html += '<p class="sd-fb-title">役に立ったら、だれかにシェアしてください</p>' +
      '<div class="share-row sd-fb-share">' +
      '<a class="share-btn" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=' + t + '&url=' + u + '">Xでシェア</a>' +
      '<a class="share-btn" target="_blank" rel="noopener" href="https://social-plugins.line.me/lineit/share?url=' + u + '&text=' + t + '">LINEでシェア</a>' +
      '</div>';
  }
  html += '<p class="sd-fb-title">この診断への要望</p>' +
    '<p class="sd-fb-text">「こんな診断がほしい」「ここがわかりにくい」を、インスタかXのDMで送ってください。次の改善に使います。</p>' +
    '<div class="sd-fb-links">' +
    '<a class="sd-fb-btn" href="https://ig.me/m/seadice_win" target="_blank" rel="noopener">要望を送る（Instagram）</a>' +
    '<a class="sd-fb-btn" href="https://x.com/seadicewin" target="_blank" rel="noopener">要望を送る（X）</a>' +
    '</div>';
  box.innerHTML = html;
  var shareRow = box.querySelector('.sd-fb-share');
  if (shareRow) shareRow.appendChild(copyBtn());
  main.appendChild(box);

  // 結果が出たら: 「記録しました n/21 → プロフィール帳」と「次はこれ」1本を、共有ボタンの上に出す
  var note = document.querySelector('.profile-note');
  if (!note) return;
  function withList(cb){
    if (window.SD_DIAG) return cb();
    var s = document.createElement('script'); s.src = '/diagnosis/assets/list.js'; s.onload = cb; document.head.appendChild(s);
  }
  function nextStep(){
    if (!note.innerHTML || note.querySelector('.sd-mark')) return;
    withList(function(){
      var L = window.SD_DIAG || [], p = {};
      try { p = JSON.parse(localStorage.getItem('seadice_diag_profile_v1')) || {}; } catch (e) {}
      var slug = location.pathname.split('/')[2] || '';
      var n = L.filter(function(d){ return p[d.slug]; }).length;
      var saved = !!p[slug];
      note.innerHTML = '<span class="sd-mark"></span><b>' + (saved ? '診断プロフィール帳に記録しました ' : '診断プロフィール帳 ') + n + '/' + L.length + '</b><span>プロフィール帳を見る →</span>';
      var row = note.parentNode.querySelector('.share-row');
      if (row) row.parentNode.insertBefore(note, row);
      var old = note.parentNode.querySelector('.sd-next'); if (old) old.remove();
      var nx = L.filter(function(d){ return !p[d.slug] && d.slug !== slug; })[0];
      if (!nx) return;
      var a = el('a', 'sd-next');
      a.href = '/diagnosis/' + nx.slug + '/';
      a.innerHTML = '<img src="/diagnosis/assets/img/' + nx.slug + '-thumb.webp" width="900" height="315" alt="" loading="lazy">' +
        '<span class="sd-next-b"><span class="sd-next-k">次はこれ・' + nx.min + '分</span><b>' + nx.title + '</b>' +
        '<span class="cred cred-' + nx.rank + '">信ぴょう性' + nx.rank.toUpperCase() + '</span></span>';
      note.parentNode.insertBefore(a, note.nextSibling);
    });
  }
  new MutationObserver(nextStep).observe(note, {childList: true});
  nextStep();
})();
