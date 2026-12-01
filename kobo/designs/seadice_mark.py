#!/usr/bin/env python3
"""SEADICE の新しいマーク（Sで割れたタイル）の試し刷りプレート。python3 kobo/designs/seadice_mark.py

2026-12-01 に決めたマーク: 角の丸い四角が、直角の S のすき間で黒と青の2つに割れる形。
元の図形は assets/logo/seadice-mark.svg と同じ（viewBox 30 30 240 240、y は下向き）。

部品: base（黒）/ blue（青）
- 台の板（BASE）の上に、上の部品（黒）と下の部品（黒→青）が浮き出る。すき間は溝になり、台の黒が見える
- 一時停止は1回: 高さ TOP（上の部品の天面）を刷り終えたらフィラメントを青に替える
- AMS lite なら一時停止なしで、blue の部品に青を割り当てるだけ
"""
from common import draw, export, mark_parts, preview

SIZE = 30.0    # 一辺の長さ（mm）
BASE = 1.2     # 台の板の厚さ
TOP = 2.4      # 上の部品（黒）の天面の高さ。ここで青に替える
HIGH = 3.4     # 下の部品（青）の天面の高さ

mark = mark_parts


def build():
    tile, upper, lower = mark(SIZE)
    groove = tile - upper - lower
    base = tile.extrude(TOP) - groove.offset(0.01).extrude(TOP).translate((0, 0, BASE))
    blue = lower.extrude(HIGH - TOP).translate((0, 0, TOP))
    return {"base": base, "blue": blue}, (tile, upper, lower)


if __name__ == "__main__":
    parts, (tile, upper, lower) = build()
    meshes = export("seadice-mark", parts)
    preview("seadice-mark-3d", meshes, elev=55, azim=-70, colors={"base": "#1c2333", "blue": "#2F7BFF"})
    draw("seadice-mark", [(tile, "#9aa3ad"), (upper, "#1c2333"), (lower, "#2F7BFF")],
         f"上から {SIZE:.0f}mm角・高さ{HIGH}mm・{TOP}mm で青に替える")
    layer = round(TOP / 0.2)
    print(f"一時停止: {TOP}mm（0.2mm 層なら {layer} 層目を刷り終えたあと）で青に替える")
