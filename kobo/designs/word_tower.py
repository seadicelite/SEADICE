#!/usr/bin/env python3
"""SEADICE の縦型サイン（白＋黒）。~/.venv-kobo/bin/python kobo/designs/word_tower.py

細長い板の表に、上からマーク → S・E・A・D・I・C・E を縦に並べて浮き出させ、台の溝に差しこんで立てる。
部品: board（白い板）/ ink（黒の文字とマーク・板の上に乗る）/ stand（台・別に刷る）
印刷: 板は表を上に寝かせて刷る（立てて刷るより折れにくく速い）。ink は上の6層だけなので AMS lite で一時停止なし。
      board と ink は「1つの物の部品」、stand は別の物として読み込む。溝がきつければ SLOT_CLEAR=0.3。
"""
from common import Manifold, draw, export, mark_parts, preview, rounded_rect
from word_art import svg_letters

LETTER_SRC_W = 110.0   # 文字を切り出すときのワードマークの幅（文字の高さ ≒ 14mm）
GAP = 3.0              # 文字と文字のすき間
MARK = 22.0            # マークの一辺
MARK_GAP = 7.0         # マークと S のすき間
PAD = 5.0              # 板の上下のふち
SINK = 10.0            # 台の溝に入る長さ（板の下のふちを伸ばす）
W, T, R = 30.0, 4.0, 4.0    # 板の幅・厚さ・角の丸み
EMBOSS = 1.2           # 浮き出しの高さ（0.2mm × 6層）
STAND_W, STAND_D, STAND_H, STAND_R = 56.0, 40.0, 14.0, 6.0   # 台
SLOT_CLEAR = 0.2       # 溝の片側のすき間


def layout():
    """板の表（x=横・y=高さ）に置く断面の一覧と、板の長さを返す。y=0 が板の下の端（溝に入る側）。"""
    letters = svg_letters(LETTER_SRC_W)
    items, y = [], SINK + PAD
    for c in reversed(letters):          # 下の E から積む
        x0, y0, x1, y1 = c.bounds()
        items.append(c.translate((-(x0 + x1) / 2, y - y0)))
        y += (y1 - y0) + GAP
    y += MARK_GAP - GAP
    _, upper, lower = mark_parts(MARK)
    items += [upper.translate((0, y + MARK / 2)), lower.translate((0, y + MARK / 2))]
    return items, y + MARK + PAD


def build():
    items, length = layout()
    board2d = rounded_rect(W, length, R).translate((0, length / 2))
    board = board2d.extrude(T)
    ink = None
    for c in items:
        e = c.extrude(EMBOSS).translate((0, 0, T))
        ink = e if ink is None else ink + e
    # 台: 上から溝（板の厚さ×幅、深さ SINK）。少し後ろへ傾けず、まっすぐ立てる
    sw, st = W + 2 * SLOT_CLEAR, T + 2 * SLOT_CLEAR
    stand = rounded_rect(STAND_W, STAND_D, STAND_R).extrude(STAND_H)
    stand = stand - Manifold.cube((sw, st, SINK + 1), center=True).translate((0, 0, STAND_H - SINK / 2 + 0.5))
    stand = stand.translate((W / 2 + STAND_W / 2 + 10, length / 2, 0))   # 板の横に並べて書き出す
    return {"board": board, "ink": ink, "stand": stand}, (board2d, items, length)


if __name__ == "__main__":
    parts, (board2d, items, length) = build()
    meshes = export("word-tower", parts)
    preview("word-tower", meshes, elev=55, azim=-80, colors={"board": "#f2f2f2", "ink": "#0B1220", "stand": "#f2f2f2"})
    draw("word-tower-front", [(board2d, "#f2f2f2")] + [(c, "#0B1220") for c in items],
         f"表 板{W:.0f} × {length:.0f}mm（下の{SINK:.0f}mm は台の溝に入る・立てた高さ{length - SINK + STAND_H:.0f}mm）")
