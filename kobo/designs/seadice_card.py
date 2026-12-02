#!/usr/bin/env python3
"""SEADICE の名刺（超薄型・白＋黒＋青）。~/.venv-kobo/bin/python kobo/designs/seadice_card.py

横 91 × 55mm・厚さ 0.48mm。マーク（黒と青）とロゴの文字とサイトを表に埋め込む（表は平ら）。
部品: base（白）/ black（マークの上・文字）/ blue（マークの下）
印刷: 寝かせて、積層ピッチ0.08mm・中身100%。色は上の2層だけ（AMS lite で一時停止なし）。はがすときはプレートを曲げる。
      3つを「1つの物の部品」として読み込み、色を割り当てる。
- 文字は3.2mm以上・線は0.6mm以上（IJIN の名刺で、これより細い所は欠けた）
- 名前は入れない（個人の名前を足すなら LINES に1行足す）
"""
from manifold3d import CrossSection, FillRule

from common import draw, export, mark_parts, preview, rounded_rect
from word_art import svg_word

CW, CH, CR = 91.0, 55.0, 3.0     # 名刺の大きさ・角の丸み
T = 0.48                          # 厚さ（0.08mm × 6層）
INK = 0.16                        # 色の厚さ（上の2層）
MARK = 20.0                       # マークの一辺
WORD_W = 46.0                     # ロゴの文字の幅
LOCK_GAP = 5.0                    # マークと文字のすき間
LOCK_Y = 5.0                      # マーク＋文字のかたまりの高さの位置（中心から上へ）
TEXT_H = 3.4                      # 小さい文字の高さ（大文字・数字の高さ）
LINES = ["seadice.win"]          # 下に並べる行（SNS は2026-12-02 いったん外した）
FONT = "Hiragino Sans"            # W8 相当（heavy）。細い書体は欠ける


def text_cs(s, cap_h):
    """文字列を断面にする。左下が原点、大文字の高さが cap_h mm。"""
    from matplotlib.font_manager import FontProperties, findfont
    from matplotlib.textpath import TextPath
    prop = FontProperties(fname=findfont(FontProperties(family=FONT, weight="heavy")))
    ref = TextPath((0, 0), "H", size=100, prop=prop).get_extents()
    k = cap_h / ref.height
    polys = [[(x * k, y * k) for x, y in p] for p in TextPath((0, 0), s, size=100, prop=prop).to_polygons()]
    return CrossSection(polys, FillRule.EvenOdd)


def layout():
    """(黒の断面, 青の断面) を返す。名刺の中心が原点。"""
    _, upper, lower = mark_parts(MARK)
    word = svg_word(WORD_W)
    x0, y0, x1, y1 = word.bounds()
    lock_w = MARK + LOCK_GAP + (x1 - x0)                             # マーク＋文字のかたまりを横の中央に
    mx, my = -lock_w / 2 + MARK / 2, LOCK_Y
    word = word.translate((mx + MARK / 2 + LOCK_GAP - x0, my - (y0 + y1) / 2))
    black = upper.translate((mx, my)) + word
    y = -CH / 2 + 7
    for s in reversed(LINES):                                        # 下から積む・横の中央
        t = text_cs(s, TEXT_H)
        tx0, _, tx1, _ = t.bounds()
        black = black + t.translate((-(tx0 + tx1) / 2, y))
        y += TEXT_H * 2.1
    return black, lower.translate((mx, my))


def build():
    card2d = rounded_rect(CW, CH, CR)
    black, blue = layout()
    ink = lambda c: c.extrude(INK).translate((0, 0, T - INK))
    base = card2d.extrude(T) - ink(black) - ink(blue)
    return {"base": base, "black": ink(black), "blue": ink(blue)}, (card2d, black, blue)


if __name__ == "__main__":
    parts, (card2d, black, blue) = build()
    meshes = export("seadice-card", parts)
    draw("seadice-card", [(card2d, "#f2f2f2"), (black, "#0B1220"), (blue, "#2F7BFF")],
         f"表 {CW:.0f} × {CH:.0f}mm・厚さ{T}mm（色は上の{INK}mm）")
