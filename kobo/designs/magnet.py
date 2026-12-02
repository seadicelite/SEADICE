#!/usr/bin/env python3
"""SEADICE のマークの冷蔵庫マグネット（3色＋磁石）。python3 kobo/designs/magnet.py

部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
裏のくぼみに直径10×厚さ3mm のネオジム磁石を接着剤（瞬間接着剤など）で入れる。途中で止めない。
"""
from common import draw, export, logo, Manifold, rounded_rect

W = 34.0         # 一辺
R = 6.0
T = 4.8          # 厚さ
MAG_D, MAG_T = 10.0, 3.0
CLEAR = 0.3
LOGO_W = 24.0
INLAY = 0.6


def build():
    global OUTLINE
    OUTLINE = rounded_rect(W, W, R)
    r = (MAG_D + CLEAR) / 2
    global POCKET_TOP
    POCKET_TOP = MAG_T + 0.2
    pocket = Manifold.cylinder(POCKET_TOP, r, r, 96)
    body = OUTLINE.extrude(T) - pocket
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": body - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("magnet", build())
    l, d = logo(LOGO_W)
    draw("magnet", [(OUTLINE, "base"), (l, "lines"), (d, "dots")], f"上から {W:.0f}mm角・厚さ{T}mm・磁石10×3mm")
    print(f"一時停止なし: 刷り上がったら裏のくぼみ（深さ{POCKET_TOP:.1f}mm）に磁石を接着する")
