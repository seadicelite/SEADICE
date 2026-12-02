#!/usr/bin/env python3
"""SEADICE のマークのバッジ（3色＋ピンの金具）。python3 kobo/designs/badge.py

部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
裏の浅い溝に、市販のブローチピン（長さ20mm前後）を接着剤で貼る。かばん・帽子・名札用。
色は上面に埋め込み。一時停止は要らない。裏の溝は幅が狭いので支えなしで刷れる。
"""
from common import CrossSection, draw, export, logo, rounded_rect

W = 32.0
R = 7.0
T = 2.4
PIN_L, PIN_W, PIN_D = 22.0, 5.0, 0.6   # 裏の溝（ピンの台座を入れる）
LOGO_W = 22.0
INLAY = 0.6


def build():
    global OUTLINE
    OUTLINE = rounded_rect(W, W, R)
    groove = rounded_rect(PIN_L, PIN_W, PIN_W / 2 - 0.01).translate((0, W * 0.18)).extrude(PIN_D)
    body = OUTLINE.extrude(T) - groove
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, T - INLAY))
    return {"base": body - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("badge", build())
    l, d = logo(LOGO_W)
    draw("badge", [(OUTLINE, "base"), (l, "lines"), (d, "dots")], f"上から {W:.0f}mm角・厚さ{T}mm（裏にピン）")
