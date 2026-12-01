#!/usr/bin/env python3
"""QRコードそのものを印刷するプレート（白・黒の2色）。~/.venv-kobo/bin/python kobo/designs/qr_plate.py [URL] [名前] [QRの大きさmm] [line]

部品: base（白）/ code（QRの黒い四角）。黒は上面の2層（0.4mm）だけなので、色替えは2〜4回で済む。
上を向けたまま印刷。輪に丸カンを通せばキーホルダー、なければ卓上やかばんに付ける札。
必要なもの: pip install segno
"""
import sys

import segno

from common import CrossSection, draw, export, rounded_rect

URL = sys.argv[1] if len(sys.argv) > 1 else "https://seadice.win/"
NAME = sys.argv[2] if len(sys.argv) > 2 else "qr-plate"
QR = float(sys.argv[3]) if len(sys.argv) > 3 else 36.0       # QR の黒白の部分の大きさ（mm）。1マス 1.4mm 以上あるとスマホで読みやすい
MARGIN = 5.0     # まわりの白（読み取りに必要な余白）
R = 4.0
T = 2.4
INLAY = 0.4      # 黒の深さ（2層）
LOGO = len(sys.argv) > 4 and sys.argv[4] == "line"   # 真ん中に LINE 風の吹き出しマーク（誤り訂正を H に上げる）
RING_D = 5.0
RING_WALL = 3.0


def build():
    q = segno.make(URL, error="h" if LOGO else "m", micro=False)
    rows = [list(r) for r in q.matrix]
    n = len(rows)
    m = QR / n
    sq = None
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v:
                c = CrossSection.square((m + 0.01, m + 0.01)).translate((-QR / 2 + i * m, QR / 2 - (j + 1) * m))
                sq = c if sq is None else sq + c
    if LOGO:
        # 真ん中 9マス分を白で空け、黒い角丸の四角に白い吹き出しを抜く（2色で作れる形）
        clear = rounded_rect(9 * m, 9 * m, 1.2 * m)
        mark = rounded_rect(7 * m, 7 * m, 1.6 * m)
        bubble = CrossSection.circle(1.0, 64).scale((2.6 * m, 2.0 * m)).translate((0, 0.3 * m))
        tail = CrossSection([[(0.6 * m, -2.6 * m), (1.4 * m, -1.2 * m), (0.2 * m, -1.4 * m)]])
        sq = (sq - clear) + (mark - bubble - tail)
    W = QR + 2 * MARGIN
    plate = rounded_rect(W, W, R)
    ring_c = (0, W / 2 + RING_D / 2 + 1.0)
    shape = plate + CrossSection.circle(RING_D / 2 + RING_WALL, 64).translate(ring_c) \
        - CrossSection.circle(RING_D / 2, 64).translate(ring_c)
    global LAYERS, INFO
    LAYERS = [(shape, "base"), (sq, "lines")]
    INFO = f"{URL}  {n}×{n}マス・1マス{m:.2f}mm・{W:.0f}mm角"
    code = sq.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": shape.extrude(T) - code, "code": code}


if __name__ == "__main__":
    export(NAME, build())
    draw(NAME, LAYERS, INFO)
