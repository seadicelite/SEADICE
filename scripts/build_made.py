#!/usr/bin/env python3
"""MADE IN SEADICE（seadice.win/made/）を made/catalog.json から作る。日本限定・日本語（2026-12-04 ユーザー決定）。

おしゃれなオンラインのオーダーメイド3Dプリント店（2026-12-06）。サイトの他のページ（暗い見た目）とは分けて、
明るい店の見た目を自前の CSS で持つ（apply_page_type.py は当てない）。
言葉: 「スマホからでも簡単に作れる事業用アイテム」「事業をサポート、加速させる半オーダーメイド」。

- 一覧 /made/ … ヒーロー・カタログ（場面で絞る）・購入の流れ・まとめ買いの値引き
- 品 /made/{id}/ … デザイン・入力欄・色・個数、平面／3Dの完成図、カートへ
- カート /made/cart/ … まとめて3D・合計（まとめ買い値引き）・注文コード（SC1.…、読むのは scripts/craft_order.py）
  → 1点はメルカリのプロフィールから同じ名前の出品を購入、2点以上はどれかの出品にコメント→専用出品（出品URLは売れるたびに変わるので貼らない）
- 購入の流れ /made/guide/ … メルカリの言葉で流れ・値段・よくある質問
向きは「サイト → メルカリ」だけ。メルカリの出品文に seadice.win は書かない（外部サイト誘導にしない。2026-12-06）。
値段は catalog.json の price（税込・送料込・円。利益全品500円。NFCは注文ごとに選べて、入れると+100円（catalog の nfc_add・カートの n）、利益1つ約200円。12-08 に下げた）。まとめ買い値引きは made.js の offAll()（合計から1回）。
入れた内容は「注文する」を押したときだけ Firestore made_orders に届く（書くだけ・読むのは scripts/made_inbox.py・受け取ったら消す）。登録・個人情報の収集はしない。
品を足すときは made/catalog.json に1件足し、kobo/designs/ に型を1本作る。動きは p/made/made.js（手で書いたファイル）。
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_kobo import PUB, crumbs, write  # noqa: E402

CAT = ROOT / "made/catalog.json"
PHOTOS = ROOT / "made/photos"   # 実物の写真: made/photos/<品のid>-1.jpg などを置くと、960px・WebP にしてカタログと品のページに出す
OUT = ROOT / "p/made"
URL = "https://seadice.win/made/"
NAME = "MADE IN SEADICE"
SHOP_URL = ""   # メルカリのプロフィールの URL（jp.mercari.com/user/profile/…・売れても変わらない）。出品したら入れて build し直す
READY = False   # 注文を受け付け始めたら True（ページの一番上の「準備中」を消す）
JS_V = 16
e = html.escape

CSS = """
:root{--bg:#F6F6F3;--card:#fff;--tile:#ECEDEF;--ink:#0B0B12;--ink2:#474C57;--muted:#8A909C;--line:#E3E4E7;--blue:#2F7BFF;--g:16px;--en:'Unbounded',-apple-system,sans-serif}
@media(min-width:600px){:root{--g:28px}}@media(min-width:960px){:root{--g:48px}}
*{box-sizing:border-box;margin:0;padding:0}html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--ink);font-family:-apple-system,'Helvetica Neue','Hiragino Sans','Hiragino Kaku Gothic ProN',sans-serif;line-height:1.75;overflow-x:clip}
a{color:inherit}img,svg{display:block}[hidden]{display:none!important}:focus-visible{outline:2px solid var(--blue);outline-offset:3px}
.wrap{max-width:1180px;margin:0 auto;padding:0 var(--g)}
.soon{background:var(--ink);color:#fff;font-size:12px;text-align:center;padding:7px var(--g);letter-spacing:.04em}.soon b{color:var(--blue);margin-right:8px}
header{position:sticky;top:0;z-index:30;background:rgba(246,246,243,.86);backdrop-filter:saturate(1.4) blur(12px);-webkit-backdrop-filter:saturate(1.4) blur(12px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;gap:16px;height:60px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--en);font-weight:600;font-size:13px;letter-spacing:.08em;white-space:nowrap}.brand svg{width:26px;height:26px}
header nav{margin-left:auto;display:flex;align-items:center;gap:6px}
header nav a{text-decoration:none;font-size:13px;color:var(--ink2);padding:8px 10px;border-radius:999px}header nav a:hover{color:var(--ink)}
.cart-ic{position:relative;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;background:var(--ink);color:#fff!important;padding:0!important}
.cart-ic svg{width:20px;height:20px}.cart-ic b{position:absolute;top:-2px;right:-2px;min-width:20px;height:20px;border-radius:999px;background:var(--blue);color:#fff;font-size:11px;display:flex;align-items:center;justify-content:center;padding:0 5px}
@media(max-width:480px){header nav .hide-s{display:none}.brand{font-size:11px}}
.eyebrow{font-family:var(--en);font-size:11px;font-weight:600;letter-spacing:.18em;color:var(--blue);text-transform:uppercase}
h1,h2{letter-spacing:-.01em;line-height:1.3}
.hero{display:grid;gap:28px;padding:40px 0 48px}@media(min-width:900px){.hero{grid-template-columns:1.05fr 1fr;align-items:center;padding:72px 0}}
.hero h1{font-size:clamp(34px,9vw,64px);font-weight:800;margin:14px 0 16px;line-height:1.2}.hero h1 span{color:var(--blue)}
.hero .what{font-size:clamp(17px,4.4vw,22px);font-weight:800;margin-top:12px}.hero .what+h1{margin-top:4px}.hero p.sub{color:var(--ink2);font-size:15px;max-width:30em}.hero p.sub+p.sub{margin-top:8px}.hero .one{display:block;color:var(--ink);font-size:16px}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:52px;padding:0 26px;border-radius:999px;border:0;background:var(--ink);color:#fff;font:inherit;font-weight:700;font-size:15px;text-decoration:none;cursor:pointer;transition:transform .15s,background .15s}
.btn:hover{transform:translateY(-1px)}.btn:disabled{opacity:.3;cursor:default;transform:none}.btn.line{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 1.5px var(--ink)}.btn.blue{background:var(--blue)}.btn.full{width:100%}
.collage{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;aspect-ratio:1}
.collage div{background:var(--tile);border-radius:22px;display:flex;align-items:center;justify-content:center;padding:14%}.collage div:first-child{grid-row:span 2;padding:12%}
.collage svg,.tile svg{width:100%;height:100%;filter:drop-shadow(0 10px 14px rgba(11,11,18,.16))}
.points{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;background:var(--line);border-block:1px solid var(--line)}@media(min-width:760px){.points{grid-template-columns:repeat(4,1fr)}}
.points li{list-style:none;background:var(--bg);display:flex;align-items:center;gap:10px;padding:16px var(--g);font-size:13px;font-weight:600}.points svg{width:22px;height:22px;color:var(--blue);flex:none}
section{padding:56px 0}.sec-h{display:flex;align-items:end;justify-content:space-between;gap:12px;margin-bottom:20px}.sec-h h2{font-size:clamp(24px,6vw,34px);font-weight:800;margin-top:6px}
.scenes{display:flex;gap:8px;overflow-x:auto;margin:0 calc(var(--g)*-1) 18px;padding:0 var(--g) 4px;scrollbar-width:none}
.scenes button{flex:none;min-height:38px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink2);font:inherit;font-size:13px;cursor:pointer}
.scenes button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff;font-weight:700}
.grid{display:grid;gap:14px;grid-template-columns:1fr 1fr}@media(min-width:900px){.grid{grid-template-columns:repeat(3,1fr);gap:22px}}
.made-item{display:block;text-decoration:none;color:var(--ink)}.made-item .tile{aspect-ratio:1;background:var(--tile);border-radius:18px;display:flex;align-items:center;justify-content:center;padding:16%;transition:transform .25s}
.made-item:hover .tile{transform:scale(1.015)}.made-item .meta{padding:10px 2px 0}.made-item .sc{font-size:11px;color:var(--muted)}
.made-item .nm{display:flex;justify-content:space-between;gap:8px;font-weight:700;font-size:14px;line-height:1.45}.made-item .nm span{white-space:nowrap}.made-item small{display:block;color:var(--ink2);font-size:12px}
.price em{font-style:normal;font-size:11px;color:var(--muted);font-weight:400}
.flow{list-style:none;display:grid;gap:12px;counter-reset:f}@media(min-width:900px){.flow{grid-template-columns:repeat(5,1fr)}}
.flow li{counter-increment:f;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;display:grid;grid-template-columns:auto 1fr;gap:4px 14px;align-items:center}
@media(min-width:900px){.flow li{grid-template-columns:1fr;align-content:start}}
.flow .ic{grid-row:span 2;position:relative;width:48px;height:48px;border-radius:14px;background:var(--tile);display:flex;align-items:center;justify-content:center}.flow .ic svg{width:24px;height:24px}
@media(min-width:900px){.flow .ic{grid-row:auto;margin-bottom:8px}}
.flow .ic::after{content:counter(f);position:absolute;top:-6px;right:-6px;width:20px;height:20px;border-radius:50%;background:var(--blue);color:#fff;font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center;font-family:var(--en)}
.flow b{font-size:15px}.flow span{font-size:13px;color:var(--ink2);line-height:1.6}
.tiers{display:grid;grid-template-columns:1fr;gap:10px;max-width:320px}.tiers div{background:var(--ink);color:#fff;border-radius:18px;padding:18px 14px}.tiers div:nth-child(3){background:var(--blue)}
.tiers small{display:block;font-size:12px;opacity:.7}.tiers b{font-family:var(--en);font-size:clamp(20px,5vw,30px);font-weight:600}.tiers b em{font-style:normal;font-size:12px;margin-left:2px}
.note{font-size:12px;color:var(--muted);margin-top:12px}.note a{color:var(--blue)}
.crumb{font-size:12px;color:var(--muted);padding:18px 0 0}.crumb a{color:var(--muted)}
.item{display:grid;gap:24px;padding:16px 0 56px}@media(min-width:900px){.item{grid-template-columns:1.1fr 1fr;gap:56px;align-items:start}.item .stage{position:sticky;top:80px}}
.stage .tile,.m-3d{aspect-ratio:1;background:var(--tile);border-radius:22px;display:flex;align-items:center;justify-content:center;padding:12%}
.m-3d{padding:0;overflow:hidden;touch-action:pan-y;cursor:grab}.m-3d canvas{display:block}
.m-view{display:inline-flex;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:3px;margin-bottom:12px}
.m-view button{min-height:36px;padding:0 18px;border-radius:999px;border:0;background:transparent;color:var(--ink2);font:inherit;font-size:13px;cursor:pointer}.m-view button[aria-pressed=true]{background:var(--ink);color:#fff;font-weight:700}
.tile.real{padding:0;overflow:hidden;position:relative}.tile.real img{width:100%;height:100%;object-fit:cover}.tile.real span{position:absolute;left:12px;top:12px;background:var(--ink);color:#fff;font-size:11px;font-weight:700;padding:3px 9px;border-radius:99px}
.real{margin:14px 0 0}.real img{width:100%;border-radius:22px;display:block}.real figcaption{font-size:12px;color:var(--muted);margin-top:6px;text-align:center}
.stage .tip{font-size:12px;color:var(--muted);margin-top:8px;text-align:center}
.item h1{font-size:clamp(26px,6.5vw,38px);font-weight:800;margin:6px 0 4px}.item .lead{color:var(--ink2);font-size:14px}
.item .bigprice{font-size:28px;font-weight:600;margin:12px 0 2px;font-family:var(--en)}.item .bigprice em{font-family:-apple-system,sans-serif;font-style:normal;font-size:12px;color:var(--muted);font-weight:400;margin-left:8px}
.m-form{margin-top:8px}.m-form fieldset{border:0;margin-top:22px}.m-form legend,.m-form label.lb{display:block;font-size:13px;font-weight:700;margin:22px 0 8px}.m-form fieldset legend{margin-top:0}
.m-form input[type=text],.m-form input[type=url]{width:100%;min-height:52px;font:inherit;font-size:16px;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:0 16px}
.m-form input:focus{outline:none;border-color:var(--ink)}.hint{font-size:12px;color:var(--muted);margin-top:6px}
.dz{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.dz label{position:relative;cursor:pointer;text-align:center;font-size:12px;color:var(--ink2)}
.dz input{position:absolute;opacity:0;pointer-events:none}.dz .d{aspect-ratio:1;display:flex;align-items:center;justify-content:center;background:var(--tile);border-radius:14px;margin-bottom:6px;padding:14%;box-shadow:inset 0 0 0 1.5px transparent}
.dz svg{width:100%;height:100%}.dz label:has(input:checked) .d{box-shadow:inset 0 0 0 2px var(--ink)}.dz label:has(input:checked){color:var(--ink);font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips label{position:relative;display:flex;align-items:center;gap:8px;min-height:42px;padding:0 16px 0 10px;border:1px solid var(--line);background:var(--card);border-radius:999px;cursor:pointer;font-size:13px}
.chips input{position:absolute;opacity:0;pointer-events:none}.chips label:not(:has(i)){padding:0 16px}.price em{margin-left:6px}.chips i{width:20px;height:20px;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(0,0,0,.15)}.chips label:has(input:checked){border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);font-weight:700}
.qty{display:inline-flex;align-items:center;border:1px solid var(--line);background:var(--card);border-radius:999px}
.qty button{width:48px;height:48px;border:0;background:transparent;font-size:20px;cursor:pointer;color:var(--ink)}.qty input{width:52px;height:48px;border:0;text-align:center;font:inherit;font-size:16px;background:transparent;-moz-appearance:textfield}
.qty input::-webkit-inner-spin-button{-webkit-appearance:none}
.logo-in{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.logo-in input{font-size:13px;color:var(--ink2)}.logo-in button{min-height:38px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);font:inherit;font-size:13px;cursor:pointer}
#made-warn{font-size:13px;color:#D33;margin-top:10px}.added{margin-top:12px;font-size:13px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}.added a{color:var(--blue);font-weight:700}
.spec{list-style:none;margin-top:26px;border-top:1px solid var(--line)}.spec li{display:flex;gap:12px;align-items:flex-start;padding:14px 0;border-bottom:1px solid var(--line);font-size:13px;color:var(--ink2)}
.spec svg{width:20px;height:20px;flex:none;color:var(--ink);margin-top:2px}.spec b{color:var(--ink)}
.page{padding:16px 0 64px;max-width:760px}.page h1{font-size:clamp(28px,7vw,40px);font-weight:800;margin:8px 0 12px}.page h2{font-size:20px;font-weight:800;margin:40px 0 14px}.page .lead{color:var(--ink2)}
.cartlist{list-style:none;margin-top:16px}.cartlist li{display:grid;grid-template-columns:76px 1fr auto;gap:14px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px;margin-bottom:10px;font-size:14px}
.cartlist .pv-s{background:var(--tile);border-radius:12px;aspect-ratio:1;display:flex;align-items:center;justify-content:center;padding:12%}.cartlist .pv-s svg{width:100%;height:100%}
.cartlist small{display:block;color:var(--muted);font-size:12px;word-break:break-all}.cartlist button{min-height:38px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:transparent;font:inherit;font-size:12px;white-space:nowrap;cursor:pointer}
.cartlist li.none{display:block;text-align:center;color:var(--muted);padding:32px}.cartlist .none a{color:var(--blue);font-weight:700}
.sum{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 12px;font-size:12px;color:var(--ink2);margin:6px 0 16px}
.stack{display:grid;gap:10px}.m-3d.wide{aspect-ratio:4/3}
.ord{border:1px solid var(--line);border-radius:18px;padding:16px;margin-top:14px}.ord-h{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;font-weight:800;font-size:15px}.ord-h b{width:26px;height:26px;border-radius:50%;background:var(--ink);color:#fff;font-size:12px;display:flex;align-items:center;justify-content:center;font-family:var(--en)}.ord-h small{flex-basis:100%;font-weight:400;font-size:12px;color:var(--ink2)}.res{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:22px;margin-top:24px}.res h2{margin-top:0}.res .no{font-size:14px;color:var(--ink2)}.res .no b{font-family:var(--en);font-weight:600;font-size:28px;color:var(--ink);margin-left:8px}
#made-total{font-weight:700;font-size:15px;margin:10px 0}
#made-code,#made-lastcode{display:block;white-space:pre-wrap;word-break:break-all;font-size:12px;color:var(--ink2);background:var(--bg);border-radius:12px;padding:12px;margin:12px 0;font-family:ui-monospace,Menlo,monospace}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.steps{list-style:none;counter-reset:s;display:grid;gap:14px;margin:12px 0 16px}.steps li{counter-increment:s;display:grid;grid-template-columns:32px 1fr;gap:2px 12px;font-size:14px}
.steps li::before{content:counter(s);grid-row:span 2;width:28px;height:28px;border-radius:50%;background:var(--ink);color:#fff;font-weight:700;font-size:12px;display:flex;align-items:center;justify-content:center;font-family:var(--en)}.steps span{color:var(--ink2);font-size:13px}
.words{display:grid;grid-template-columns:auto 1fr;gap:10px 16px;font-size:14px}.words dt{font-weight:700}.words dd{color:var(--ink2)}
.faq details{border-bottom:1px solid var(--line);padding:16px 0}.faq summary{font-weight:700;cursor:pointer;font-size:15px;list-style:none;display:flex;justify-content:space-between;gap:12px}.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:'+';color:var(--muted)}.faq details[open] summary::after{content:'−'}.faq p{color:var(--ink2);font-size:14px;margin-top:8px}
footer{background:var(--ink);color:#B8BCC6;font-size:12px;padding:40px 0 48px;margin-top:24px}footer .wrap{display:grid;gap:18px}footer .brand{color:#fff}footer nav{display:flex;flex-wrap:wrap;gap:6px 18px}footer a{text-decoration:none}footer a:hover{color:#fff}
"""

MARK = ('<svg viewBox="30 30 240 240" aria-hidden="true"><path fill="currentColor" d="M58 30H242A28 28 0 0 1 270 58V86H86V159H196V196H30V58A28 28 0 0 1 58 30Z"/>'
        '<path fill="#2F7BFF" d="M270 104V242A28 28 0 0 1 242 270H58A28 28 0 0 1 30 242V214H214V141H104V104Z"/></svg>')


def ico(d):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


I_CART = "M3 4h2l2.2 11.2a2 2 0 0 0 2 1.6h7.6a2 2 0 0 0 2-1.5L20.5 8H6.2M10 20.5h.01M17 20.5h.01"
I_GRID = "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"
I_EDIT = "M7 3h10a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM9 8h6M9 12h6M9 16h3"
I_CODE = "M4 7h16M4 12h16M4 17h10M18 15l2 2-2 2"
I_BAG = "M5 8h14l-1.5 11a2 2 0 0 1-2 1.8h-7a2 2 0 0 1-2-1.8zM9 8V6a3 3 0 0 1 6 0v2"
I_BOX = "M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"
I_PHONE = "M8 2.5h8a2 2 0 0 1 2 2v15a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2v-15a2 2 0 0 1 2-2zM11 18.5h2"
I_CUBE = "M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3zM12 12l8.5-4.7M12 12v9.5M12 12L3.5 7.3"
I_YEN = "M6 3l6 8 6-8M12 11v10M7 12h10M7 16h10"
I_LOCK = "M6 10h12v10H6zM8.5 10V7a3.5 3.5 0 0 1 7 0v3"
I_TRUCK = "M2.5 6h11v10h-11zM13.5 9.5h4l3 3V16h-7zM6.5 18.5a1.5 1.5 0 1 0 0-.01M17 18.5a1.5 1.5 0 1 0 0-.01"
I_RULER = "M3 15l12-12 6 6-12 12zM7 11l2 2M10 8l2 2M13 5l2 2"
SWATCH = {"白": "#F2F3F5", "黒": "#1E2026", "青": "#2F7BFF", "グレー": "#9AA1AC", "白地に黒": "linear-gradient(135deg,#F2F3F5 50%,#05050C 50%)"}

FLOW = [(I_GRID, "選ぶ", "カタログから品とデザインを選ぶ"),
        (I_EDIT, "入れる", "好きな文字・画像・URLを入れて、3Dで確かめる"),
        (I_CODE, "注文番号", "カートで発行。注文番号と注文コードをコピー・保存"),
        (I_BAG, "メルカリで購入", "注文番号の名前の専用出品を購入して、チャットで注文コードを送る"),
        (I_BOX, "届く", "1つずつ刷って確かめ、らくらくメルカリ便で")]


def head(title, desc, url, ld, noindex=False):
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc, quote=True)}">\n<link rel="canonical" href="{url}">\n'
            + ('<meta name="robots" content="noindex">\n' if noindex else '') +
            '<meta name="theme-color" content="#F6F6F3">\n'
            f'<meta property="og:title" content="{e(title, quote=True)}">\n<meta property="og:description" content="{e(desc, quote=True)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:type" content="website">\n<meta name="twitter:card" content="summary">\n'
            '<link rel="icon" type="image/png" href="/favicon.png">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@600&display=swap">\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
            f'<style>{CSS}</style>\n</head>\n')


SOON = '' if READY else '<p class="soon" role="status"><b>現在準備中</b>注文はまだ受け付けていません。作る・3Dで見る・注文コードは試せます</p>\n'
HEADER = ('<header><div class="wrap"><a class="brand" href="/made/">' + MARK + 'MADE IN SEADICE</a>'
          '<nav aria-label="MADE IN SEADICE"><a class="hide-s" href="/made/#catalog">カタログ</a><a href="/made/guide/">購入の流れ</a>'
          '<a class="cart-ic" href="/made/cart/" aria-label="カート">' + ico(I_CART) + '<b data-cart-count hidden>0</b></a></nav></div></header>\n')
FOOT = ('<footer><div class="wrap"><a class="brand" href="/made/">' + MARK + 'MADE IN SEADICE</a>'
        '<p>好きな文字と、好きな画像が入るグッズ。1つずつ3Dプリントして、日本国内にお届けします。</p>'
        '<nav><a href="/made/#catalog">カタログ</a><a href="/made/guide/">購入の流れ</a><a href="/made/cart/">カート</a>'
        '<a href="/kobo/">SEADICE CRAFT</a><a href="/kobo/shop/">お買い物について</a><a href="/promise/">七ヶ条</a><a href="/">SEADICE</a></nav>'
        '<p>&copy; SEADICE</p></div></footer>\n</body>\n</html>\n')


def scripts(cat):
    data = [{k: it[k] for k in ("id", "name", "shape", "colors", "fields", "sample", "designs", "price", "mercari", "nfc_add") if k in it} for it in cat]
    return ('<script src="/made/qrcode.min.js"></script>\n'
            f'<script>window.MADE={json.dumps(data, ensure_ascii=False)};window.MADE_SHOP={json.dumps(SHOP_URL)};</script>\n'
            f'<script src="/made/made.js?v={JS_V}"></script>\n')


def page(title, desc, url, ld, body, cat, noindex=False):
    return head(title, desc, url, ld, noindex) + "<body>\n" + SOON + HEADER + "<main>\n" + body + "</main>\n" + scripts(cat) + FOOT


def yen(it, big=False):
    if not it.get("price"):
        return '値段は準備中'
    add, p = it.get("nfc_add"), it["price"]
    if big:
        no = f"・NFC入りは+{add}円" if add else ""
        return f'<span id="made-price">{p + (add or 0):,}円</span><em>税込・送料込{no}</em>'
    plus = f"<em>NFC +{add}円</em>" if add else ""
    return f'<span class="price"><b>{p:,}円</b>{plus}</span>'


def steps(shop):
    """注文はすべて専用出品（商品名＝注文番号）で受ける。ほかの人がまちがえて買わないように（2026-12-08 ユーザー決定）"""
    return ('<ol class="steps">'
            f'<li><b>注文番号をコメント</b><span>{shop}のどれか1つに、コピーした注文番号と中身をコメントしてください。URL や文字は書かなくて大丈夫です</span></li>'
            '<li><b>注文番号の名前の専用出品ができる</b><span>商品の名前が注文番号（例: SC-7FDD）の、あなた専用の出品を作ります。ほかの人がまちがえて買うことはありません</span></li>'
            '<li><b>購入して、チャットで注文コードを送る</b><span>専用出品を購入したら、取引画面のチャット（取引メッセージ）に注文コードをまるごと貼って送ってください</span></li>'
            '<li><b>届くのを待つ</b><span>1つずつ刷って、開くページを確かめてから、らくらくメルカリ便で送ります</span></li></ol>')


FLOW_HTML = '<ol class="flow">' + "".join(f'<li><div class="ic">{ico(i)}</div><b>{t}</b><span>{s}</span></li>' for i, t, s in FLOW) + '</ol>'
TIERS = '<div class="tiers"><div><small>5個以上</small><b>−200<em>円</em></b></div></div>'


def build_index(cat):
    desc = "世界にひとつだけのオリジナルグッズを作れる。オーダーメイドなのに、お手頃価格。かざすタグ・NFCカード・立体サインなど、型を選んで好きな文字や画像を入力するだけ。お店のPRやショップカード、イベント、プレゼントにも。1つから注文OK。3Dプリンターでひとつずつ丁寧に製作し、送料込み・匿名でお届けします。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": NAME, "url": URL, "description": desc, "publisher": PUB, "inLanguage": "ja"},
        crumbs((NAME, URL))]}
    scenes = []   # 業種（catalog.json の who。2026-12-07 ユーザーが挙げた主な顧客の順）
    for it in cat:
        for w in it.get("who", [it["scene"]]):
            if w not in scenes:
                scenes.append(w)
    chips = '<button type="button" data-scene="all" aria-pressed="true">すべて</button>' + "".join(
        f'<button type="button" data-scene="{e(s)}" aria-pressed="false">{e(s)}</button>' for s in scenes)
    cards = "".join(
        f'<a class="made-item" href="/made/{it["id"]}/" data-scene="{e(it["scene"])}" data-who="{e("|".join(it.get("who", [it["scene"]])))}">'
        + (f'<div class="tile real"><img src="{photos(it["id"])[0]}" alt="{e(it["name"])}の実物" loading="lazy" decoding="async"><span>実物</span></div>' if photos(it["id"]) else f'<div class="tile" data-preview="{it["id"]}"></div>')
        + f'<div class="meta"><span class="sc">{e(it["scene"])}・デザイン{len(it["designs"])}種</span><p class="nm">{e(it["name"])}{yen(it)}</p><small>{e(it["how"])}</small></div></a>'
        for it in cat)
    ids = {it["id"] for it in cat}
    col = [x for x in ("nfc-coaster", "nfc-card", "open-sign") if x in ids]
    points = [(I_PHONE, "スマホで作れる"), (I_CUBE, "3Dで確かめる"), (I_YEN, "1つから・送料込"), (I_LOCK, "登録いらず")]
    body = ('<div class="wrap"><div class="hero"><div><p class="eyebrow">Made to order · 3D printed</p><p class="what">世界にひとつだけのオリジナルグッズを作れる</p>'
            '<h1>オーダーメイドなのに、<br><span>お手頃価格。</span></h1>'
            '<p class="sub">かざすタグ・NFCカード・立体サインなど、型を選んで、好きな文字や画像を入力、自分だけのオリジナルグッズが作れます。</p>'
            '<p class="sub">作ったアイテムはメルカリでまとめて購入できます。</p>'
            '<p class="sub">お店のPRやショップカード、イベント、プレゼントにも。</p>'
            '<p class="sub"><b class="one">1つから注文OK！</b>3Dプリンターでひとつずつ丁寧に製作し、送料込み匿名でお届けします。</p>'
            '<div class="cta"><a class="btn" href="#catalog">カタログを見る</a><a class="btn line" href="#flow">購入の流れ</a></div></div>'
            '<div class="collage" aria-hidden="true">' + "".join(f'<div data-preview="{x}"></div>' for x in col) + '</div></div></div>\n'
            '<ul class="points">' + "".join(f'<li>{ico(i)}{t}</li>' for i, t in points) + '</ul>\n'
            f'<section id="catalog"><div class="wrap"><div class="sec-h"><div><p class="eyebrow">Catalog</p><h2>カタログ</h2></div></div>'
            f'<div class="scenes" role="group" aria-label="業種で絞る">{chips}</div><div class="grid">{cards}</div></div></section>\n'
            f'<section id="flow"><div class="wrap"><div class="sec-h"><div><p class="eyebrow">How to order</p><h2>購入の流れ</h2></div></div>{FLOW_HTML}'
            '<p class="note">支払いと配送はメルカリ。SEADICE はお金も住所も預かりません。<a href="/made/guide/">くわしく見る</a></p></div></section>\n'
            f'<section><div class="wrap"><div class="sec-h"><div><p class="eyebrow">Bulk discount</p><h2>5個以上で、200円引き。</h2></div></div>{TIERS}'
            '<p class="note">合計金額から引きます。品は混ぜてもかまいません。入れた内容は、カートで「注文する」を押したときだけ SEADICE に届きます。</p></div></section>\n')
    return write(OUT / "index.html", page(f"{NAME} | 世界にひとつだけのオリジナルグッズを作れる オーダーメイドなのにお手頃価格", desc, URL, ld, body, cat))


def field_html(f):
    if f["type"] == "logo":
        return (f'<label class="lb" for="f-{f["key"]}">{e(f["label"])}</label><div class="logo-in"><input id="f-{f["key"]}" type="file" accept="image/*">'
                f'<button type="button" id="f-{f["key"]}-x" hidden>外す</button></div><p class="hint">1色の点（40×40）に変えて刷ります' + ('' if f.get("required") else '・なくてもよい') + '</p>')
    t = "url" if f["type"] == "url" else "text"
    extra = ' inputmode="url" autocomplete="off"' if t == "url" else f' maxlength="{f["max"]}"' if f.get("max") else ""
    hint = []
    if f.get("max"):
        hint.append(f'{f["max"]}字まで')
    if f.get("nfc"):
        hint.append("NFC に書き込みます")
    if not f.get("required"):
        hint.append("なくてもよい")
    h = (f'<label class="lb" for="f-{f["key"]}">{e(f["label"])}</label><input id="f-{f["key"]}" type="{t}"{extra} placeholder="{e(f.get("placeholder", ""), quote=True)}">'
         + (f'<p class="hint">{"・".join(hint)}</p>' if hint else ""))
    return f'<div data-nfc-only>{h}</div>' if f.get("nfc_only") else h


def build_item(it):
    url = f"{URL}{it['id']}/"
    desc = f"{it['name']}（{it['how']}）を、あなたの言葉とページで作ります。{it['size']}。デザイン{len(it['designs'])}種。スマホで作って3Dで確かめられます。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": f"{it['name']} | {NAME}", "url": url, "description": desc, "publisher": PUB, "inLanguage": "ja"},
        crumbs((NAME, URL), (it["name"], url))]}
    designs = "".join(
        f'<label><input type="radio" name="design" value="{d["id"]}"{" checked" if i == 0 else ""}><div class="d" data-dpv="{d["id"]}"></div>{e(d["name"])}</label>'
        for i, d in enumerate(it["designs"]))
    colors = "".join(f'<label><input type="radio" name="color" value="{e(c)}"{" checked" if i == 0 else ""}><i style="background:{SWATCH.get(c, "#ccc")}"></i>{e(c)}</label>'
                     for i, c in enumerate(it["colors"]))
    form = (f'<form id="made-form" class="m-form" data-id="{it["id"]}" onsubmit="return false">'
            f'<fieldset><legend>デザイン</legend><div class="dz">{designs}</div></fieldset>'
            + (f'<fieldset><legend>NFC（かざすとページが開く）</legend><div class="chips"><label><input type="radio" name="nfc" value="1" checked>入れる（+{it["nfc_add"]}円）</label>'
               '<label><input type="radio" name="nfc" value="0">入れない</label></div></fieldset>' if it.get("nfc_add") else "")
            + "".join(field_html(f) for f in it["fields"]) +
            f'<fieldset><legend>色</legend><div class="chips">{colors}</div></fieldset>'
            '<label class="lb" for="made-qty">個数</label><div class="qty"><button type="button" id="made-minus" aria-label="1つ減らす">−</button>'
            '<input id="made-qty" type="number" min="1" max="30" value="1" inputmode="numeric"><button type="button" id="made-plus" aria-label="1つ増やす">＋</button></div>'
            '<p id="made-warn" aria-live="polite"></p>'
            '<button type="button" class="btn full" id="made-add" disabled>カートに入れる</button>'
            '<p class="added" id="made-added" hidden>カートに入れました。<a href="/made/#catalog">ほかの品も選ぶ</a> ・ <a href="/made/cart/">カートを見る</a></p></form>')
    spec = [(I_RULER, f'<b>大きさ</b>　{e(it["size"])}'),
            (I_TRUCK, f'<b>届け方</b>　らくらくメルカリ便（{e(it.get("ship", "ネコポス"))}）・送料込'),
            (I_YEN, '<b>まとめ買い</b>　5個以上で、合計金額から200円引き'),
            (I_LOCK, f'<b>お願い</b>　{e(it["note"])}'),
            (I_CUBE, '<b>見た目</b>　3Dプリントなので、表面に細い線が見えます。完成図は目安です')]
    body = (f'<div class="wrap"><p class="crumb"><a href="/made/">MADE IN SEADICE</a> / <a href="/made/#catalog">カタログ</a> / {e(it["name"])}</p>'
            '<div class="item"><div class="stage">'
            '<div class="m-view" role="group" aria-label="見え方"><button type="button" data-view="2d" aria-pressed="true">平面</button><button type="button" data-view="3d" aria-pressed="false">3Dで見る</button></div>'
            '<div class="tile" id="made-pv" aria-label="完成図"></div><div class="m-3d" id="made-3d" hidden aria-label="3Dの完成図。横になぞると回ります"></div>'
            '<p class="tip">入れた文字やデザインが、その場で完成図に出ます</p>'
            + ("".join(f'<figure class="real"><img src="{u}" alt="{e(it["name"])}の実物" loading="lazy" decoding="async"><figcaption>実物（見本）</figcaption></figure>' for u in photos(it["id"]))) +
            '</div>'
            f'<div><p class="eyebrow">{e(it["scene"])}</p><h1>{e(it["name"])}</h1><p class="lead">{e(it["how"])}</p>'
            f'<p class="bigprice">{yen(it, True)}</p>{form}'
            '<ul class="spec">' + "".join(f'<li>{ico(i)}<span>{t}</span></li>' for i, t in spec) + '</ul></div></div></div>\n')
    return write(OUT / it["id"] / "index.html", page(f"{it['name']} | {NAME}", desc, url, ld, body, [it]))


def photos(item_id):
    """made/photos/<id>-*.jpg|jpeg|png|webp を p/made/img/ に WebP（長い辺960px・q68）で書き、URL の表を返す。"""
    if not PHOTOS.exists():
        return []
    from PIL import Image, ImageOps
    out = []
    for src in sorted(PHOTOS.glob(f"{item_id}-*")):
        if src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        dst = OUT / "img" / (src.stem + ".webp")
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            dst.parent.mkdir(parents=True, exist_ok=True)
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            im.thumbnail((960, 960))
            im.save(dst, "WEBP", quality=68)
        out.append(f"/made/img/{dst.name}")
    return out


def build_cart(cat):
    url = f"{URL}cart/"
    desc = "MADE IN SEADICE のカート。まとめて3Dで見て、注文コードを作り、メルカリで購入します。"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": f"カート | {NAME}", "url": url, "description": desc, "publisher": PUB}
    shop = (f'<a href="{e(SHOP_URL, quote=True)}" target="_blank" rel="noopener">メルカリの SEADICE の出品</a>' if SHOP_URL
            else 'メルカリの SEADICE の出品（準備中）')
    body = ('<div class="wrap"><div class="page"><p class="crumb"><a href="/made/">MADE IN SEADICE</a> / カート</p><h1>カート</h1>'
            '<ul class="cartlist" id="made-cart"></ul>'
            '<p class="sum"><span>合計 <b id="made-count">0</b> 個（1回 30 個まで）</span><span>カートはこの端末の中にだけ残ります</span></p>'
            '<div class="stack"><button type="button" class="btn line full" id="made-3dall" hidden>まとめて3Dで見る</button>'
            '<div class="m-3d wide" id="made-3d" hidden aria-label="カートの品を3Dで並べた完成図。横になぞると回ります"></div>'
            '<button type="button" class="btn full" id="made-order" disabled>注文する（注文コードを発行）</button></div>'
            '<section class="res" id="made-result" hidden><h2>注文番号ができました</h2>'
            '<div class="ord"><p class="ord-h"><b>1</b>注文番号<small>メルカリの商品の名前になります</small></p>'
            '<p class="no"><b id="made-no"></b></p><p id="made-lines" class="note"></p><p id="made-total"></p>'
            '<p id="made-sent" class="note" role="status" style="font-weight:700;color:var(--ink)"></p><button type="button" class="btn blue full" id="made-copyno">注文番号をコピーして、メルカリでコメント</button></div>'
            '<div class="ord"><p class="ord-h"><b>2</b>注文コード<small>購入したら、取引画面のチャットで送ります</small></p>'
            '<output id="made-code"></output><div class="two">'
            '<button type="button" class="btn" id="made-copy">コピー</button><button type="button" class="btn line" id="made-save">保存</button></div>'
            '<p class="note">注文番号も一緒に保存されます。この端末のカートのページにも残ります</p></div>'
            f'<h2 style="font-size:17px;margin-top:28px">このあとの流れ</h2>{steps(shop)}'
            '<p class="note"><a href="/made/guide/">購入の流れをくわしく見る</a></p></section>'
            '<details id="made-last" hidden style="margin-top:24px"><summary style="font-size:13px;color:var(--ink2);cursor:pointer">この端末で前に作った注文コード</summary><output id="made-lastcode"></output></details>'
            '<p class="note" style="margin-top:28px">口コミのお願いに見返りを付けない・個人の電話番号や住所が出るページを入れない、をお願いしています。支払い・配送・返品は <a href="/kobo/shop/">お買い物について</a> に書いています。</p>'
            '</div></div>\n')
    return write(OUT / "cart" / "index.html", page(f"カート | {NAME}", desc, url, ld, body, cat, noindex=True))


def build_guide(cat):
    url = f"{URL}guide/"
    desc = "MADE IN SEADICE の購入の流れ。スマホで選んで注文コードを作り、メルカリで購入します。配送はらくらくメルカリ便。値段・まとめ買い・よくある質問。"
    faq = [
        ("会員登録はいりますか？", "SEADICE のサイトでは要りません。購入にはメルカリのアカウントを使います。"),
        ("入れた URL や文字・画像は、どこに送られますか？", "カートで「注文する」を押したときだけ、注文の中身（品・デザイン・色・文字・URL・画像）が SEADICE に届きます。刷るためだけに使い、受け取ったらサーバーからは消します。それまでは、あなたの端末の中にだけあります。"),
        ("注文コードをなくしました", "同じ端末なら、カートのページの「この端末で前に作った注文コード」に残っています。消えてしまったときは、もう一度品を選んで作り直してください。"),
        ("届くまで何日かかりますか？", "1つずつ刷るので、出品に書いた「発送までの日数」のうちに送ります。数が多いときは、専用出品に日数を書きます。"),
        ("住所や名前は SEADICE に伝わりますか？", "らくらくメルカリ便は匿名で送れるので、住所や名前は私たちに伝わりません。"),
        ("届いた物がおかしいときは？", "取引メッセージで知らせてください。刷り損じや、NFC・QR が開かないときは作り直して送ります。"),
        ("注文したあとで文字を直せますか？", "刷る前なら直せます。取引メッセージで、新しい注文コードを貼ってください。"),
        ("メルカリで見つけた出品を、そのまま買えますか？", "買えません。メルカリの出品は見本です。注文はこのサイトのカートで注文番号を作り、その番号の名前の専用出品を購入してください。注文番号のない購入は、お作りできないのでキャンセルします。"),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "inLanguage": "ja", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        crumbs((NAME, URL), ("購入の流れ", url))]}
    words = [("購入手続き", "メルカリで出品を買うこと。支払いはメルカリで済みます"),
             ("取引メッセージ", "購入したあと、出品者とだけやりとりできる場所。ここに注文コードを貼ります"),
             ("専用出品", "あなたの注文に合わせて作る出品。商品の名前を注文番号にするので、ほかの人がまちがえて買いません"),
             ("らくらくメルカリ便", "メルカリの匿名配送。MADE IN SEADICE はネコポス（厚さ3cmまで）で送ります")]
    body = ('<div class="wrap"><p class="crumb"><a href="/made/">MADE IN SEADICE</a> / 購入の流れ</p>'
            '<div class="page" style="max-width:none;padding-bottom:0"><p class="eyebrow">How to order</p><h1>購入の流れ</h1>'
            '<p class="lead">スマホで選んで注文コードを作り、メルカリで買います。支払いと配送はメルカリなので、SEADICE はお金も住所も預かりません。</p>'
            f'<div style="margin-top:24px">{FLOW_HTML}</div></div>'
            '<div class="page">'
            f'<h2>買い方（1つでも、まとめてでも同じ）</h2>{steps("メルカリの SEADICE の出品")}'
            '<h2>値段とまとめ買い</h2><p class="lead">品のページの値段は、税込・送料込です。メルカリの手数料も入っているので、表示のほかにかかるお金はありません。5個以上まとめて買うと、合計金額から200円引きます。</p>'
            f'<div style="margin-top:14px">{TIERS}</div><p class="note">たくさんのときは、ネコポスに入らないことがあります。そのときも送料は私たちが持ちます。</p>'
            '<h2>メルカリの言葉</h2><dl class="words">' + "".join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a, b in words) + '</dl>'
            '<h2>よくある質問</h2><div class="faq">' + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq) + '</div>'
            '<div class="cta"><a class="btn" href="/made/#catalog">カタログを見る</a></div></div></div>\n')
    return write(OUT / "guide" / "index.html", page(f"購入の流れ | {NAME}", desc, url, ld, body, cat))


def main():
    cat = json.loads(CAT.read_text())
    made = [build_index(cat), build_cart(cat), build_guide(cat)] + [build_item(it) for it in cat]
    print(f"built {len(made)} pages ({len(cat)} items) -> {OUT}")


if __name__ == "__main__":
    main()
