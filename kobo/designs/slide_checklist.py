#!/usr/bin/env python3
"""スライドで隠すチェックリスト（名刺の紙を差しこむ・財布に入る）。3つの部品を組む。
~/.venv-kobo/bin/python kobo/designs/slide_checklist.py [項目1 項目2 ...]（最大4つ。紙のPDFに刷る言葉。省くと書きこみ用の枠だけ）

表: 4本の細長い窓から紙の項目が見える。窓の青いシャッターを左へずらすと項目が隠れて「済み」（シャッターに ✓）。
部品:
  frame    枠（白）。表を下にして刷る。窓の裏に、窓より片側 LIP 広い溝
  shutter  シャッター4本（青＋✓の黒）。つばを下にして刷る。つばが窓のふちに掛かるので表へ抜けない
  back     裏ぶた（白）。紙といっしょに左の口から差しこむ。シャッターを後ろから押さえる（裏へ落ちない）
組み方: 枠を表を下にして置く → シャッターを ✓ を下にして溝へ（右に寄せる） → 紙を項目を下にして重ねる → 裏ぶたを左から差しこむ。
裏ぶたの長い辺はななめ（あり溝）で、枠のななめのふちの下にすべりこむ。きつければ BACK_CLEAR を 0.4 に。
紙: out/slide-checklist-paper.pdf を A4 に等倍で刷って切る（10枚）。市販の名刺用紙でもよい。
"""
import sys

from manifold3d import FillRule

from common import OUT, CrossSection, Manifold, draw, export, rounded_rect

PAPER_W, PAPER_H = 91.0, 55.0   # 名刺
PAPER_CLEAR = 0.5
N_ROWS = 4
ROW_SPAN = 51.0                 # 窓が並ぶ高さ
WIN_W = 9.0                     # 窓の幅（紙が見える高さ）
WIN_X = 43.0                    # 窓は x = -WIN_X〜+WIN_X
LIP = 1.2                       # 窓のふち（シャッターのつばが掛かる幅・片側）
F = 1.0                         # 表の板の厚さ（5層）
M = 1.0                         # シャッターのつばが動く層の厚さ（5層）
GAP = 0.4                       # 紙の入る高さ
BP = 0.8                        # 裏ぶたの厚さ（4層）
DOVE = 0.8                      # 裏ぶたのななめ（45°）の出っぱり
WALL = 1.4                      # 外のふち（いちばん細い所）
SHUT_CLEAR = 0.3                # シャッターのすき間（片側）
BACK_CLEAR = 0.3                # 裏ぶたのすき間
TEXT_H = 5.6                    # 紙に刷る文字の高さ
INLAY = 0.4

TOP = BP + GAP + M + F          # 全体の厚さ
PY = PAPER_H / 2 + PAPER_CLEAR  # 紙の入る所の半分の高さ（裏ぶたのいちばん細い所）
PX = PAPER_W / 2 + PAPER_CLEAR
W, H, R = 2 * (PX + WALL + 0.2), 2 * (PY + DOVE + WALL), 3.0
CH_W = WIN_W + 2 * LIP          # 溝の幅
CH_X = WIN_X + SHUT_CLEAR       # 溝は窓より少し長い
SHUT_L = WIN_X - SHUT_CLEAR / 2 # シャッターの長さ（窓の半分）


def rows():
    pitch = ROW_SPAN / N_ROWS
    return [ROW_SPAN / 2 - pitch * (i + 0.5) for i in range(N_ROWS)]


def check_cs(w):
    """✓ の印。幅 w、中心は原点。"""
    pts = [(-0.5, 0.05), (-0.32, 0.22), (-0.12, 0.02), (0.36, 0.5), (0.52, 0.33), (-0.12, -0.32)]
    cs = CrossSection([[(x * w, y * w) for x, y in pts]], FillRule.EvenOdd)
    x0, y0, x1, y1 = cs.bounds()
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))


def along_x(prof, x0, x1):
    """断面 prof（y, z）を x0〜x1 にのばした立体。"""
    return prof.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))


def dovetail(y_wide, y_narrow, z_narrow, z_wide):
    """z_narrow で ±y_narrow、z_wide で ±y_wide になる台形の断面（y, z）。"""
    return CrossSection([[(-y_narrow, z_narrow), (y_narrow, z_narrow), (y_wide, z_wide), (-y_wide, z_wide)]], FillRule.EvenOdd)


def frame():
    """表を上（z=TOP）にした向き。裏（z=0）に裏ぶたと紙。"""
    outline = rounded_rect(W, H, R)
    body = outline.extrude(TOP)
    # 裏ぶたと紙の入る所（左の口が開いている）: z 0〜BP はあり溝（z=0 で細く、BP で太い）、BP〜BP+GAP はまっすぐ
    pocket = along_x(dovetail(PY + DOVE, PY, 0, BP), -W, PX) + along_x(CrossSection.square((2 * (PY + DOVE), GAP)).translate((-(PY + DOVE), BP)), -W, PX)
    pocket = pocket + along_x(dovetail(PY, PY, -1, 0), -W, PX)   # 裏の面より外も抜く
    body = body - pocket
    for y in rows():
        body = body - Manifold.cube((2 * CH_X, CH_W, M)).translate((-CH_X, y - CH_W / 2, BP + GAP))
        body = body - Manifold.cube((2 * WIN_X, WIN_W, F + 1)).translate((-WIN_X, y - WIN_W / 2, BP + GAP + M))
    return body


