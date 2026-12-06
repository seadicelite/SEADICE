#!/usr/bin/env python3
"""MADE IN SEADICE（seadice.win/made/）を made/catalog.json から作る。日本限定・日本語（2026-12-04 ユーザー決定）。

- 一覧 /made/ … 画像（型の完成図）を並べ、場面で絞る
- 品 /made/{id}/ … その品に要る入力欄だけ・デザインを選ぶ・その場で変わる完成図・カートへ
- カート /made/cart/ … 注文コード（SC1.…、読むのは scripts/craft_order.py）→ 1点はその品の出品、2点以上は受付の出品→専用出品
- 注文の流れ /made/guide/ … メルカリの言葉で流れ・配送・値段・よくある質問
向きは「サイト → メルカリ」だけ。メルカリの出品文に seadice.win は書かない（外部サイト誘導にしない。2026-12-06）。
値段は catalog.json の price（税込・送料込・円）。None の間は「準備中」と出す。
言葉: 事業をサポート、加速させるアイテムを作れる半オーダーメイドサイト（2026-12-06 ユーザー）
入れた内容は端末の中だけで使い、SEADICE のサーバーには送らない（登録・個人情報の収集をしない約束）。
品を足すときは made/catalog.json に1件足し、kobo/designs/ に型を1本作って実行する。
完成図・カート・注文コードの動きは p/made/made.js（手で書いたファイル）。
"""
import html
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_kobo import CSS, PUB, crumbs, write  # noqa: E402  同じ見た目・同じ書き方にそろえる

CAT = ROOT / "made/catalog.json"
OUT = ROOT / "p/made"
URL = "https://seadice.win/made/"
NAME = "MADE IN SEADICE"
SHOP_URL = ""   # メルカリの「MADE IN SEADICE オーダー受付」の出品 URL。出品したら入れて build し直す
READY = False   # 注文を受け付け始めたら True（ページの一番上の「準備中」を消す）
e = html.escape

