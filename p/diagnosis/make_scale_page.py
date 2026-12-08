#!/usr/bin/env python3
"""研究の尺度の診断ページを、設定ファイル（specs/{slug}.json）から作る。
使い方: python3 p/diagnosis/make_scale_page.py specs/sd3.json [...]
作ったあと scripts/apply_page_type.py use で見た目を当てる（このスクリプトが呼ぶ）。
点数の計算は共通エンジン /diagnosis/assets/likert.js（結果は診断プロフィール帳に自動で記録）。
"""
import html, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
RANK_LABEL = {"a": "A", "b": "B", "c": "C", "d": "D"}


def esc(t):
    return html.escape(t, quote=True)


def strip(h):
    import re
    return re.sub(r"<[^>]+>", "", h)


def build(spec):
    s = spec
    slug = s["slug"]
    url = f"https://seadice.win/diagnosis/{slug}/"
    og = f"https://seadice.win/diagnosis/assets/img/{slug}-og.png"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SEADICE", "item": "https://seadice.win/"},
            {"@type": "ListItem", "position": 2, "name": "診断", "item": "https://seadice.win/diagnosis/"},
            {"@type": "ListItem", "position": 3, "name": s["short"], "item": url}]},
        {"@type": ["Quiz", "WebApplication"], "name": strip(s["h1"].replace("<br>", "")), "applicationCategory": "LifestyleApplication",
         "operatingSystem": "Web", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
         "publisher": {"@id": "https://seadice.win/#organization"}, "url": url, "inLanguage": "ja",
         "datePublished": s["date"], "dateModified": s["date"], "citation": s["citation"]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in s["faq"]]}]}
    about = "".join(f"    <h2>{h}</h2>\n    {body}\n\n" for h, body in s["about"])
    faq = "".join(f'    <h3 class="faq-q">{q}</h3>\n    <p class="faq-a">{a}</p>\n' for q, a in s["faq"])
    refs = "".join(f"      <li>{r}</li>\n" for r in s["refs"])
    rel = "".join(f'      <a class="diag-card" href="{h}"><span class="diag-body"><span class="diag-title">{t}</span></span></a>\n' for h, t in s["related"])
    ev = s.get("evidence", "")
    n = len(s["data"]["items"])
    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(s['title'])} | SEADICE 診断</title>
  <meta name="description" content="{esc(s['description'])}">
  <meta name="author" content="SEADICE">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#f6f7f9">
  <link rel="canonical" href="{url}">
  <link rel="icon" type="image/png" href="/favicon.png">
  <link rel="stylesheet" href="/diagnosis/assets/style.css">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="SEADICE">
  <meta property="og:title" content="{esc(s['title'])} | SEADICE 診断">
  <meta property="og:description" content="{esc(s['ogDesc'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og}">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
</head>
<body class="t-use">
<header>
  <nav aria-label="ページナビゲーション">
    <a href="/" class="nav-logo">SEADICE</a>
  </nav>
</header>
<main>
  <div id="quiz-intro">
  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/diagnosis/">診断</a> / {s['short']}</p>
  <p class="section-label">Diagnosis</p>
  <h1>{s['h1']}</h1>
  <p class="cred-row"><a class="cred cred-{s['rank']}" href="/diagnosis/rank/">信ぴょう性 <b>{RANK_LABEL[s['rank']]}</b></a>{s['rankNote']}</p>
  <p class="hero-desc">{s['heroDesc']}</p>

  <figure class="hero hero-art"><img src="/diagnosis/assets/img/{slug}-art.webp" width="900" height="500" alt="" loading="eager" fetchpriority="high"></figure>

    <button type="button" id="quiz-start-btn" class="quiz-start-btn">診断をはじめる（{s['minutes']}分・全{n}問）</button>
  </div>

  <div id="quiz-progress-wrap">
    <div class="quiz-progress"><div class="quiz-progress-bar" id="quiz-progress-bar"></div></div>
    <p class="quiz-step-label"><span>質問</span><span id="quiz-progress-label">1 / {n}</span></p>
  </div>
  <div id="quiz-questions"></div>

  <div id="quiz-result">
    <div class="result-card" style="--type-color:#2F7BFF">
      <p class="result-type">{s['resultType']}</p>
      <h2 class="result-name" style="margin-top:0;font-size:22px">{s['resultName']}</h2>
      <p class="sc-note">{s['scNote']}</p>
{'      <div class="total-box"></div>' + chr(10) if s['data'].get('total') else ''}      <div class="sc-list"></div>
      <div class="tori">
        <p class="tori-title">わたしの取扱説明書</p>
        <ul class="tori-list"></ul>
      </div>
      <p class="sc-note" style="margin:18px 0 0;text-align:left">{s['caution']}</p>
      <div class="share-row">
        <a class="share-btn share-twitter" target="_blank" rel="noopener">Xでシェア</a>
        <a class="share-btn share-line" target="_blank" rel="noopener">LINEでシェア</a>
        <button type="button" class="retry-btn">もう一度診断する</button>
      </div>
      <a class="profile-note" href="/diagnosis/profile/"></a>
    </div>
  </div>

  <section class="about">
{about}    <h2>よくある質問</h2>
{faq}
    <h2>出典</h2>
    <ul class="ref-list">
{refs}    </ul>
  </section>

  <div class="related-box">
    <p class="related-title">他の診断も見る</p>
    <div class="diag-list">
{rel}    </div>
  </div>

  <script type="application/json" id="scale-data">
{json.dumps(s['data'], ensure_ascii=False, indent=1)}
  </script>
  <script src="/diagnosis/assets/likert.js"></script>
{ev}  <script src="/diagnosis/assets/extras.js" defer></script>
</main>
<footer>
<p class="sd-updated">最終更新: {s['dateJa']}</p>
  <p><a href="/">SEADICE</a> &nbsp;|&nbsp; &copy; 2026 SEADICE · <a href="/about/">運営者情報</a></p>
</footer>
</body>
</html>
"""
    out = ROOT / slug / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    subprocess.run([sys.executable, str(REPO / "scripts" / "apply_page_type.py"), "use", str(out)], check=True, cwd=REPO)
    print("ok", out)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        build(json.loads((ROOT / p).read_text(encoding="utf-8")))
