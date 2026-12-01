#!/usr/bin/env python3
"""SEADICE のサイコロ。~/.venv-kobo/bin/python kobo/designs/dice.py

名前どおりのサイコロ。1の目が SEADICE のマーク（日本のサイコロの1が赤く大きいのと同じ考え）。
部品: base（白）/ lines（マークの上・黒）/ dots（マークの下・青）
1の目を上にして印刷する。色はマークの一番上の3層だけなので色替えは数回で、捨てる樹脂が少ない。
2〜6の目は丸いくぼみ（本体と同じ色）。向かい合う目の合計は7。サポート不要。
"""
from common import Manifold, draw, export, logo, preview

S = 20.0       # 一辺（mm）
R = 2.6        # 角の丸み
PIP_R = 1.7    # くぼみの球の半径
PIP_D = 0.9    # くぼみの深さ
OFF = 5.2      # 目の中心からのずれ
LOGO_W = 14.0  # 1の目のマークの幅
INLAY = 0.6    # マークの深さ（3層）

PIPS = {
    2: [(-1, 1), (1, -1)],
    3: [(-1, 1), (0, 0), (1, -1)],
    4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
    5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)],
    6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)],
}
# 目 → 面の向き（外向きの軸）と、その面の上の2軸
FACE = {6: (2, -1), 2: (0, 1), 5: (0, -1), 3: (1, 1), 4: (1, -1)}


def body():
    h = S / 2 - R
    balls = [Manifold.sphere(R, 48).translate((x, y, z)) for x in (-h, h) for y in (-h, h) for z in (-h, h)]
    return Manifold.batch_hull(balls).translate((0, 0, S / 2))


def pips():
    out = []
    for n, (axis, sign) in FACE.items():
        u, v = [a for a in range(3) if a != axis]
        for a, b in PIPS[n]:
            c = [0.0, 0.0, 0.0]
            c[axis] = sign * (S / 2 + PIP_R - PIP_D)
            c[u], c[v] = a * OFF, b * OFF
            c[2] += S / 2
            out.append(Manifold.sphere(PIP_R, 32).translate(tuple(c)))
    return Manifold.batch_boolean(out, __import__("manifold3d").OpType.Add)


def build():
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, S - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, S - INLAY))
    base = body() - pips() - lines - dots
    return {"base": base, "lines": lines, "dots": dots}


if __name__ == "__main__":
    meshes = export("dice", build())
    preview("dice", meshes)
    l, d = logo(LOGO_W)
    from common import CrossSection, rounded_rect
    draw("dice-top", [(rounded_rect(S, S, R), "base"), (l, "lines"), (d, "dots")], f"1の目（上から）{S:.0f}mm角")