MCSS = """
[hidden]{display:none!important}
.soon{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:#2F7BFF;color:#05050C;font-size:14px;font-weight:700;padding:10px var(--sd-g,16px)}.soon b{background:#05050C;color:#fff;border-radius:4px;padding:2px 8px;font-size:13px}
.m-hero{padding:8px 0 4px}.m-hero h1{font-size:clamp(30px,8vw,48px);letter-spacing:.04em;line-height:1.15}.m-hero h1 span{color:#2F7BFF}
.m-flow{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:20px 0 8px;counter-reset:f}.m-flow li{counter-increment:f;text-align:center;font-size:12px;color:#b6c0cf;line-height:1.4}
.m-flow li::before{content:counter(f);display:flex;margin:0 auto 6px;width:28px;height:28px;border-radius:50%;background:#2F7BFF;color:#05050C;font-weight:800;align-items:center;justify-content:center}
.scenes{display:flex;gap:8px;overflow-x:auto;margin:24px 0 12px;padding-bottom:4px}.scenes button{flex:none;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid #2a2a44;background:transparent;color:#b6c0cf;font:inherit;font-size:14px;cursor:pointer}
.scenes button[aria-pressed=true]{background:#2F7BFF;border-color:#2F7BFF;color:#05050C;font-weight:700}
.m-grid{display:grid;gap:12px;grid-template-columns:1fr 1fr}@media(min-width:760px){.m-grid{grid-template-columns:repeat(3,1fr)}}
.made-item{display:block;border:1px solid #2a2a44;border-radius:10px;overflow:hidden;color:#e2e8f0;text-decoration:none;background:#0C0C1A}.made-item:hover{border-color:#2F7BFF}
.made-item .pv{aspect-ratio:1;display:flex;align-items:center;justify-content:center;background:#151826;padding:14%}.made-item .pv svg{width:100%;height:100%}
.made-item p{padding:10px 12px 12px;font-size:14px;font-weight:700;line-height:1.45}.made-item small{display:block;font-weight:400;font-size:12px;color:#7c8aa0;margin-top:2px}
.made-item .sc{display:inline-block;font-size:11px;color:#2F7BFF;border:1px solid #2F7BFF;border-radius:4px;padding:0 6px;margin-bottom:4px;font-weight:600}
.m-cart{position:fixed;right:16px;bottom:16px;z-index:40;display:flex;align-items:center;gap:8px;min-height:52px;padding:0 18px;border-radius:999px;background:#2F7BFF;color:#05050C;font-weight:800;text-decoration:none;box-shadow:0 6px 20px #0008}
.m-cart b{background:#05050C;color:#fff;border-radius:999px;min-width:24px;height:24px;display:inline-flex;align-items:center;justify-content:center;font-size:13px;padding:0 6px}
.m-pv{background:#151826;border-radius:10px;display:flex;align-items:center;justify-content:center;padding:8%;aspect-ratio:4/3;margin:16px 0}.m-pv svg{width:100%;height:100%}
.m-form label,.m-form legend{display:block;font-size:14px;margin:16px 0 6px;color:#e2e8f0}.m-form fieldset{border:0}
.m-form input[type=text],.m-form input[type=url]{width:100%;min-height:48px;font:inherit;font-size:16px;color:#e2e8f0;background:#05050C;border:1px solid #2a2a44;border-radius:6px;padding:0 12px}
.m-form .hint{font-size:12px;color:#7c8aa0;margin-top:4px}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips label{margin:0;display:flex;align-items:center;gap:6px;min-height:44px;padding:0 14px;border:1px solid #2a2a44;border-radius:999px;cursor:pointer;font-size:14px}
.chips input{accent-color:#2F7BFF}.chips label:has(input:checked){border-color:#2F7BFF;color:#fff}
.dz{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.dz label{margin:0;border:1px solid #2a2a44;border-radius:8px;padding:8px;cursor:pointer;text-align:center;font-size:12px;color:#b6c0cf}
.dz label:has(input:checked){border-color:#2F7BFF;box-shadow:0 0 0 1px #2F7BFF;color:#fff}.dz input{position:absolute;opacity:0;pointer-events:none}.dz .d{aspect-ratio:1;display:flex;align-items:center;justify-content:center;background:#151826;border-radius:6px;margin-bottom:6px;padding:10%}.dz svg{width:100%;height:100%}
.qty{display:flex;align-items:center;gap:8px}.qty button{width:48px;height:48px;border-radius:6px;border:1px solid #2a2a44;background:#05050C;color:#e2e8f0;font-size:20px;cursor:pointer}
.qty input{width:72px;min-height:48px;text-align:center;font:inherit;font-size:16px;color:#e2e8f0;background:#05050C;border:1px solid #2a2a44;border-radius:6px}
.m-btn{display:flex;align-items:center;justify-content:center;width:100%;min-height:52px;margin-top:18px;border:0;border-radius:8px;background:#2F7BFF;color:#05050C;font:inherit;font-weight:800;cursor:pointer;text-decoration:none}
.m-btn:disabled{opacity:.4;cursor:default}.m-btn.sub{background:transparent;border:1px solid #2F7BFF;color:#2F7BFF}
#made-warn{font-size:13px;margin-top:8px}.added{margin-top:10px;font-size:14px}.added a{color:#7dd3fc}
.m-note{font-size:13px;color:#b6c0cf;border-left:3px solid #2F7BFF;padding:6px 0 6px 12px;margin:20px 0}
.cartlist{list-style:none;padding:0}.cartlist li{display:grid;grid-template-columns:64px 1fr auto;gap:12px;align-items:center;border-bottom:1px solid #1a1a2e;padding:12px 0;font-size:14px}
.cartlist .pv-s{background:#151826;border-radius:6px;aspect-ratio:1;display:flex;align-items:center;justify-content:center;padding:8%}.cartlist .pv-s svg{width:100%;height:100%}
.cartlist small{display:block;color:#7c8aa0;font-size:12px;word-break:break-all}.cartlist button{min-height:40px;padding:0 12px;border:1px solid #2a2a44;border-radius:6px;background:transparent;color:#b6c0cf;font:inherit;white-space:nowrap;cursor:pointer}
.cartlist .none{display:block;color:#7c8aa0}.cartlist .none a{color:#7dd3fc}
.res{border:1px solid #2F7BFF;border-radius:10px;padding:16px;margin:20px 0}.res .no{font-size:15px}.res .no b{font-size:30px;letter-spacing:.06em;margin-left:6px}
#made-code,#made-lastcode{display:block;white-space:pre-wrap;word-break:break-all;font-size:13px;color:#b6c0cf;background:#05050C;border:1px solid #1a1a2e;border-radius:6px;padding:10px;margin:10px 0}
.steps{list-style:none;counter-reset:s;padding:0;margin:8px 0 12px;display:grid;gap:12px}.steps li{counter-increment:s;display:grid;grid-template-columns:32px 1fr;gap:2px 10px;font-size:14px}
.m-view{display:flex;gap:6px;margin-top:16px}.m-view button{flex:1;min-height:40px;border-radius:999px;border:1px solid #2a2a44;background:transparent;color:#b6c0cf;font:inherit;font-size:14px;cursor:pointer}.m-view button[aria-pressed=true]{background:#2F7BFF;border-color:#2F7BFF;color:#05050C;font-weight:700}
.m-3d{aspect-ratio:4/3;border-radius:10px;overflow:hidden;background:#151826;margin:16px 0;touch-action:pan-y;cursor:grab}.m-3d canvas{display:block}
.logo-in{display:flex;gap:8px;align-items:center}.logo-in input{font-size:14px;color:#b6c0cf;min-height:44px}.logo-in button{min-height:40px;padding:0 12px;border:1px solid #2a2a44;border-radius:6px;background:transparent;color:#b6c0cf;font:inherit;cursor:pointer}
.price{display:block;font-size:13px;color:#7c8aa0;margin-top:4px;font-weight:400}.price b{color:#e2e8f0;font-size:15px}
.m-buy{display:grid;gap:6px;border:1px solid #2a2a44;border-radius:10px;padding:14px 16px;margin:16px 0;font-size:14px}.m-buy .p b{font-size:24px}.m-buy span{color:#b6c0cf;font-size:13px}
.faq details{border-bottom:1px solid #1a1a2e;padding:12px 0}.faq summary{font-weight:700;cursor:pointer;font-size:15px}.faq p{color:#b6c0cf;font-size:14px;margin-top:8px;line-height:1.8}
.words{display:grid;grid-template-columns:auto 1fr;gap:8px 14px;font-size:14px;margin:12px 0}.words dt{font-weight:700;color:#2F7BFF}.words dd{color:#b6c0cf}
.steps li::before{content:counter(s);grid-row:span 2;width:28px;height:28px;border-radius:50%;background:#2F7BFF;color:#05050C;font-weight:800;display:flex;align-items:center;justify-content:center}.steps span{color:#b6c0cf;font-size:13px}.steps a{color:#7dd3fc}
"""


