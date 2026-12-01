#!/usr/bin/env python3
"""SEADICE のマークの「貼るエンブレム」（3色）。python3 kobo/designs/sticker.py

紙のステッカーの代わりに、厚さ1.2mmの薄い板を3色で印刷し、裏に両面テープを貼って使う。
部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
PC・ノート・スマホケースなど平らな面に貼る。曲がった面には向かない。
"""
from common import draw, export, logo, rounded_rect

W = 50.0       # 一辺
R = 8.0        # 角の丸み
T = 1.2        # 厚さ（0.2mm × 6層）
LOGO_W = 36.0
INLAY = 0.4    # 色の深さ（2層）


def build():
    global OUTLINE
    OUTLINE = rounded_rect(W, W, R)
    body = OUTLINE.extrude(T)
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": body - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("sticker", build())
    l, d = logo(LOGO_W)
    draw("sticker", [(OUTLINE, "base"), (l, "lines"), (d, "dots")], f"上から {W:.0f}×{W:.0f}mm・厚さ{T}mm（裏に両面テープ）")
