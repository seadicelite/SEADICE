#!/usr/bin/env python3
"""分散学習Box 用のカード（名刺サイズ 91 × 55mm）。~/.venv-kobo/bin/python kobo/designs/spacing_cards.py

out/spacing-cards.pdf に A4 で2ページ書き出す（1ページ目＝表、2ページ目＝裏。10枚ぶん）。
家のプリンターで両面印刷し、角の印に沿って切る。学生には無料で配る印刷データ。

表: 問いを書く面。左上に箱の部屋と同じ丸を4つ（今いる部屋を塗る）。
裏: 答えを書く面。上に復習した日を書く小さな枠を4つ。
印を上に置くのは、箱に立てると下25mmが壁に隠れるため。
文字は入れない（言語を選ばず、書く場所を広く取る）。右上にマークを小さく。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, PathPatch, Rectangle
from matplotlib.path import Path as P

from common import OUT, logo

A4 = (210.0, 297.0)
CARD = (91.0, 55.0)
COLS, ROWS = 2, 5
INK = "#9aa3ad"      # 薄いグレー（書いた字のじゃまをしない）
CYAN = "#2F7BFF"     # マークの下の青（2026-12-01〜）
MM = 1 / 25.4


def origin(c, r, back):
    """カードの左下（mm）。裏は左右が入れ替わる（両面印刷で表と重なるように）。"""
    mx = (A4[0] - COLS * CARD[0]) / 2
    my = (A4[1] - ROWS * CARD[1]) / 2
    col = COLS - 1 - c if back else c
    return mx + col * CARD[0], my + r * CARD[1]


def mark(ax, x, y, w):
    lines, dots = logo(w)
    for cs, col in ((lines, INK), (dots, CYAN)):
        polys = cs.to_polygons()
        verts, codes = [], []
        for p in polys:
            verts += [(px + x, py + y) for px, py in p] + [(0, 0)]
            codes += [P.MOVETO] + [P.LINETO] * (len(p) - 1) + [P.CLOSEPOLY]
        if verts:
            ax.add_patch(PathPatch(P(verts, codes), fc=col, ec="none"))


def crop_marks(ax):
    """カードの角に短い線（切る目印）。"""
    mx = (A4[0] - COLS * CARD[0]) / 2
    my = (A4[1] - ROWS * CARD[1]) / 2
    xs = [mx + i * CARD[0] for i in range(COLS + 1)]
    ys = [my + j * CARD[1] for j in range(ROWS + 1)]
    for x in xs:
        ax.plot([x, x], [my - 6, my - 2], color=INK, lw=0.4)
        ax.plot([x, x], [ys[-1] + 2, ys[-1] + 6], color=INK, lw=0.4)
    for y in ys:
        ax.plot([mx - 6, mx - 2], [y, y], color=INK, lw=0.4)
        ax.plot([xs[-1] + 2, xs[-1] + 6], [y, y], color=INK, lw=0.4)


def front(ax, x, y):
    for i in range(4):                                  # 部屋の丸（箱の前の丸と同じ並び）
        ax.add_patch(Circle((x + 7 + i * 5.5, y + CARD[1] - 6), 1.8, fc="none", ec=CYAN, lw=0.6))
    mark(ax, x + CARD[0] - 7, y + CARD[1] - 7, 6)


def back(ax, x, y):
    for i in range(4):                                  # 復習した日の枠
        ax.add_patch(Rectangle((x + 5 + i * 20.75, y + CARD[1] - 9.5), 18, 6, fc="none", ec=INK, lw=0.5))
    ax.plot([x + 5, x + CARD[0] - 5], [y + CARD[1] - 13, y + CARD[1] - 13], color=INK, lw=0.3)


def page(pdf, back_side):
    fig = plt.figure(figsize=(A4[0] * MM, A4[1] * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.set_aspect("equal")
    ax.axis("off")
    for c in range(COLS):
        for r in range(ROWS):
            x, y = origin(c, r, back_side)
            (back if back_side else front)(ax, x, y)
    crop_marks(ax)
    pdf.savefig(fig)
    fig.savefig(OUT / ("spacing-cards-back.png" if back_side else "spacing-cards-front.png"), dpi=60)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with PdfPages(OUT / "spacing-cards.pdf") as pdf:
        page(pdf, False)
        page(pdf, True)
    print(OUT / "spacing-cards.pdf")