def head(title, desc, url, ld, typ="website"):
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc, quote=True)}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:title" content="{e(title, quote=True)}">\n<meta property="og:description" content="{e(desc, quote=True)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:type" content="{typ}">\n<meta name="twitter:card" content="summary">\n'
            f'<link rel="icon" type="image/png" href="/favicon.png">\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
            f'<style>{CSS}{MCSS}</style>\n</head>\n')


NAV = ('<nav>\n  <a href="/" class="nav-logo">SEADICE</a>\n  <a href="/made/">MADE IN SEADICE</a>\n  <a href="/made/guide/">注文の流れ</a>\n</nav>\n')
SOON = '' if READY else '<p class="soon" role="status"><b>現在準備中</b>注文はまだ受け付けていません。見本とコードの作り方は試せます。</p>\n'
CART_BTN = '<a class="m-cart" href="/made/cart/">カート <b data-cart-count hidden>0</b></a>\n'
FOOT = ('<footer><p><a href="/made/">MADE IN SEADICE</a> | <a href="/made/guide/">注文の流れ</a> | <a href="/kobo/">SEADICE CRAFT</a> | <a href="/kobo/shop/">お買い物について</a> | '
        '<a href="/promise/">七ヶ条</a> | &copy; SEADICE</p></footer>\n</body>\n</html>\n')


