#!/usr/bin/env python3
"""2つに分かれるマークの置物（ペーパーウェイト）。python3 kobo/designs/mark_block.py

マークの上の部品（黒）と下の部品（青）を、それぞれ厚いブロックとして別々に刷る。
白い台には S の形の壁が立っていて、2つをはめるとロゴの形になる。外すと S の壁が見える。
部品: base（白い台）/ upper（黒）/ lower（青）。どれも1色で、AMS も一時停止も要らない。
3つを別々の物として読み込む（「1つの物の部品」にはしない）。
"""
from common import draw, export, mark_parts, preview

SIZE = 60.0     # 一辺
BLOCK = 14.0    # ブロックの厚さ
BASE = 2.0      # 台の厚さ
RIB = 5.0       # S の壁の高さ（台の上）
CLEAR = 0.25    # 片側のすき間（きつければ 0.3）


def build():
    tile, upper, lower = mark_parts(SIZE)
    rib = (tile - upper.offset(CLEAR) - lower.offset(CLEAR))
    base = tile.extrude(BASE) + rib.extrude(RIB).translate((0, 0, BASE))
    up = upper.extrude(BLOCK).translate((0, 0, BASE))
    lo = lower.extrude(BLOCK).translate((0, 0, BASE))
    return {"base": base, "upper": up, "lower": lo}, (tile, upper, lower, rib)


if __name__ == "__main__":
    parts, (tile, upper, lower, rib) = build()
    meshes = export("mark-block", parts)
    preview("mark-block-3d", meshes, elev=40, azim=-65, colors={"base": "#f2f2f2", "upper": "#1c2333", "lower": "#2F7BFF"})
    preview("mark-block-open", {"base": meshes["base"]}, elev=40, azim=-65)
    draw("mark-block", [(tile, "#f2f2f2"), (upper, "#1c2333"), (lower, "#2F7BFF")],
         f"上から {SIZE:.0f}mm角・高さ{BASE + BLOCK:.0f}mm（S の壁は{RIB:.0f}mm）")
