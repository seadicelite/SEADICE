#!/usr/bin/env python3
"""SEADICE CRAFT（3Dプリントの工房、seadice.win/kobo/）を kobo/posts.json から作る。

使い方: python3 scripts/build_kobo.py
- 記事を足すときは kobo/posts.json の先頭に1件足して実行する
- 記事ごとの prints（1回の印刷の実測）は /kobo/data/ の表に自動で集まる
- 印刷していないことは書かない。数字には機械・素材・設定・日付が付く
書き出し後に scripts/apply_page_type.py で read / show のデザインを当てる。"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "kobo/posts.json"
ITEMS = ROOT / "kobo/items.json"
DESIGNS = ROOT / "kobo/designs/out"
OUT = ROOT / "p/kobo"
URL = "https://seadice.win/kobo/"
NAME = "SEADICE CRAFT"
TAGLINE = "作って、測って、書く。"
LEAD = "3Dプリンターとアプリで物を作る、SEADICE の開発ブログ。印刷のたびに、時間・グラム・素材代と失敗をそのまま残します。"
MACHINE = "Bambu Lab A1 mini Combo"
# Bambu Lab の紹介リンク（2026-12-10 ユーザー: /kobo/ と動画の説明に載せる。載せる所には「紹介リンク」と必ず書く）
REFERRAL = "https://jp.store.bambulab.com/referral/3dprinter?ref=EIQIYT01GJNU&skr=yes"
PUB = {"@type": "Organization", "@id": "https://seadice.win/#organization", "name": "SEADICE", "url": "https://seadice.win/"}
e = html.escape

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{background:#05050C;color:#e2e8f0;font-family:-apple-system,'Helvetica Neue','Hiragino Sans',sans-serif;line-height:1.8}
nav{display:flex;justify-content:space-between;align-items:center;height:56px;padding:0 var(--sd-g,16px);border-bottom:1px solid #1a1a2e}
nav a{color:#7c8aa0;text-decoration:none;font-size:13px}nav .nav-logo{font-weight:800;letter-spacing:.15em;font-size:15px}
article,main{padding-top:24px;padding-bottom:64px}.breadcrumb{font-size:12px;color:#7c8aa0;margin-bottom:16px}.breadcrumb a{color:#7c8aa0}
.tag{display:inline-block;font-size:12px;color:#2F7BFF;border:1px solid #2F7BFF;border-radius:4px;padding:1px 8px}
h1{font-size:clamp(24px,6vw,34px);margin:10px 0 6px}.meta{font-size:13px;color:#7c8aa0}
.lead{color:#b6c0cf;margin:8px 0 0;max-width:620px}
.kb-data{border:1px solid #2a2a44;border-radius:8px;padding:14px 16px;margin:2em 0}.kb-data h2{font-size:15px;margin:0 0 8px;padding:0;border:0}
.kb-data dl{display:grid;grid-template-columns:7em 1fr;gap:4px 12px;font-size:14px}.kb-data dt{color:#7c8aa0}.kb-data dd{font-variant-numeric:tabular-nums}
.kb-data p{font-size:13px;color:#7c8aa0;margin:8px 0 0}
.tbl{overflow-x:auto;margin:1em 0}table{border-collapse:collapse;font-size:13px;min-width:640px;width:100%}th,td{border-bottom:1px solid #1a1a2e;padding:8px 6px;text-align:left;white-space:nowrap}th{color:#7c8aa0;font-weight:600}td.n{text-align:right;font-variant-numeric:tabular-nums}
.ng{color:#fca5a5}.ok{color:#2F7BFF}
.kb-stats{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:20px 0}@media(min-width:600px){.kb-stats{grid-template-columns:repeat(4,1fr)}}
.kb-stats div{border:1px solid #2a2a44;border-radius:8px;padding:12px}.kb-stats b{display:block;font-size:26px;font-variant-numeric:tabular-nums}.kb-stats span{font-size:13px;color:#7c8aa0}
.kb-rules{list-style:none;display:grid;gap:8px;margin:20px 0}@media(min-width:600px){.kb-rules{grid-template-columns:repeat(3,1fr)}}
.kb-ref{font-size:13px;color:#7c8aa0;margin:10px 0 0}.kb-ref a{color:#7dd3fc}
.kb-rules li{display:flex;gap:10px;align-items:flex-start;border:1px solid #2a2a44;border-radius:8px;padding:12px;font-size:14px}
.kb-rules svg{width:22px;height:22px;flex:none;fill:none;stroke:#2F7BFF;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
h2.sec{font-size:13px;letter-spacing:.14em;color:#7c8aa0;margin:36px 0 12px}
.kb-list{display:grid;gap:12px}@media(min-width:600px){.kb-list{grid-template-columns:1fr 1fr}}
.card{display:block;border:1px solid #2a2a44;border-radius:8px;padding:14px 16px;color:#e2e8f0;text-decoration:none}.card:hover{border-color:#2F7BFF}
.card .t{font-weight:700;margin:6px 0 4px;line-height:1.5}.card .d{font-size:13px;color:#b6c0cf}.card time{font-size:12px;color:#7c8aa0}
.empty{border:1px dashed #2a2a44;border-radius:8px;padding:16px;font-size:14px;color:#7c8aa0}
.more{display:inline-block;margin-top:14px;padding:10px 0;color:#7dd3fc;font-weight:700;font-size:14px}
.src{font-size:13px}.src li{margin:.3em 0}.back{display:inline-block;margin-top:32px;color:#7dd3fc}
.kb-gal{display:grid;gap:10px;grid-template-columns:repeat(3,minmax(0,1fr))}@media(min-width:600px){.kb-gal{grid-template-columns:repeat(4,minmax(0,1fr))}}.kb-gal figure{margin:0}.kb-gal img{width:100%;height:auto;border-radius:6px;display:block}.kb-gal figcaption{font-size:12px;color:#94a3b8;margin-top:4px;text-align:center}
.kb-items{display:grid;gap:12px;grid-template-columns:1fr 1fr}@media(min-width:600px){.kb-items{grid-template-columns:repeat(3,1fr)}}
.item{display:block;border:1px solid #2a2a44;border-radius:8px;overflow:hidden;color:#e2e8f0;text-decoration:none}.item:hover{border-color:#2F7BFF}
.item img{display:block;width:100%;height:auto;background:#d9dde3}.item p{padding:10px 12px;font-size:14px;font-weight:700;line-height:1.5}
.item small{display:block;font-weight:400;font-size:12px;color:#7c8aa0;margin-top:2px}
.fig{display:block;width:100%;max-width:480px;height:auto;border-radius:8px;background:#d9dde3;margin:16px 0}
.dl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.dl a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid #2F7BFF;border-radius:6px;color:#2F7BFF;text-decoration:none;font-size:14px}
.status{display:inline-block;font-size:12px;color:#05050C;background:#7c8aa0;border-radius:4px;padding:1px 8px;margin-left:6px}.status.done{background:#2F7BFF}
.sd-tool{border:1px solid #2a2a44;border-radius:8px;padding:16px;margin:16px 0;background:#0C0C1A}
.sd-tool label{display:block;font-size:14px;margin-bottom:6px}.sd-tool textarea{width:100%;min-height:120px;font:inherit;font-size:16px;color:#e2e8f0;background:#05050C;border:1px solid #2a2a44;border-radius:6px;padding:12px}
.sd-tool output{display:block;word-break:break-all;font-size:13px;color:#b6c0cf;background:#05050C;border:1px solid #1a1a2e;border-radius:6px;padding:10px;margin:10px 0;min-height:44px}
.sd-tool button{min-height:48px;padding:0 18px;border:0;border-radius:6px;background:#2F7BFF;color:#05050C;font:inherit;font-weight:700;cursor:pointer}
.fit{list-style:none;display:grid;gap:6px;margin:10px 0;font-size:14px}.fit li{display:flex;justify-content:space-between;border-bottom:1px solid #1a1a2e;padding:6px 0}
.body ol,.body ul{padding-left:1.4em;margin:.8em 0}.body li{margin:.3em 0}.body a,.lead a{color:#7dd3fc}
body.t-use .body h2{font-size:20px;margin:1.6em 0 .5em;padding-left:12px;border-left:3px solid #2F7BFF}
.buy{border:1px solid #2F7BFF;border-radius:8px;padding:16px;margin:16px 0}.price{font-size:28px;font-weight:800;font-variant-numeric:tabular-nums}
.price small{font-size:13px;font-weight:400;color:#7c8aa0;margin-left:8px}.buy-facts{list-style:none;padding:0;margin:8px 0 12px;font-size:14px}.buy-facts li{padding:4px 0}
.body .buy-btn,.buy-btn{color:#05050C}.buy-btn{display:flex;align-items:center;justify-content:center;min-height:52px;border-radius:6px;background:#2F7BFF;color:#05050C;font-weight:800;text-decoration:none}
.buy-note{font-size:13px;color:#7c8aa0;margin-top:8px}.photos{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}.photos img{width:100%;height:auto;border-radius:6px}
.msg{border:1px solid #2a2a44;border-radius:8px;padding:32px 20px;margin:24px 0;font-size:clamp(20px,5.5vw,28px);line-height:1.7;white-space:pre-wrap;text-align:center}
footer{border-top:1px solid #1a1a2e;padding:24px;text-align:center;font-size:12px;color:#7c8aa0}footer a{color:#7c8aa0;margin:0 6px}"""