def scripts(cat):
    data = [{k: it[k] for k in ("id", "name", "shape", "colors", "fields", "sample", "designs", "price", "mercari")} for it in cat]
    return ('<script src="/made/qrcode.min.js"></script>\n'
            f'<script>window.MADE={json.dumps(data, ensure_ascii=False)};window.MADE_SHOP={json.dumps(SHOP_URL)};</script>\n'
            '<script src="/made/made.js?v=6"></script>\n')


def yen(it):
    return f'<b>{it["price"]:,}円</b>（税込・送料込）' if it.get("price") else '値段は準備中'


STEPS_ONE = ('<ol class="steps">'
             '<li><b>その品の出品で購入手続き</b><span>下のボタンからメルカリの出品を開いて、そのまま購入してください</span></li>'
             '<li><b>取引メッセージに注文コードを貼る</b><span>購入したら、取引メッセージに「注文コード」をまるごと貼ってください</span></li>'
             '<li><b>届くのを待つ</b><span>刷って、開くページを確かめてから、らくらくメルカリ便（ネコポス）で送ります</span></li></ol>')


def steps_many(shop):
    return ('<ol class="steps">'
            f'<li><b>注文番号と中身をコメント</b><span>{shop}に「注文番号と中身」をコメントしてください。URL や店名は書かなくて大丈夫です</span></li>'
            '<li><b>あなたの専用出品ができる</b><span>中身に合わせて、値段と発送までの日数を書いた専用出品を作ります</span></li>'
            '<li><b>購入して、取引メッセージに注文コードを貼る</b><span>専用出品を購入したら、取引メッセージに「注文コード」をまるごと貼ってください</span></li>'
            '<li><b>届くのを待つ</b><span>1つずつ刷って、開くページを確かめてから、らくらくメルカリ便で送ります</span></li></ol>')


def build_index(cat):
    desc = "事業をサポートし、加速させるアイテムを作れる半オーダーメイドサイト。型を選んで店の名前とページを入れるだけで、1つずつ3Dプリントしてお届けします。日本国内だけ。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": NAME, "url": URL, "description": desc, "publisher": PUB, "inLanguage": "ja"},
        crumbs((NAME, URL))]}
    scenes = []
    for it in cat:
        if it["scene"] not in scenes:
            scenes.append(it["scene"])
    chips = '<button type="button" data-scene="all" aria-pressed="true">すべて</button>' + "".join(
        f'<button type="button" data-scene="{e(s)}" aria-pressed="false">{e(s)}</button>' for s in scenes)
    cards = "".join(
        f'<a class="made-item" href="/made/{it["id"]}/" data-scene="{e(it["scene"])}"><div class="pv" data-preview="{it["id"]}"></div>'
        f'<p><span class="sc">{e(it["scene"])}</span><br>{e(it["name"])}<small>{e(it["how"])}・デザイン{len(it["designs"])}種</small><span class="price">{yen(it)}</span></p></a>'
        for it in cat)
    body = (head(f"{NAME} | 事業を加速させるアイテムを、半オーダーメイドで", desc, URL, ld) + "<body>\n" + NAV + SOON +
            '<main>\n  <div class="m-hero"><p class="breadcrumb"><a href="/">HOME</a> / MADE IN SEADICE</p>'
            '<h1>MADE IN<br><span>SEADICE</span></h1>'
            '<p class="lead"><b>事業をサポートし、加速させるアイテムを作れる、半オーダーメイドサイト。</b><br>型を選んで、店の名前とページを入れるだけ。1つずつ3Dプリントしてお届けします（日本国内だけ）。</p></div>\n'
            '  <ol class="m-flow"><li>選ぶ</li><li>入れる</li><li>メルカリで購入</li><li>刷って届く</li></ol>\n'
            f'  <div class="scenes" role="group" aria-label="使う場面で絞る">{chips}</div>\n  <div class="m-grid">{cards}</div>\n'
            '  <p class="m-note">入れた内容は、この端末の中だけで使います。SEADICE のサーバーには送りません。支払いと配送はメルカリ（らくらくメルカリ便）です。<a href="/made/guide/" style="color:#7dd3fc">注文の流れ</a></p>\n'
            '</main>\n' + CART_BTN + scripts(cat) + FOOT)
    return write(OUT / "index.html", body)


