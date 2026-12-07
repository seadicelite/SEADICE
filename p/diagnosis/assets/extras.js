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
})();
