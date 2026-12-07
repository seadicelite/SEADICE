(function(){
  var dataEl = document.getElementById('quiz-data');
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var listEl = document.getElementById('quiz-questions');
  var resultEl = document.getElementById('quiz-result');
  var progressBar = document.getElementById('quiz-progress-bar');
  var progressLabel = document.getElementById('quiz-progress-label');
  var progressWrap = document.getElementById('quiz-progress-wrap');
  var introEl = document.getElementById('quiz-intro');
  var startBtn = document.getElementById('quiz-start-btn');

  var total = data.questions.length;
  var typeKeys = Object.keys(data.types);
  var answers = new Array(total).fill(null);
  var current = 0;

  // 診断プロフィール帳: 結果はこの端末のブラウザにだけ保存する
  var PROFILE_KEY = 'seadice_diag_profile_v1';
  var slug = location.pathname.replace(/^\/diagnosis\//, '').replace(/\/.*$/, '');
  function loadProfile(){
    try { return JSON.parse(localStorage.getItem(PROFILE_KEY)) || {}; } catch (e) { return {}; }
  }
  function saveToProfile(key, t){
    try {
      var p = loadProfile();
      p[slug] = {key: key, name: t.name, color: t.color || '#ff6b81', at: (function(d){ return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); })(new Date())};
      localStorage.setItem(PROFILE_KEY, JSON.stringify(p));
      return true;
    } catch (e) { return false; }
  }

  var ICONS = [
    '<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="8" fill="#fff" fill-opacity=".9"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none"><rect x="5" y="5" width="14" height="14" rx="4" transform="rotate(45 12 12)" fill="#fff" fill-opacity=".9"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none"><polygon points="12,4 20,20 4,20" fill="#fff" fill-opacity=".9"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none"><polygon points="12,3 20,8 20,16 12,21 4,16 4,8" fill="#fff" fill-opacity=".9"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none"><path d="M12 2l2.4 7.2H22l-6 4.6 2.3 7.2L12 16.4 5.7 21l2.3-7.2-6-4.6h7.6z" fill="#fff" fill-opacity=".9"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none"><rect x="4" y="4" width="16" height="16" rx="6" fill="#fff" fill-opacity=".9"/></svg>'
  ];

  function updateProgress(){
    var pct = (current / total) * 100;
    progressBar.style.width = pct + '%';
    progressLabel.textContent = Math.min(current + 1, total) + ' / ' + total;
  }

  var busy = false;
  // スマホ: 次の質問の頭が画面の外にあれば、進み具合のバーの下まで戻す
  function keepInView(){
    var top = listEl.getBoundingClientRect().top;
    if (top < 0 || top > innerHeight * 0.6) window.scrollTo({top: Math.max(0, scrollY + top - 120), behavior: 'smooth'});
  }

  function renderQuestion(){
    updateProgress();
    listEl.innerHTML = '';
    var q = data.questions[current];
    var block = document.createElement('div');
    block.className = 'q-block';
    var title = document.createElement('p');
    title.className = 'q-title';
    title.innerHTML = '<span class="q-num">Q' + (current + 1) + '</span>' + q.q;
    block.appendChild(title);

    var optList = document.createElement('div');
    optList.className = 'q-opt-list';
    q.options.forEach(function(opt, oi){
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'q-opt' + (answers[current] === oi ? ' q-opt-on' : '');
      btn.innerHTML = '<span class="q-opt-dot"></span><span>' + opt.text + '</span>';
      btn.addEventListener('click', function(){
        if (busy) return;
        busy = true;
        answers[current] = oi;
        btn.classList.add('q-opt-tap');
        setTimeout(function(){
          busy = false;
          if (current < total - 1) {
            current++;
            renderQuestion();
            keepInView();
          } else {
            showResult();
          }
        }, 160);
      });
      optList.appendChild(btn);
    });
    block.appendChild(optList);

    var back = document.createElement('button');
    back.type = 'button';
    back.className = 'q-back';
    back.textContent = '← 前の質問に戻る';
    back.disabled = current === 0;
    back.addEventListener('click', function(){
      if (current > 0) { current--; renderQuestion(); keepInView(); }
    });
    block.appendChild(back);

    listEl.appendChild(block);
  }

  function showResult(){
    var scores = {};
    typeKeys.forEach(function(k){ scores[k] = 0; });
    data.questions.forEach(function(q, qi){
      var oi = answers[qi];
      if (oi === null) return;
      var opt = q.options[oi];
      scores[opt.type] = (scores[opt.type] || 0) + (opt.weight || 1);
    });
    var bestKey = typeKeys[0];
    typeKeys.forEach(function(k){ if (scores[k] > scores[bestKey]) bestKey = k; });
    var t = data.types[bestKey];
    var typeIndex = typeKeys.indexOf(bestKey);

    progressWrap.style.display = 'none';
    listEl.style.display = 'none';
    resultEl.style.display = 'block';
    var card = resultEl.querySelector('.result-card');
    card.style.setProperty('--type-color', t.color || '#ff6b81');
    resultEl.querySelector('.result-icon').innerHTML = ICONS[typeIndex % ICONS.length];
    resultEl.querySelector('.result-type').textContent = data.resultLabel || '診断結果';
    resultEl.querySelector('.result-name').textContent = t.name;
    resultEl.querySelector('.result-desc').innerHTML = t.desc;
    var shareText = encodeURIComponent(data.shareTitle + ' → 結果は「' + t.name + '」でした');
    var url = encodeURIComponent(location.href);
    resultEl.querySelector('.share-twitter').href = 'https://twitter.com/intent/tweet?text=' + shareText + '&url=' + url;
    resultEl.querySelector('.share-line').href = 'https://social-plugins.line.me/lineit/share?url=' + url + '&text=' + shareText;
    var saved = saveToProfile(bestKey, t);
    var note = resultEl.querySelector('.profile-note');
    if (!note) {
      note = document.createElement('a');
      note.className = 'profile-note';
      note.href = '/diagnosis/profile/';
      card.appendChild(note);
    }
    var count = Object.keys(loadProfile()).length;
    note.innerHTML = saved
      ? '<b>診断プロフィール帳に記録しました</b><span>' + count + '本の診断を記録済み・プロフィール帳を見る →</span>'
      : '<b>診断プロフィール帳</b><span>全部の結果を1枚にまとめる →</span>';
    window.scrollTo({top: 0, behavior: 'smooth'});
  }

  if (introEl && slug) {
    var prev = loadProfile()[slug];
    if (prev && startBtn) {
      var prevEl = document.createElement('p');
      prevEl.className = 'prev-result';
      prevEl.innerHTML = '前回の結果: <b style="color:' + prev.color + '">' + prev.name + '</b>（' + prev.at + '）';
      startBtn.parentNode.insertBefore(prevEl, startBtn.nextSibling);
    }
  }

  if (startBtn) {
    startBtn.addEventListener('click', function(){
      introEl.style.display = 'none';
      progressWrap.style.display = 'block';
      listEl.style.display = 'block';
      window.scrollTo({top: 0, behavior: 'smooth'});
    });
  }

  var retryBtn = resultEl.querySelector('.retry-btn');
  if (retryBtn) {
    retryBtn.addEventListener('click', function(){
      answers = new Array(total).fill(null);
      current = 0;
      progressWrap.style.display = 'block';
      listEl.style.display = 'block';
      resultEl.style.display = 'none';
      renderQuestion();
      window.scrollTo({top: 0, behavior: 'smooth'});
    });
  }

  renderQuestion();
})();