def shutter():
    """シャッター1本。つば（z 0〜M-0.2）が下、出っぱり（窓に入る）が上。✓ は上の面。原点はつばの左下の真ん中。"""
    fl = M - 0.2
    flange = Manifold.cube((SHUT_L, CH_W - 2 * SHUT_CLEAR, fl)).translate((0, -(CH_W / 2 - SHUT_CLEAR), 0))
    ridge = Manifold.cube((SHUT_L, WIN_W - 2 * SHUT_CLEAR, F)).translate((0, -(WIN_W / 2 - SHUT_CLEAR), fl))
    body = flange + ridge
    top = fl + F
    for dx in (SHUT_L - 7.0, SHUT_L - 4.5):   # 指がかりの溝（右の端）
        body = body - Manifold.cube((0.8, WIN_W, 0.4)).translate((dx, -WIN_W / 2, top - 0.4))
    ink = check_cs(5.0).translate((5.5, 0)).extrude(INLAY).translate((0, 0, top - INLAY))
    return body - ink, ink


def back():
    """裏ぶた。太い面（紙の側）を下にして刷る。左の端は枠の外と同じ位置。"""
    x0, x1 = -W / 2, PX - BACK_CLEAR
    plate = along_x(dovetail(PY + DOVE - BACK_CLEAR, PY - BACK_CLEAR, BP, 0), x0, x1)
    for gx in (x0 + 3.0, x0 + 5.0, x0 + 7.0):   # 指がかり（左の端・外側の面）
        plate = plate - Manifold.cube((0.8, 20.0, 0.3)).translate((gx, -10.0, BP - 0.3))
    return plate


def build():
    fr = frame().rotate((180, 0, 0)).translate((0, 0, TOP))   # 表を下に
    bodies, inks = [], []
    for i in range(N_ROWS):   # 4本を並べて1つの部品に
        b, k = shutter()
        off = (-SHUT_L / 2, (i - (N_ROWS - 1) / 2) * (CH_W + 2.0), 0)
        bodies.append(b.translate(off))
        inks.append(k.translate(off))
    sb, sk = bodies[0], inks[0]
    for b, k in zip(bodies[1:], inks[1:]):
        sb, sk = sb + b, sk + k
    bk = back()
    return {"frame": {"base": fr}, "shutters": {"dots": sb, "lines": sk}, "back": {"base": bk}}


def paper_pdf(items):
    """A4 に名刺10枚。窓に見える帯の左半分に項目（なければ書きこみ用の枠）。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.font_manager import FontProperties, findfont
    from matplotlib.patches import PathPatch
    from matplotlib.textpath import TextPath
    from matplotlib.transforms import Affine2D
    prop = FontProperties(fname=findfont(FontProperties(family="Hiragino Sans", weight="heavy")))
    mm = 1 / 25.4
    fig = plt.figure(figsize=(210 * mm, 297 * mm))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 210)
    ax.set_ylim(0, 297)
    ax.axis("off")
    ox, oy = (210 - 2 * PAPER_W) / 2, (297 - 5 * PAPER_H) / 2
    for c in range(2):
        for r in range(5):
            cx, cy = ox + PAPER_W * (c + 0.5), oy + PAPER_H * (r + 0.5)
            ax.add_patch(plt.Rectangle((cx - PAPER_W / 2, cy - PAPER_H / 2), PAPER_W, PAPER_H, fill=False, ec="#bbbbbb", lw=0.3))
            for i, y in enumerate(rows()):
                ax.add_patch(plt.Rectangle((cx - WIN_X + 1, cy + y - WIN_W / 2), WIN_X - 2, WIN_W, fill=False, ec="#e2e2e2", lw=0.4))
                if i < len(items):
                    tp = TextPath((0, 0), items[i], size=TEXT_H / 0.88, prop=prop)
                    b = tp.get_extents()
                    k = min(1.0, (WIN_X - 5.0) / max(b.width, 0.01))   # 長い言葉は横を詰める
                    tr = Affine2D().translate(-b.x0, -(b.y0 + b.y1) / 2).scale(k, 1).translate(cx - WIN_X + 2.5, cy + y)
                    ax.add_patch(PathPatch(tr.transform_path(tp), fc="#1a1a1a", lw=0))
    with PdfPages(OUT / "slide-checklist-paper.pdf") as pdf:
        pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    items = sys.argv[1:]
    assert len(items) <= N_ROWS, f"項目は{N_ROWS}つまで"
    for name, parts in build().items():
        export(f"slide-checklist-{name}", parts)
    paper_pdf(items)
    win = [rounded_rect(2 * WIN_X, WIN_W, 0.01).translate((0, y)) for y in rows()]
    sx = WIN_X - SHUT_L
    shut = [rounded_rect(SHUT_L, WIN_W - 2 * SHUT_CLEAR, 0.01).translate((sx + SHUT_L / 2, y)) for y in rows()]
    ink = [check_cs(5.0).translate((sx + 5.5, y)) for y in rows()]
    draw("slide-checklist", [(rounded_rect(W, H, R), "base")] + [(s, "#fffbe8") for s in win] + [(s, "dots") for s in shut] + [(k, "lines") for k in ink],
         f"表 {W:.1f}×{H:.1f}×{TOP:.1f}mm・黄色=紙が見える所")
    print("枠は表を下・シャッターはつばを下・裏ぶたは太い面を下。一時停止なし・サポートなし")
    print("紙: out/slide-checklist-paper.pdf を A4・等倍（100%）で刷って切る")