def field_html(f):
    if f["type"] == "logo":
        return (f'<label for="f-{f["key"]}">{e(f["label"])}</label><div class="logo-in"><input id="f-{f["key"]}" type="file" accept="image/*">'
                f'<button type="button" id="f-{f["key"]}-x" hidden>外す</button></div><p class="hint">1色の点（40×40）に変えて刷ります・画像はこの端末の中で変えるだけで送りません・なくてもよい</p>')
    t = "url" if f["type"] == "url" else "text"
    extra = ' inputmode="url" autocomplete="off"' if t == "url" else f' maxlength="{f["max"]}"' if f.get("max") else ""
    hint = []
    if f.get("max"):
        hint.append(f'{f["max"]}字まで')
    if f.get("nfc"):
        hint.append("NFC に書き込みます")
    if not f.get("required"):
        hint.append("なくてもよい")
    return (f'<label for="f-{f["key"]}">{e(f["label"])}</label><input id="f-{f["key"]}" type="{t}"{extra} placeholder="{e(f.get("placeholder", ""), quote=True)}">'
            + (f'<p class="hint">{"・".join(hint)}</p>' if hint else ""))


def build_item(it):
    url = f"{URL}{it['id']}/"
    desc = f"{it['name']}（{it['how']}）を、あなたの店の言葉とページで作ります。{it['size']}。デザイン{len(it['designs'])}種から選べます。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": f"{it['name']} | {NAME}", "url": url, "description": desc, "publisher": PUB, "inLanguage": "ja"},
        crumbs((NAME, URL), (it["name"], url))]}
    designs = "".join(
        f'<label><input type="radio" name="design" value="{d["id"]}"{" checked" if i == 0 else ""}><div class="d" data-dpv="{d["id"]}"></div>{e(d["name"])}</label>'
        for i, d in enumerate(it["designs"]))
    colors = "".join(f'<label><input type="radio" name="color" value="{e(c)}"{" checked" if i == 0 else ""}>{e(c)}</label>' for i, c in enumerate(it["colors"]))
    form = (f'<form id="made-form" class="m-form" data-id="{it["id"]}" onsubmit="return false">'
            f'<fieldset><legend>デザイン</legend><div class="dz">{designs}</div></fieldset>'
            + "".join(field_html(f) for f in it["fields"]) +
            f'<fieldset><legend>色</legend><div class="chips">{colors}</div></fieldset>'
            '<label for="made-qty">個数</label><div class="qty"><button type="button" id="made-minus" aria-label="1つ減らす">−</button>'
            '<input id="made-qty" type="number" min="1" max="30" value="1" inputmode="numeric"><button type="button" id="made-plus" aria-label="1つ増やす">＋</button></div>'
            '<p id="made-warn" class="ng" aria-live="polite"></p>'
            '<button type="button" class="m-btn" id="made-add" disabled>カートに入れる</button>'
            '<p class="added" id="made-added" hidden>カートに入れました。<a href="/made/">ほかの品も選ぶ</a> ・ <a href="/made/cart/">カートを見る</a></p></form>')
    body = (head(f"{it['name']} | {NAME}", desc, url, ld) + "<body>\n" + NAV + SOON +
            f'<main>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/made/">MADE IN SEADICE</a> / {e(it["name"])}</p>\n'
            f'  <h1>{e(it["name"])}</h1>\n  <p class="lead">{e(it["how"])}。{e(it["size"])}。</p>\n'
            '  <div class="m-view" role="group" aria-label="見え方"><button type="button" data-view="2d" aria-pressed="true">平面</button><button type="button" data-view="3d" aria-pressed="false">3Dで見る</button></div>\n'
            '  <div class="m-pv" id="made-pv" aria-label="完成図"></div><div class="m-3d" id="made-3d" hidden aria-label="3Dの完成図。横になぞると回ります"></div>\n'
            f'  <div class="m-buy"><p class="p">{yen(it)}</p><span>らくらくメルカリ便（{e(it.get("ship", "ネコポス"))}）で届きます。2つ目から1つ200円引き、5つ目から300円引き、10個目から350円引き</span></div>\n'
            f'  {form}\n  <p class="m-note">{e(it["note"])}</p>\n'
            '  <p class="m-note">完成図は上から見た目安です。3Dプリントなので、表面に細い線が見えます。</p>\n'
            '</main>\n' + CART_BTN + scripts([it]) + FOOT)
    return write(OUT / it["id"] / "index.html", body)


