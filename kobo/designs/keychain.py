#!/usr/bin/env python3
"""SEADICE のマークのキーホルダー（3色）。python3 kobo/designs/keychain.py

部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
色は上面に埋め込むので表面は平ら。一時停止は要らない（AMS lite が色を替える）。
NFC を入れたいときは TAG_D を 0 より大きくする（直径25mmのタグなら本体を45mm以上に）。
"""
from common import CrossSection, draw, export, logo, rounded_rect

W = 40.0       # 本体の幅
HGT = 40.0     # 本体の高さ（輪の部分を除く）
R = 6.0        # 角の丸み
T = 4.0        # 厚さ
RING_D = 5.0   # 金具を通す穴の直径
RING_WALL = 3.0
LOGO_W = 28.0
INLAY = 0.6


def build():
    plate = rounded_rect(W, HGT, R)
    ring_c = (0, HGT / 2 + RING_D / 2 + 1.0)
    tab = CrossSection.circle(RING_D / 2 + RING_WALL, 64).translate(ring_c)
    hole = CrossSection.circle(RING_D / 2, 64).translate(ring_c)
    global OUTLINE
    OUTLINE = plate + tab - hole
    body = OUTLINE.extrude(T)
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": body - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("keychain", build())
    l, d = logo(LOGO_W)
    draw("keychain", [(OUTLINE, "base"), (l, "lines"), (d, "dots")], f"上から {W:.0f}×{HGT:.0f}mm・厚さ{T}mm")