ICON = {
    "ad": '<path d="M4 4l16 16"/><rect x="3" y="6" width="18" height="12" rx="2"/>',
    "ruler": '<path d="M3 17L17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>',
    "x": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
}


def head(title, desc, url, ld, typ="article"):
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc, quote=True)}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:title" content="{e(title, quote=True)}">\n<meta property="og:description" content="{e(desc, quote=True)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:type" content="{typ}">\n<meta name="twitter:card" content="summary">\n'
            f'<link rel="icon" type="image/png" href="/favicon.png">\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
            f'<style>{CSS}</style>\n</head>\n')


NAV = f'<nav>\n  <a href="/" class="nav-logo">SEADICE</a>\n  <a href="/kobo/">{NAME}</a>\n</nav>\n'
FOOT = ('<footer><p><a href="/kobo/">SEADICE CRAFT</a> | <a href="/kobo/data/">実測の表</a> | <a href="/kobo/nfc-message/">NFCメッセージ</a> | '
        '<a href="/about/">運営者情報</a> | <a href="/promise/">七ヶ条</a> | &copy; SEADICE</p></footer>\n</body>\n</html>\n')


def write(path, text):
    """中身が変わったときだけ書き換える（sitemap・キャッシュを無駄に動かさない）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)
    return path


def crumbs(*pairs):
    items = [("SEADICE", "https://seadice.win/")] + list(pairs)
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def row_date(r):
    return r.get("date") or r["post"]["date"]


def row_href(r):
    """記事のある記録は記事へ、自動の記録（記事なし）は設計図のページへ。"""
    return f"/kobo/{r['post']['slug']}/" if r.get("post") else f"/kobo/mono/{r['item']}/"


def all_prints(posts):
    rows = []
    for p in posts:
        for r in p.get("prints", []):
            rows.append({**r, "post": p})
    # Bambu の印刷履歴から自動で足した記録（scripts/kobo_bambu.py sync）。記事がないので post は None
    auto = ROOT / "kobo/prints_auto.json"
    if auto.exists():
        rows += [{**r, "post": None} for r in json.loads(auto.read_text())]
    return sorted(rows, key=lambda r: row_date(r), reverse=True)


def stats(rows):
    n = len(rows)
    ok = sum(1 for r in rows if r.get("result") == "成功")
    mins = [r["minutes"] for r in rows if r.get("minutes") is not None]
    yen = [r["yen"] for r in rows if r.get("yen") is not None]
    return {
        "n": n,
        "rate": f"{round(ok / n * 100)}%" if n else "—",
        "min": f"{round(sum(mins) / len(mins))}分" if mins else "—",
        "yen": f"{round(sum(yen) / len(yen))}円" if yen else "—",
    }


def data_block(p):
    pr = p.get("prints", [])
    if not pr:
        return ('<section class="kb-data"><h2>この記事の実測</h2>'
                '<p>この記事では印刷していません。印刷した記事だけに、ここへ数字が入ります。</p></section>')
    out = '<section class="kb-data"><h2>この記事の実測</h2>'
    for r in pr:
        cls = "ok" if r.get("result") == "成功" else "ng"
        out += (f'<dl><dt>作った物</dt><dd>{e(r["name"])}</dd><dt>機械</dt><dd>{e(r.get("machine", MACHINE))}</dd>'
                f'<dt>素材</dt><dd>{e(r.get("material", ""))}</dd><dt>設定</dt><dd>{e(r.get("settings", ""))}</dd>'
                f'<dt>時間</dt><dd>{r.get("minutes", "—")}分</dd><dt>重さ</dt><dd>{r.get("grams", "—")}g</dd>'
                f'<dt>素材代</dt><dd>{r.get("yen", "—")}円</dd><dt>結果</dt><dd class="{cls}">{e(r.get("result", ""))}</dd></dl>')
        if r.get("note"):
            out += f'<p>{e(r["note"])}</p>'
    return out + '<p>1台・この条件で1回やった結果です。他の機械や設定では変わります。</p></section>'


def build_post(p):
    url = f"{URL}{p['slug']}/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": p["title"], "description": p["summary"], "datePublished": p["date"],
         "dateModified": p.get("updated", p["date"]), "author": PUB, "publisher": PUB, "url": url, "inLanguage": "ja"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SEADICE", "item": "https://seadice.win/"},
            {"@type": "ListItem", "position": 2, "name": NAME, "item": URL},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}]}
    src = ""
    if p.get("sources"):
        src = '<h2>出典</h2><ul class="src">' + "".join(
            f'<li><a href="{e(s["url"], quote=True)}" rel="noopener">{e(s["title"])}</a>（{e(s.get("checked", p["date"]))}確認）</li>' for s in p["sources"]) + "</ul>"
    body = (head(f"{p['title']} | {NAME}", p["summary"], url, ld) + '<body>\n' + NAV +
            f'<article>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/kobo/">SEADICE CRAFT</a> / {e(p["title"])}</p>\n'
            f'  <span class="tag">{e(p.get("tag", "開発"))}</span>\n  <h1>{e(p["title"])}</h1>\n'
            f'  <p class="meta"><time datetime="{p["date"]}">{p["date"]}</time> · SEADICE</p>\n'
            f'  <div class="body">\n{p["body"]}\n{data_block(p)}\n{src}\n    <a class="back" href="/kobo/">← SEADICE CRAFT の記事一覧へ</a>\n  </div>\n</article>\n' + FOOT)
    return write(OUT / p["slug"] / "index.html", body)


def item_assets(it):
    """設計の STL と図を p/kobo/ にコピーする（図は WebP に軽くする）。"""
    for _, f in it["files"]:
        dst = OUT / "files" / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = DESIGNS / f
        if not src.exists():  # STL は git に入れていない。自動実行の場所では公開済みの p/kobo/files/ をそのまま使う
            continue
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)
    img = OUT / "img" / f"{it['id']}.webp"
    img.parent.mkdir(parents=True, exist_ok=True)
    src = DESIGNS / it["image"]
    if src.exists() and (not img.exists() or img.stat().st_mtime < src.stat().st_mtime):
        subprocess.run(["cwebp", "-quiet", "-q", "80", "-resize", "480", "0", str(src), "-o", str(img)], check=True)
    for n, (_, g) in enumerate(it.get("gallery", []), 1):  # 見本の並び（軽い画像だけ）
        gimg, gsrc = OUT / "img" / f"{it['id']}-g{n:02d}.webp", DESIGNS / g
        if gsrc.exists() and (not gimg.exists() or gimg.stat().st_mtime < gsrc.stat().st_mtime):
            subprocess.run(["cwebp", "-quiet", "-q", "78", "-resize", "240", "0", str(gsrc), "-o", str(gimg)], check=True)


def item_card(it, rows):
    n = sum(1 for r in rows if r.get("item") == it["id"])
    sub = f"{n}回印刷" if n else ""  # 未印刷は出さない（ユーザー「設計図でいい、未印刷と表示しなくていい」2026-12-01）
    return (f'<a class="item" href="/kobo/mono/{it["id"]}/"><img src="/kobo/img/{it["id"]}.webp" width="480" height="480" alt="" loading="lazy">'
            f'<p>{e(it["name"])}{"<small>" + sub + "</small>" if sub else ""}</p></a>')


def buy_box(it):
    """実際に出品している物だけに、値段と購入ボタンを出す（sale.url が無ければ何も出さない）。
    決済・住所・発送は出品先（匿名配送のある店）で完結し、SEADICE は受け取らない。"""
    s = it.get("sale") or {}
    if not s.get("url"):
        return ""
    photos = "".join(f'<img src="/kobo/img/{e(p, quote=True)}" width="480" height="480" alt="実物の写真" loading="lazy">' for p in s.get("photos", []))
    return (f'<section class="buy"><p class="price">{s["price"]:,}円<small>税込・送料込</small></p>'
            f'<ul class="buy-facts"><li>{e(s.get("days", "受注生産"))}</li><li>匿名配送（住所は SEADICE に届きません）</li>'
            f'<li>届いた物に問題があれば、作り直すか返金します</li></ul>'
            f'<a class="buy-btn" href="{e(s["url"], quote=True)}" rel="noopener" target="_blank">{e(s.get("shop", "メルカリ"))}で購入する</a>'
            f'<p class="buy-note">支払いは{e(s.get("shop", "メルカリ"))}で行います。<a href="/kobo/shop/">お買い物について</a></p>'
            f'{"<div class=photos>" + photos + "</div>" if photos else ""}</section>\n')


def build_shop(items):
    """お買い物について（支払い・配送・返品・表示）。出品している物があるときだけリンクする。"""
    url = f"{URL}shop/"
    desc = "SEADICE CRAFT で作った物の買い方。支払いと配送は匿名配送のある外部の店で行い、SEADICE は住所や支払いの情報を受け取りません。返品・不良品の扱いも書いています。"
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": "お買い物について", "url": url, "description": desc, "publisher": PUB},
                                                        crumbs((NAME, URL), ("お買い物について", url))]}
    rows = [("支払い", "メルカリ（SEADICE CRAFT の個人アカウント）で行います。SEADICE はカード番号などを受け取りません。"),
            ("配送", "匿名配送です。お届け先の住所は SEADICE に届きません。"),
            ("作り方", "注文を受けてから、1つずつ3Dプリンターで作ります（受注生産）。発送までの日数は商品ごとに書いています。"),
            ("見た目", "3Dプリンターで作るので、表面に細い線が見えます。写真は加工していない実物です。"),
            ("届いた物に問題があったら", "割れ・色の間違い・大きさの違いなど、こちらの作りの問題は、作り直すか返金します。出品先の取引メッセージで知らせてください。"),
            ("使うときの注意", "素材は PLA（植物由来のプラスチック）です。60℃前後でやわらかくなるので、夏の車の中や熱い物の近くに置かないでください。小さい部品は、小さな子どもの手の届かない所へ。"),
            ("事業者の表示", "特定商取引法にもとづく表示（事業者の名前・住所・電話番号）は、請求があれば遅滞なくお知らせします。メルカリの取引メッセージか hi@seadice.win へご連絡ください。")]
    tbl = '<div class="tbl"><table><tbody>' + "".join(f"<tr><th>{e(a)}</th><td style=\"white-space:normal\">{e(b)}</td></tr>" for a, b in rows) + "</tbody></table></div>"
    body = (head(f"お買い物について | {NAME}", desc, url, ld, "website") + "<body>\n" + NAV +
            f'<article>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/kobo/">SEADICE CRAFT</a> / お買い物について</p>\n  <h1>お買い物について</h1>\n'
            f'  <div class="body">\n{tbl}\n<p>売り方の約束は <a href="/promise/">七ヶ条</a> に書いています。</p>\n    <a class="back" href="/kobo/">← SEADICE CRAFT へ</a>\n  </div>\n</article>\n' + FOOT)
    return write(OUT / "shop" / "index.html", body)


def build_item(it, posts, rows):
    item_assets(it)
    url = f"{URL}mono/{it['id']}/"
    mine = [r for r in rows if r.get("item") == it["id"]]
    status = f'<span class="status done">{len(mine)}回印刷</span>' if mine else ''
    desc = f"{it['oneline']} {it['size']}・{it['material']}。" + ("STL を無料で配布しています。" if it["files"] else "設計図と見本を公開しています。")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CreativeWork", "name": it["name"], "description": desc, "url": url, "creator": PUB, "publisher": PUB,
         "license": "https://creativecommons.org/licenses/by/4.0/deed.ja", "inLanguage": "ja",
         "encodingFormat": "model/stl", "image": f"{URL}img/{it['id']}.webp"},
        crumbs((NAME, URL), (it["name"], url))]}
    buy = buy_box(it)
    sale = it.get("sale") or {}
    if sale.get("url"):
        ld["@graph"][0] = {**ld["@graph"][0], "@type": ["CreativeWork", "Product"],
                           "offers": {"@type": "Offer", "price": str(sale["price"]), "priceCurrency": "JPY", "url": sale["url"],
                                      "availability": "https://schema.org/MadeToOrder", "seller": PUB}}
    spec = (f'<div class="tbl"><table><tbody><tr><th>大きさ</th><td>{e(it["size"])}</td></tr><tr><th>色</th><td>{e("・".join(it["colors"]))}</td></tr>'
            f'<tr><th>素材</th><td>{e(it["material"])}</td></tr><tr><th>機械</th><td>{e(MACHINE)}（18cm角まで）</td></tr></tbody></table></div>')
    tips = "<ul>" + "".join(f"<li>{e(t)}</li>" for t in it["tips"]) + "</ul>"
    dl = '<div class="dl">' + "".join(f'<a href="/kobo/files/{f}" download>{e(lbl)}（STL）</a>' for lbl, f in it["files"]) + "</div>"
    note = f'<p>{e(it["files_note"])}</p>' if it.get("files_note") else ""
    data = (f'<h2>データ（無料）</h2>\n{dl}\n{note}<p>SEADICE が設計したデータです。自分で印刷して使えます（CC BY 4.0）。</p>\n'
            if it["files"] else note)
    gal = ""
    if it.get("gallery"):
        gal = (f'<h2>見本（{len(it["gallery"])}種）</h2>\n<div class="kb-gal">' + "".join(
            f'<figure><img src="/kobo/img/{it["id"]}-g{n:02d}.webp" width="240" height="397" alt="{e(lbl, quote=True)}" loading="lazy"></figure>'
            for n, (lbl, _) in enumerate(it["gallery"], 1)) + "</div>\n")
    cred = f'<h2>肖像の出典</h2>\n<p>{e(it["credits"])}</p>\n' if it.get("credits") else ""
    if mine:
        tr = "".join(f'<tr><td>{e(row_date(r))}</td><td>{e(r.get("settings", ""))}</td><td class="n">{r.get("minutes", "—")}</td>'
                     f'<td class="n">{r.get("grams", "—")}</td><td class="n">{r.get("yen", "—")}</td><td class="{"ok" if r.get("result") == "成功" else "ng"}">{e(r.get("result", ""))}</td></tr>' for r in mine)
        meas = f'<div class="tbl"><table><thead><tr><th>日付</th><th>設定</th><th>分</th><th>g</th><th>円</th><th>結果</th></tr></thead><tbody>{tr}</tbody></table></div>'
    else:
        meas = ''
    rel = [p for p in posts if any(r.get("item") == it["id"] for r in p.get("prints", []))]
    rel_html = ('<h2>この物の記事</h2><div class="kb-list">' + "".join(card(p) for p in rel) + "</div>") if rel else ""
    body = (head(f"{it['name']}（STL無料） | {NAME}", desc, url, ld) + "<body>\n" + NAV +
            f'<article>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/kobo/">SEADICE CRAFT</a> / {e(it["name"])}</p>\n'
            f'  <span class="tag">設計図</span>{status}\n  <h1>{e(it["name"])}</h1>\n  <p class="lead">{e(it["oneline"])}</p>\n'
            f'  <div class="body">\n<img class="fig" src="/kobo/img/{it["id"]}.webp" width="480" height="480" alt="{e(it["name"], quote=True)}の設計図">\n'
            f'{buy}{spec}\n{gal}{data}'
            f'<h2>印刷のこつ</h2>\n{tips}\n{"<h2>実測</h2>" + chr(10) + meas + chr(10) if meas else ""}{cred}{rel_html}\n'
            f'    <a class="back" href="/kobo/">← SEADICE CRAFT へ</a>\n  </div>\n</article>\n' + FOOT)
    return write(OUT / "mono" / it["id"] / "index.html", body)


# NFCタグの容量（https:// を除いた URL のバイト数の上限。NDEF の見出しの分を引いた目安）
CAP = [("NTAG213", 132), ("NTAG215", 490), ("NTAG216", 860)]
MSG_BASE = "seadice.win/kobo/m/#"

MSG_JS = """<script>
(function(){var t=document.getElementById('t'),o=document.getElementById('o'),f=document.getElementById('fit'),b=document.getElementById('c');
var cap=%s,base='%s';
function enc(s){var u=new TextEncoder().encode(s),x='';for(var i=0;i<u.length;i++)x+=String.fromCharCode(u[i]);return btoa(x).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'');}
function up(){var s=t.value.trim();if(!s){o.textContent='';f.innerHTML='';return;}var url=base+enc(s);o.textContent='https://'+url;
var n=new TextEncoder().encode(url).length;f.innerHTML=cap.map(function(c){var ok=n<=c[1];return '<li><span>'+c[0]+'</span><span class="'+(ok?'ok':'ng')+'">'+(ok?'入る':'入らない')+'（'+n+'/'+c[1]+'）</span></li>';}).join('');}
t.addEventListener('input',up);b.addEventListener('click',function(){if(!o.textContent)return;navigator.clipboard.writeText(o.textContent).then(function(){b.textContent='コピーしました';setTimeout(function(){b.textContent='URLをコピー';},1500);});});up();})();
</script>"""

SHOW_JS = """<script>
(function(){var m=document.getElementById('m'),h=location.hash.slice(1);if(!h)return;
try{var s=atob(h.replace(/-/g,'+').replace(/_/g,'/')),u=new Uint8Array(s.length);for(var i=0;i<s.length;i++)u[i]=s.charCodeAt(i);
m.textContent=new TextDecoder('utf-8',{fatal:true}).decode(u);document.getElementById('none').hidden=true;m.hidden=false;}catch(e){}})();
</script>"""


def build_tools():
    url = f"{URL}nfc-message/"
    desc = "NFCタグにかざすと「ありがとう」などのメッセージが出るURLを作る道具。文字はURLの中だけにあり、SEADICE のサーバーには送られません。登録なし・無料。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": "NFCメッセージのURLを作る", "url": url, "description": desc, "applicationCategory": "UtilitiesApplication",
         "operatingSystem": "Web", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "publisher": PUB, "inLanguage": "ja"},
        crumbs((NAME, URL), ("NFCメッセージ", url))]}
    tool = ('<div class="sd-tool"><label for="t">かざした人に見せたい言葉</label>'
            '<textarea id="t" maxlength="300" placeholder="いつもありがとう"></textarea>'
            '<output id="o" aria-live="polite"></output><button type="button" id="c">URLをコピー</button>'
            '<ul class="fit" id="fit" aria-label="タグに入るか"></ul></div>')
    body = (head(f"NFCメッセージのURLを作る | {NAME}", desc, url, ld, "website") + "<body>\n" + NAV +
            f'<main>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/kobo/">SEADICE CRAFT</a> / NFCメッセージ</p>\n'
            f'  <h1>かざすとメッセージが出るNFCタグ</h1>\n  <p class="lead">言葉を入れると、NFCタグに書き込むURLができます。</p>\n{tool}\n'
            '  <div class="body">\n<h2>使い方</h2><ol><li>上に言葉を入れて、URLをコピーする</li><li>NFCタグに書き込めるアプリで「URL」として書き込む（iPhone の標準機能だけでは書き込めません）</li>'
            '<li>かざすと、そのURLが開いて言葉が大きく出る</li></ol>'
            '<h2>知っておくこと</h2><ul><li>言葉はURLの「#」より後ろに入ります。この部分はサーバーに送られないので、SEADICE は言葉を受け取りません</li>'
            '<li>かざした人は誰でも読めます。秘密のことや個人情報は書かないでください</li>'
            '<li>入る長さはタグで決まります。日本語なら NTAG213 で約25字、NTAG215 で約110字が目安です</li></ul>'
            f'<p><a href="/kobo/m/#{e(_b64("いつもありがとう"))}">見本を開く</a> ・ <a href="/kobo/mono/nfc-coaster/">NFCタグ入りコースターの設計</a></p>\n'
            '  </div>\n</main>\n' + MSG_JS % (json.dumps(CAP), MSG_BASE) + FOOT)
    made = [("use", write(OUT / "nfc-message" / "index.html", body))]
    murl = f"{URL}m/"
    show = (head(f"メッセージ | {NAME}", "NFCタグから開くメッセージのページ。", murl, {"@context": "https://schema.org", "@type": "WebPage", "name": "メッセージ", "url": murl}, "website")
            .replace("<style>", '<meta name="robots" content="noindex">\n<style>', 1) + "<body>\n" + NAV +
            '<article>\n  <p class="msg" id="m" hidden></p>\n  <p class="empty" id="none">メッセージが入っていません。NFCタグに書き込んだURLから開くと、ここに言葉が出ます。</p>\n'
            '  <p class="lead">このタグは <a href="/kobo/">SEADICE CRAFT</a> で作りました。言葉はURLの中だけにあり、どこにも送られていません。</p>\n'
            '  <p><a class="more" href="/kobo/nfc-message/">自分でも作る →</a></p>\n</article>\n' + SHOW_JS + FOOT)
    made.append(("read", write(OUT / "m" / "index.html", show)))
    return made


def _b64(s):
    import base64
    return base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")


def card(p):
    return (f'<a class="card" href="/kobo/{p["slug"]}/"><span class="tag">{e(p.get("tag", "開発"))}</span>'
            f'<p class="t">{e(p["title"])}</p><p class="d">{e(p["summary"])}</p><time datetime="{p["date"]}">{p["date"]}</time></a>')


def build_index(posts, rows, items):
    s = stats(rows)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "name": NAME, "url": URL, "description": LEAD, "inLanguage": "ja", "publisher": PUB,
         "dateModified": max((p.get("updated", p["date"]) for p in posts), default=None)},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SEADICE", "item": "https://seadice.win/"},
            {"@type": "ListItem", "position": 2, "name": NAME, "item": URL}]}]}
    rules = [("ad", "広告なし・紹介リンクは明記"), ("x", "失敗も消さずに残す")]
    rules_html = "".join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[i]}</svg>{t}</li>' for i, t in rules)
    lst = "".join(card(p) for p in posts) or '<p class="empty">最初の記事を準備中です。</p>'
    out = (head(f"{NAME} | 3Dプリンターとアプリの開発ブログ", LEAD, URL, ld, "website") + '<body>\n' + NAV +
           f'<main>\n  <p class="breadcrumb"><a href="/">HOME</a> / SEADICE CRAFT</p>\n  <h1>{NAME}</h1>\n  <p class="lead">{TAGLINE} {LEAD}</p>\n'
           '  <a class="buy-btn" style="margin:20px 0 0;max-width:420px" href="/made/">オーダーメイド：自分の店のグッズを作る →</a>\n'
           f'  <ul class="kb-rules">{rules_html}</ul>\n'
           f'  <h2 class="sec">設計図（STL 無料）</h2>\n  <div class="kb-items">{"".join(item_card(it, rows) for it in items)}</div>\n'
           f'  <a class="more" href="/kobo/nfc-message/">かざすとメッセージが出るNFCタグを作る →</a>\n'
           f'  <h2 class="sec">これまでの実測（{e(MACHINE)}）</h2>\n'
           f'  <div class="kb-stats"><div><b>{s["n"]}</b><span>印刷した回数</span></div><div><b>{s["rate"]}</b><span>成功した割合</span></div>'
           f'<div><b>{s["min"]}</b><span>1回の平均時間</span></div><div><b>{s["yen"]}</b><span>1回の平均素材代</span></div></div>\n'
           f'  <p class="kb-ref">使っている機械: <a href="{e(REFERRAL, quote=True)}" rel="sponsored noopener">{e(MACHINE)}（Bambu Lab 日本公式ストア）</a>。紹介リンクです。ここから買うと Bambu Lab の紹介プログラムで特典が付きます（内容はリンク先に出ます）。順位や評価とは関係ありません。</p>\n'
           f'  <a class="more" href="/kobo/data/">実測の表をすべて見る →</a>\n'
           f'  <h2 class="sec">記事</h2>\n  <div class="kb-list">{lst}</div>\n</main>\n' + FOOT)
    return write(OUT / "index.html", out)


def build_data(posts, rows):
    url = f"{URL}data/"
    upd = max((p.get("updated", p["date"]) for p in posts), default=None)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Dataset", "name": f"{NAME} 3Dプリントの実測", "url": url, "creator": PUB, "dateModified": upd,
         "description": f"{MACHINE} で印刷した1回ごとの時間・重さ・素材代・成否の記録。", "inLanguage": "ja",
         "variableMeasured": ["印刷時間（分）", "重さ（g）", "素材代（円）", "成否"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SEADICE", "item": "https://seadice.win/"},
            {"@type": "ListItem", "position": 2, "name": NAME, "item": URL},
            {"@type": "ListItem", "position": 3, "name": "実測の表", "item": url}]}]}
    if rows:
        tr = "".join(
            f'<tr><td>{e(row_date(r))}</td><td><a href="{row_href(r)}">{e(r["name"])}</a></td>'
            f'<td>{e(r.get("material", ""))}</td><td>{e(r.get("settings", ""))}</td><td class="n">{r.get("minutes", "—")}</td>'
            f'<td class="n">{r.get("grams", "—")}</td><td class="n">{r.get("yen", "—")}</td>'
            f'<td class="{"ok" if r.get("result") == "成功" else "ng"}">{e(r.get("result", ""))}</td></tr>' for r in rows)
        table = ('<div class="tbl"><table><thead><tr><th>日付</th><th>作った物</th><th>素材</th><th>設定</th><th>分</th><th>g</th><th>円</th><th>結果</th></tr></thead>'
                 f'<tbody>{tr}</tbody></table></div>')
    else:
        table = '<p class="empty">印刷した記録が、ここに1行ずつ増えていきます。</p>'
    desc = f"{MACHINE} で印刷した1回ごとの時間・重さ・素材代・成功か失敗かの表。1台で測った記録で、失敗も消さずに残しています。"
    out = (head(f"3Dプリントの実測の表 | {NAME}", desc, url, ld, "website") + '<body>\n' + NAV +
           f'<article>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/kobo/">SEADICE CRAFT</a> / 実測の表</p>\n  <h1>3Dプリントの実測の表</h1>\n'
           f'  <p class="meta">{e(MACHINE)} · ノズル0.4mm · 更新 {upd or "—"}</p>\n  <div class="body">\n'
           f'<p>印刷した1回ごとの記録です。1台・1人で測った数字なので、他の機械や設定では変わります。素材代は、使ったグラム数×買った値段で計算しています。</p>\n'
           f'{table}\n    <a class="back" href="/kobo/">← SEADICE CRAFT へ</a>\n  </div>\n</article>\n' + FOOT)
    return write(OUT / "data" / "index.html", out)


# 注文は SEADICE CRAFT（scripts/build_made.py・seadice.win/made/）に移した（2026-12-04）

def main():
    posts = json.loads(SRC.read_text())
    posts.sort(key=lambda p: p["date"], reverse=True)
    rows = all_prints(posts)
    # draft: true の物は載せない（権利の確認・試し刷りが済んでいない物。STL が重い IJIN の肖像など、2026-12-01）
    items = [it for it in json.loads(ITEMS.read_text()) if not it.get("draft")]
    made = [("show", build_index(posts, rows, items)), ("read", build_data(posts, rows))]
    made += [("read", build_post(p)) for p in posts]
    made += [("read", build_item(it, posts, rows)) for it in items]
    made += build_tools()
    made.append(("read", build_shop(items)))
    for typ, f in made:
        subprocess.run([sys.executable, str(ROOT / "scripts/apply_page_type.py"), typ, str(f)], check=True, capture_output=True)
    print(f"built {len(made)} pages ({len(posts)} posts, {len(items)} items, {len(rows)} prints) -> {OUT}")


if __name__ == "__main__":
    main()