def build_cart(cat):
    url = f"{URL}cart/"
    desc = "MADE IN SEADICE のカート。まとめて注文コードを作り、メルカリで注文します。"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": f"カート | {NAME}", "url": url, "description": desc, "publisher": PUB}
    shop = (f'<a href="{e(SHOP_URL, quote=True)}" target="_blank" rel="noopener">メルカリの「MADE IN SEADICE オーダー受付」</a>' if SHOP_URL
            else 'メルカリの「MADE IN SEADICE オーダー受付」（準備中）')
    steps = steps_many(shop)
    body = (head(f"カート | {NAME}", desc, url, ld).replace("<style>", '<meta name="robots" content="noindex">\n<style>', 1) + "<body>\n" + NAV + SOON +
            '<main>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/made/">MADE IN SEADICE</a> / カート</p>\n  <h1>カート</h1>\n'
            '  <ul class="cartlist" id="made-cart"></ul>\n'
            '  <p class="hint" style="font-size:13px;color:#7c8aa0">合計 <b id="made-count">0</b> 個（1回 30 個まで）。カートはこの端末の中にだけ残ります</p>\n'
            '  <button type="button" class="m-btn sub" id="made-3dall" hidden>まとめて3Dで見る</button><div class="m-3d" id="made-3d" hidden aria-label="カートの品を3Dで並べた完成図。横になぞると回ります"></div>\n'
            '  <button type="button" class="m-btn" id="made-order" disabled>注文する（注文コードを発行）</button>\n'
            '  <section class="res" id="made-result" hidden><h2 class="sec" style="margin-top:0">注文コードができました</h2>'
            '<p class="no">注文番号 <b id="made-no"></b></p><p id="made-lines" class="buy-note"></p>'
            '<p style="font-size:14px;font-weight:700;margin-top:10px">この注文コードは購入のときに使います。コピーするか保存して、なくさないでください。</p>'
            '<output id="made-code"></output><div style="display:grid;gap:8px;grid-template-columns:1fr 1fr">'
            '<button type="button" class="m-btn" id="made-copy" style="margin:0">注文コードをコピー</button><button type="button" class="m-btn sub" id="made-save" style="margin:0">テキストで保存</button></div>'
            f'<h2 class="sec">このあとの流れ</h2><p class="buy-note" id="made-total"></p><div id="route-one" hidden>{STEPS_ONE}<a class="m-btn" id="made-one" target="_blank" rel="noopener">メルカリの出品を開く</a></div>'
            f'<div id="route-many">{steps}<button type="button" class="m-btn sub" id="made-copyno">注文番号と中身をコピー</button></div>'
            '<p class="hint" style="font-size:13px;color:#7c8aa0;margin-top:12px"><a href="/made/guide/" style="color:#7dd3fc">注文の流れをくわしく見る</a></p></section>\n'
            '  <details id="made-last" hidden style="margin-top:20px"><summary style="font-size:14px;color:#b6c0cf">この端末で前に作った注文コード</summary><output id="made-lastcode"></output></details>\n'
            '  <p class="m-note">口コミのお願いに見返りを付けない・個人の電話番号や住所が出るページを入れない、をお願いしています。支払い・配送・返品は <a href="/kobo/shop/" style="color:#7dd3fc">お買い物について</a> に書いています。</p>\n'
            '</main>\n' + scripts(cat) + FOOT)
    return write(OUT / "cart" / "index.html", body)


