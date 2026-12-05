#!/usr/bin/env python3
"""SEADICE CRAFT SHOP の注文コードを読んで、作る物と STL を作るコマンドを出す。

使い方: python3 scripts/craft_order.py 'SC1.xxxx.ABCD'
（取引メッセージに貼られた文をまるごと渡してもよい。中の SC1.… を探す。v2 はカートの複数行）
コードは /kobo/order/ の画面で作られる: SC1.<base64url(JSON)>.<確認4桁（FNV-1a の下位16bit）>
"""
import base64
import json
import re
import sys

SCRIPTS = {"qr-plate": "qr_plate.py", "review-qr": "qr_plate.py", "nfc-coaster": "nfc_coaster.py", "tap-tag": "tap_tag.py",
           "shop-sign": "word_art.py", "nfc-card": "seadice_card.py", "open-sign": "door_tile.py"}


def fnv(s):
    h = 2166136261
    for ch in s:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return f"{h % 65536:04X}"


def main():
    text = " ".join(sys.argv[1:]) or sys.stdin.read()
    m = re.search(r"SC1\.([A-Za-z0-9_-]+)\.([0-9A-F]{4})", text)
    if not m:
        sys.exit("注文コード（SC1.…）が見つかりません")
    b, chk = m.groups()
    if fnv(b) != chk:
        sys.exit(f"確認4桁が合いません（{chk} ≠ {fnv(b)}）。コピーの途中で欠けた可能性があります。取引メッセージで貼り直しをお願いしてください")
    d = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)).decode())
    items = d["items"] if d.get("v") in (2, 3) else [d]   # v1 は1品だけ。v3 は MADE IN SEADICE（d=デザイン, f=入力）
    for x in items:
        if "f" in x:
            x.setdefault("u", x["f"].get("url", ""))
    print(f"注文番号: SC-{chk} / {len(items)}行・合計{sum(x['q'] for x in items)}個")
    for n, x in enumerate(items, 1):
        print(f"\n{n}. {x['i']} / デザイン: {x.get('d', '-')} / 色: {x['c']} / {x['q']}個 / 用途: {x.get('p', '-')}")
        for k, v in (x.get("f") or {"url": x.get("u", "")}).items():
            if v and k == "logo":   # 40×40 の1ビット（made.js の logoFrom）。点の絵で見せる
                bits = base64.urlsafe_b64decode(v + "=" * (-len(v) % 4))
                print("   logo:")
                for r in range(0, 40, 2):
                    row = ""
                    for c in range(40):
                        t, u = [(bits[(i) >> 3] >> (7 - (i & 7))) & 1 for i in (r * 40 + c, (r + 1) * 40 + c)]
                        row += "█" if t and u else "▀" if t else "▄" if u else " "
                    print("   " + row)
            elif v:
                print(f"   {k}: {v}")
        if x["i"] in ("qr-plate", "review-qr") and x.get("u"):
            print(f"   作る: ~/.venv-kobo/bin/python kobo/designs/qr_plate.py '{x['u']}' order-SC-{chk}-{n}")
        else:
            nfc = "→ 刷った後、NFCタグに url を書いて裏に貼る" if x.get("u") else ""
            print(f"   作る: ~/.venv-kobo/bin/python kobo/designs/{SCRIPTS[x['i']]}（文字・デザインの差し替えは型の対応待ち）{nfc}")
    print("\n先に: 開くページを自分のスマホで開いて、本当にその店のページかを確かめる")

if __name__ == "__main__":
    main()
