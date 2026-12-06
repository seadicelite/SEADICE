#!/usr/bin/env python3
"""MADE IN SEADICE のメルカリ出品の素材（画像2枚＋出品文）を品ごとにデスクトップへ作る。

  python3 -m http.server 8931 --directory p &   （先にサイトを手元で開いておく）
  python3 scripts/made_mercari.py

- 画像は made.js の完成図（見本＝SEADICE のロゴ）。1枚目は見本、2枚目はデザイン3種。1080 × 1080 の JPEG
- 画像の QR は「SAMPLE」という文字だけ（読んでも外のページが開かない）。出品文に seadice.win やサイトの名前は書かない（メルカリの外部サイトへの誘導にならないように）
- 出品が売れたら同じ文で再出品する（URL は変わってよい。サイトはプロフィールの URL だけを使う）
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path.home() / "Desktop/MADE-mercari"
CAT = json.loads((ROOT / "made/catalog.json").read_text())
FONT = "-apple-system,'Hiragino Sans',sans-serif"

CARD = """<html><body style="margin:0;width:1080px;height:1080px;background:#ECEDEF;font-family:{font};display:flex;flex-direction:column;align-items:center;justify-content:center">
<div style="width:{w}px;height:{h}px;display:flex;gap:30px;align-items:center;justify-content:center">{art}</div>
<div style="position:absolute;left:64px;top:56px;font-weight:800;font-size:44px;color:#0B0B12">{title}</div>
<div style="position:absolute;left:64px;top:120px;font-size:28px;color:#4A4F5C">{sub}</div>
<div style="position:absolute;left:64px;bottom:56px;font-size:26px;color:#4A4F5C">{foot}</div>
<style>svg{{width:100%;height:100%;filter:drop-shadow(0 18px 24px rgba(11,11,18,.18))}}</style></body></html>"""


def title(it):
    """メルカリのタイトルは40字まで。"""
    t = f"{it['name']}{'（店名入り）' if 'ロゴ' in it['name'] else '（ロゴ・店名入り）'} オーダー 3Dプリント 事業用"
    return t if len(t) <= 40 else t.replace(" 事業用", "")[:40]


def text_of(it):
    designs = "・".join(d["name"] for d in it["designs"])
    fields = "・".join(f["label"] for f in it["fields"])
    return f"""【タイトル】
{title(it)}

【値段】{it['price']}円（送料込・らくらくメルカリ便 {it.get('ship', 'ネコポス')}）
【カテゴリ】ハンドメイド ＞ インテリア・家具 ＞ その他（または近いもの）
【商品の状態】新品、未使用　【発送までの日数】4〜7日

【説明】
{it['how']}。お店の名前やロゴを入れて、1つずつ3Dプリントで作るオーダー品です。

■ 入れられるもの: {fields}
■ デザイン: {designs}（画像2枚目）
■ 色: {"・".join(it['colors'])}
■ 大きさ: {it['size']}

■ ご購入のあと
・注文コードをお持ちの方は、取引メッセージにまるごと貼ってください
・お持ちでない方は、入れたい文字・色・デザイン（URL を入れる品は開くページ）を取引メッセージで教えてください
・ロゴは画像を取引メッセージで送れないため、注文コードでお受けしています。ロゴなしでも作れます
・刷る前に、開くページを手元のスマホで確かめてから作ります

■ 2つ以上のまとめ買い
この出品に「まとめ買い希望」と中身をコメントしてください。値引きした専用出品をお作りします（2〜4個で100円・5〜9個で200円・10個以上で500円引き）

■ ご注意
・{it['note']}
・3Dプリントなので、表面に細い線が見えます。画像の色・形は見本です
・オーダー品のため、お客様のご都合での返品はお受けできません。届いた物に欠けや読み取れない不具合があれば、作り直します

#3Dプリント #オーダーメイド #ロゴ入り #店舗用品 #開業準備
"""


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1080})
        pg.goto("http://localhost:8931/made/")
        pg.wait_for_function("window.MADE_RENDER && window.qrcode")
        svg = {}   # 先に全部の完成図を作る（set_content でページが替わると MADE_RENDER が消える）
        for it in CAT:
            for k, d in enumerate(it["designs"]):
                svg[it["id"], k] = pg.evaluate("([it,v,c,d]) => window.MADE_RENDER(it,v,c,d,true)",
                                               [it, {**it["sample"], **({"url": "SAMPLE"} if it["sample"].get("url") else {})}, it["colors"][k % len(it["colors"])] if k else it["colors"][0], d["id"]])
        for it in CAT:
            r = lambda v, c, d, k=None: svg[it["id"], k]
            sv = it["sample"]
            one = svg[it["id"], 0]
            pg.set_content(CARD.format(font=FONT, w=760, h=760, art=one, title=it["name"], sub="ロゴ・店名を入れて、1つずつ作ります", foot=f"{it['size']}　見本"))
            pg.screenshot(path=OUT / f"{it['id']}-1.jpg", type="jpeg", quality=88)
            arts = "".join(f'<div style="width:300px;text-align:center">{svg[it["id"], k]}'
                           f'<div style="font-size:26px;color:#0B0B12;margin-top:14px;font-weight:700">{d["name"]}</div></div>'
                           for k, d in enumerate(it["designs"]))
            pg.set_content(CARD.format(font=FONT, w=1000, h=420, art=arts, title="デザインは3種類", sub="色: " + "・".join(it["colors"]), foot="文字・ロゴはお好みで"))
            pg.screenshot(path=OUT / f"{it['id']}-2.jpg", type="jpeg", quality=88)
            (OUT / f"{it['id']}.txt").write_text(text_of(it))
            print(it["id"])
        b.close()
    print(OUT)


if __name__ == "__main__":
    main()