def build_guide(cat):
    url = f"{URL}guide/"
    desc = "MADE IN SEADICE の注文の流れ。サイトで選んで注文コードを作り、メルカリで購入します。配送はらくらくメルカリ便。値段・日数・よくある質問。"
    faq = [
        ("会員登録はいりますか？", "SEADICE のサイトでは要りません。購入にはメルカリのアカウントを使います。"),
        ("入れた URL や店名は、どこに送られますか？", "サイトでは、あなたの端末の中で注文コードを作るだけで、SEADICE のサーバーには送りません。注文コードを取引メッセージに貼ったとき、はじめて私たちに届きます。"),
        ("注文コードをなくしました", "同じ端末なら、カートのページの「この端末で前に作った注文コード」に残っています。消えてしまったときは、もう一度品を選んで作り直してください。"),
        ("届くまで何日かかりますか？", "1つずつ刷るので、出品に書いた「発送までの日数」のうちに送ります。数が多いときは、専用出品に日数を書きます。"),
        ("住所や名前は SEADICE に伝わりますか？", "らくらくメルカリ便は匿名で送れるので、住所や名前は私たちに伝わりません。"),
        ("届いた物がおかしいときは？", "取引メッセージで知らせてください。刷り損じや、NFC・QR が開かないときは作り直して送ります。"),
        ("注文したあとで文字を直せますか？", "刷る前なら直せます。取引メッセージで、新しい注文コードを貼ってください。"),
        ("メルカリで見つけた出品から、直接頼めますか？", "頼めます。注文コードがなくても、取引メッセージで入れたい文字と開くページを教えてください。"),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "inLanguage": "ja", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        crumbs((NAME, URL), ("注文の流れ", url))]}
    words = [("購入手続き", "メルカリで出品を買うこと。支払いはメルカリで済みます"),
             ("取引メッセージ", "購入したあと、出品者とだけやりとりできる場所。ここに注文コードを貼ります"),
             ("専用出品", "まとめ買いのとき、あなたの注文に合わせて作る出品。ほかの人は買えません"),
             ("らくらくメルカリ便", "メルカリの匿名配送。MADE IN SEADICE はネコポス（厚さ3cmまで）で送ります")]
    body = (head(f"注文の流れ | {NAME}", desc, url, ld) + "<body>\n" + NAV + SOON +
            '<main>\n  <p class="breadcrumb"><a href="/">HOME</a> / <a href="/made/">MADE IN SEADICE</a> / 注文の流れ</p>\n  <h1>注文の流れ</h1>\n'
            '  <p class="lead">サイトで選んで注文コードを作り、メルカリで買います。支払いと配送はメルカリなので、SEADICE はお金も住所も預かりません。</p>\n'
            '  <ol class="m-flow"><li>選ぶ</li><li>入れる</li><li>メルカリで購入</li><li>刷って届く</li></ol>\n'
            '  <h2 class="sec">1つだけ買うとき</h2>\n  ' + STEPS_ONE.replace("下のボタンから", "カートのボタンから") + '\n'
            '  <h2 class="sec">2つ以上まとめて買うとき</h2>\n  ' + steps_many("メルカリの「MADE IN SEADICE オーダー受付」") + '\n'
            '  <h2 class="sec">メルカリの言葉</h2>\n  <dl class="words">' + "".join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a, b in words) + '</dl>\n'
            '  <h2 class="sec">値段</h2>\n  <p class="lead">品のページの値段は、税込・送料込です。メルカリの手数料も入っているので、表示のほかにかかるお金はありません。まとめて買うほど安くなります。</p>\n'
            '  <dl class="words"><dt>2〜4個目</dt><dd>1つ200円引き（送料が1回分で済む分）</dd><dt>5〜9個目</dt><dd>1つ300円引き</dd><dt>10個目から</dt><dd>1つ350円引き</dd></dl>\n'
            '  <p class="lead">たくさんのときは、ネコポスに入らないことがあります。そのときも送料は私たちが持ちます。</p>\n'
            '  <h2 class="sec">よくある質問</h2>\n  <div class="faq">' + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq) + '</div>\n'
            '  <a class="m-btn" href="/made/">カタログを見る</a>\n'
            '</main>\n' + CART_BTN + scripts(cat) + FOOT)
    return write(OUT / "guide" / "index.html", body)


def main():
    cat = json.loads(CAT.read_text())
    made = [("use", build_index(cat)), ("use", build_cart(cat)), ("use", build_guide(cat))] + [("use", build_item(it)) for it in cat]
    for typ, f in made:
        subprocess.run([sys.executable, str(ROOT / "scripts/apply_page_type.py"), typ, str(f)], check=True, capture_output=True)
    print(f"built {len(made)} pages ({len(cat)} items) -> {OUT}")


if __name__ == "__main__":
    main()
