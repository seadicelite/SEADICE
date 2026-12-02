#!/usr/bin/env python3
"""SEADICE のマークのしおり（3色）。python3 kobo/designs/bookmark.py

部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
厚さ1.0mm の細い板。上の穴にひもを通す。色は上面の2層だけで、一時停止は要らない。
"""
from common import CrossSection, draw, export, logo, rounded_rect

W, H = 30.0, 120.0   # 幅・長さ
R = 4.0              # 角の丸み
T = 1.0              # 厚さ（0.2mm × 5層）
HOLE_D = 4.0         # ひもの穴
LOGO_W = 20.0
INLAY = 0.4


def build():
    global OUTLINE
    hole = CrossSection.circle(HOLE_D / 2, 64).translate((0, H / 2 - 7))
    OUTLINE = rounded_rect(W, H, R) - hole
    body = OUTLINE.extrude(T)
    lines_cs, dots_cs = (c.translate((0, H / 2 - 26)) for c in logo(LOGO_W))
    global L, D
    L, D = lines_cs, dots_cs
    lines = lines_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": body - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("bookmark", build())
    draw("bookmark", [(OUTLINE, "base"), (L, "lines"), (D, "dots")], f"上から {W:.0f}×{H:.0f}mm・厚さ{T}mm")
