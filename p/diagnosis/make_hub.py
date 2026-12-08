#!/usr/bin/env python3
"""診断の一覧（1か所で管理）から、次の2つを作る。
- assets/list.js … 結果画面の「次はこれ」と診断プロフィール帳が使う一覧（window.SD_DIAG）
- index.html の <!--hub:start--> 〜 <!--hub:end--> の間（おすすめ・目的別の一覧・ランクの説明）
新しい診断を足すときは DIAG に1行足して python3 p/diagnosis/make_hub.py。
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 並びは信ぴょう性の高い順。cat は目的。rec=False は結果を記録しない「答え合わせ」
# (slug, 一覧の題名, ひとこと, cat, rank, 分, プロフィール帳のラベル, 短い題名, rec)
DIAG = [
    ("bigfive-tipi", "ビッグファイブ性格診断（10問）", "研究で確かめられた10問で、5つの特性を点数に", "self", "a", 1, "ビッグファイブ（いちばん高い特性）", "ビッグファイブ性格診断", True),
    ("attachment-style", "愛着スタイル診断（9問）", "恋人・友人・親ごとに、見捨てられ不安と回避を点数に", "love", "a", 1, "愛着スタイル", "愛着スタイル診断", True),
    ("self-esteem", "自己肯定感診断（10問）", "研究で最も使われる10問で、自己肯定感を点数に", "life", "a", 1, "自己肯定感", "自己肯定感診断", True),
    ("conscientiousness", "誠実性診断（10問）", "きちんとさ・計画性・最後までやる力を点数に", "self", "b", 1, "誠実性", "誠実性診断", True),
    ("self-compassion", "セルフ・コンパッション診断（12問）", "つらいときの「自分へのやさしさ」を点数に", "life", "b", 2, "自分へのやさしさ", "セルフ・コンパッション診断", True),
    ("optimism", "楽観性診断（10問）", "楽観的？悲観的？研究でいちばん使われている10問で", "life", "b", 1, "楽観性", "楽観性診断", True),
    ("life-satisfaction", "人生満足度診断（5問）", "幸福研究で世界中で使われる5問で、人生の満足度を点数に", "life", "b", 1, "人生満足度", "人生満足度診断", True),
    ("chronotype", "朝型・夜型診断（5問）", "睡眠研究で使われている5問で、朝型か夜型かを5段階で", "life", "b", 1, "朝型・夜型", "朝型・夜型診断", True),
    ("procrastination", "先延ばし度診断（9問）", "先延ばし研究の9問で、先延ばしのしやすさを点数に", "life", "b", 1, "先延ばし度", "先延ばし度診断", True),
    ("smartphone", "スマホ依存度チェック（10問）", "研究で使われている10問。日本の大人約10万件の平均とくらべる", "life", "b", 1, "スマホ依存度", "スマホ依存度チェック", True),
    ("dark-tetrad", "サイコパス診断（28問）", "4つの「ダークな性格」（策士・特別・ワイルド・いじわる）を点数に", "self", "b", 3, "ダークな性格（いちばん高い特性）", "サイコパス診断", True),
    ("crt", "バットとボール問題に挑戦（3問）", "直感の答えはほぼ不正解。じっくり考える力を試す", "self", "b", 1, "じっくり考える力", "バットとボール問題", True),
    ("saifu-no-himo", "財布の紐診断（12問）", "弱い「売る側の仕掛け」と、対抗のしかたがわかる", "self", "c", 1, "財布の紐", "財布の紐診断", True),
    ("loss-aversion", "損失回避度チェック（3問）", "3つの賭けで、損を得の何倍に感じるかがわかる", "self", "c", 1, "損の感じ方", "損失回避度チェック", True),
    ("enneagram", "エニアグラム性格診断（27問）", "9タイプそれぞれの点数と、上位タイプの差がわかる", "self", "c", 3, "エニアグラム（いちばん高いタイプ）", "エニアグラム性格診断", True),
    ("mbti-lite", "簡易MBTI風 4気質診断", "分析家・外交官・番人・探検家の4つから（16タイプではありません）", "self", "c", 1, "気質タイプ（MBTI風）", "簡易MBTI風 4気質診断", True),
    ("trolley", "トロッコ問題 世界7万人とくらべる", "3つの場面に答えて、42か国の回答と比較", "self", "d", 1, "道徳判断（トロッコ問題）", "トロッコ問題", True),
    ("hidden-personality", "「隠れた性格」診断", "普段は見せていない一面を、遊びで", "self", "d", 1, "隠れた性格", "「隠れた性格」診断", True),
    ("renai-type", "恋愛タイプ診断", "一途型・自由型・尽くす型など5タイプ", "love", "d", 1, "恋愛タイプ", "恋愛タイプ診断", True),
    ("career-type", "キャリア適性タイプ診断", "仕事で力を発揮しやすいタイプを6つから", "self", "d", 1, "キャリアタイプ", "キャリア適性タイプ診断", True),
    ("stress-type", "ストレス対処タイプ診断", "ストレスの溜め方・逃し方を5タイプで", "life", "d", 1, "ストレス対処タイプ", "ストレス対処タイプ診断", True),
    ("blood-type", "血液型性格診断は当たる？", "1万人以上の調査でわかった本当のところ", "check", "d", 1, "", "血液型性格診断", False),
    ("right-left-brain", "右脳派・左脳派は本当にある？", "1,011人の脳を調べた研究の答え", "check", "d", 1, "", "右脳派・左脳派", False),
    ("learning-style", "学習スタイル診断は当たる？", "型に合わせた勉強は効く？研究で答え合わせ", "check", "d", 1, "", "学習スタイル診断", False),
]
CATS = [("self", "自分を知る"), ("love", "恋愛・人づきあい"), ("life", "心と生活"), ("check", "答え合わせ")]
CATN = dict(CATS)
PICK = ["bigfive-tipi", "attachment-style", "self-esteem"]
RANKS = [("a", "研究で確かめられた尺度"), ("b", "研究の尺度・日本語は未確認"), ("c", "裏付けが弱い・質問は独自"), ("d", "楽しむための診断")]


def list_js():
    rows = [{"slug": s, "title": short, "label": lab, "rank": r, "min": m} for s, _, _, _, r, m, lab, short, rec in DIAG if rec]
    js = ("// make_hub.py が作る。手で直さない。結果を記録する診断の一覧（信ぴょう性の高い順）\n"
          "window.SD_DIAG = " + json.dumps(rows, ensure_ascii=False, indent=0).replace("\n", "") + ";\n")
    (ROOT / "assets" / "list.js").write_text(js, encoding="utf-8")
    return len(rows)


def hub(nrec):
    by = {d[0]: d for d in DIAG}
    nchk = len(DIAG) - nrec
    pick = "".join(
        f'    <a class="rank-item" href="/diagnosis/{s}/">\n'
        f'      <img class="rank-thumb" src="/diagnosis/assets/img/{s}-thumb.webp" width="900" height="315" alt="" loading="eager">\n'
        f'      <span class="rank-body">\n        <p class="rank-title">{by[s][1]}</p>\n'
        f'        <p class="rank-meta"><span class="cred cred-{by[s][4]}">{by[s][4].upper()}</span>{by[s][2]}</p>\n      </span>\n    </a>\n'
        for s in PICK)
    legend = "".join(f'<li><span class="cred cred-{r}">{r.upper()}</span>{t}</li>' for r, t in RANKS)
    chips = '    <button type="button" class="filter-chip active" data-filter="all">すべて</button>\n' + "".join(
        f'    <button type="button" class="filter-chip" data-filter="{c}">{n}</button>\n' for c, n in CATS)
    cards = "".join(
        f'    <a class="diag-card" href="/diagnosis/{s}/" data-category="{cat}">\n'
        f'      <img class="diag-thumb" src="/diagnosis/assets/img/{s}-thumb.webp" width="900" height="315" alt="" loading="lazy">\n'
        f'      <span class="diag-body">\n'
        f'        <span class="diag-tags"><span class="cred cred-{r}">信ぴょう性{r.upper()}</span><span class="diag-tag">{CATN[cat]}</span><span class="diag-min">{m}分</span></span>\n'
        f'        <p class="diag-title">{t}</p>\n        <p class="diag-meta">{meta}</p>\n      </span>\n    </a>\n'
        for s, t, meta, cat, r, m, _, _, _ in DIAG)
    return f"""<!--hub:start-->
  <div class="stat-row">
    <span class="stat-pill"><b>{nrec}</b>本の診断＋<b>{nchk}</b>本の答え合わせ</span>
    <span class="stat-pill"><b>無料</b>・登録不要</span>
    <span class="stat-pill">約<b>1分</b>で結果</span>
  </div>

  <div class="section-head">
    <h2>まずはこの3本</h2>
    <p class="en">PICK UP</p>
  </div>
  <div class="rank-list">
{pick}  </div>

  <div class="section-head">
    <h2>目的から選ぶ</h2>
    <p class="en">ALL</p>
  </div>
  <ul class="rank-legend">{legend}<li><a href="/diagnosis/rank/">ランクの決め方 →</a></li></ul>
  <div class="filter-row" id="filter-row">
{chips}  </div>

  <div class="diag-list" id="diag-list">
{cards}  </div>

  <a class="profile-banner" href="/diagnosis/profile/">
    <svg viewBox="0 0 40 40" width="40" height="40" aria-hidden="true"><rect x="7" y="4" width="26" height="32" rx="4" fill="#111318"/><rect x="12" y="11" width="16" height="3" rx="1.5" fill="#fff"/><rect x="12" y="18" width="16" height="3" rx="1.5" fill="#2F7BFF"/><rect x="12" y="25" width="10" height="3" rx="1.5" fill="#fff"/></svg>
    <span><b>診断プロフィール帳</b><span>{nrec}本の結果が自動でたまり、1枚の画像にまとまる →</span></span>
  </a>
  <a class="profile-banner rank-banner" href="/diagnosis/rank/">
    <svg viewBox="0 0 40 40" width="40" height="40" aria-hidden="true"><rect x="4" y="22" width="8" height="14" rx="2" fill="#111318"/><rect x="16" y="14" width="8" height="22" rx="2" fill="#111318"/><rect x="28" y="5" width="8" height="31" rx="2" fill="#2F7BFF"/></svg>
    <span><b>信ぴょう性ランク</b><span>その診断はどれくらい科学的？ A〜Dの決め方と一覧 →</span></span>
  </a>
<!--hub:end-->"""


def main():
    nrec = list_js()
    p = ROOT / "index.html"
    h = p.read_text(encoding="utf-8")
    body = hub(nrec)
    if "<!--hub:start-->" in h:
        h = re.sub(r"<!--hub:start-->.*?<!--hub:end-->", lambda m: body, h, flags=re.S)
    else:
        # 初回: stat-row から一覧の終わり（アプリの見出しの前）までを置きかえる
        a = h.index('  <div class="stat-row">')
        b = h.index('  <div class="section-head app-head">')
        h = h[:a] + body + "\n\n" + h[b:]
    p.write_text(h, encoding="utf-8")
    print("ok hub", nrec, "+", len(DIAG) - nrec)


if __name__ == "__main__":
    main()
