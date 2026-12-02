#!/usr/bin/env python3
"""かざすタグ（NFCシール入り・2色）。~/.venv-kobo/bin/python kobo/designs/tap_tag.py

鍵・かばん・ペットの首輪に付ける丸いタグ。拾った人がスマホをかざすと、
持ち主が書いたメッセージ（/kobo/m/ のページ、文字はURLの#以降でサーバーに送らない）が出る。
部品: base（土台）/ mark（表の「かざす」印）
印刷: 平らに。途中で止めない。刷り上がったら裏のくぼみにシールを貼る（上から透明テープで保護）。輪に丸カンを通す。
"""
from common import CrossSection, Manifold, SEG, draw, export, nfc_pocket, preview, rounded_rect, tap_icon

SHAPE = "round"   # "square"（四角いプレート・輪なし）か "round"（丸いキーホルダー）
SQ, SQ_R = 34.0, 5.0  # 四角の一辺・角の丸み
D = 33.0          # 丸の直径（25mmシール＋縁3.5mm）
H = 3.2           # 厚さ（0.2mm × 16層）
CHAMFER = 0.6
TAG_D = 25.0
POCKET_BOTTOM, POCKET_TOP = 0.0, 0.6   # 0 = 裏に開いたくぼみ（一時停止なし・刷った後に貼る）。中に閉じこめるなら元の 1.0, 1.8 で一時停止
LOOP_OUT, LOOP_IN = 5.0, 2.4   # つまみの輪（外の半径・穴の半径）
ICON_W, INLAY = 15.0, 0.6


def build():
    if SHAPE == "square":
        plate = rounded_rect(SQ, SQ, SQ_R).extrude(H - CHAMFER) + Manifold.extrude(rounded_rect(SQ, SQ, SQ_R), CHAMFER, scale_top=((SQ - 2 * CHAMFER) / SQ, (SQ - 2 * CHAMFER) / SQ)).translate((0, 0, H - CHAMFER))
        mark = tap_icon(ICON_W).extrude(INLAY).translate((0, 0, H - INLAY))
        return {"base": plate - nfc_pocket(TAG_D, POCKET_BOTTOM, POCKET_TOP) - mark, "mark": mark}
    r = D / 2
    disc = Manifold.cylinder(H - CHAMFER, r, r, SEG) + Manifold.cylinder(CHAMFER, r, r - CHAMFER, SEG).translate((0, 0, H - CHAMFER))
    cy = r + LOOP_IN + 0.4
    loop = Manifold.cylinder(H, LOOP_OUT, LOOP_OUT, SEG).translate((0, cy, 0)) + Manifold.cube((LOOP_OUT * 2, cy, H)).translate((-LOOP_OUT, 0, 0))
    hole = Manifold.cylinder(H + 2, LOOP_IN, LOOP_IN, SEG).translate((0, cy, -1))
    mark = tap_icon(ICON_W).extrude(INLAY).translate((0, -0.5, H - INLAY))
    base = (disc + loop) - hole - nfc_pocket(TAG_D, POCKET_BOTTOM, POCKET_TOP) - mark
    return {"base": base, "mark": mark}


if __name__ == "__main__":
    meshes = export("tap-tag", build())
    pr = (TAG_D + 1.0) / 2
    ring = CrossSection.circle(pr, 96) - CrossSection.circle(pr - 0.6, 96)
    if SHAPE == "square":
        draw("tap-tag", [(rounded_rect(SQ, SQ, SQ_R), "base"), (ring, "#00a090"), (tap_icon(ICON_W), "dots")], f"上から（緑の輪の下にNFC） {SQ:.0f}×{SQ:.0f}×{H}mm")
        raise SystemExit
    cy = D / 2 + LOOP_IN + 0.4
    out = (CrossSection.circle(D / 2, SEG) + CrossSection.circle(LOOP_OUT, SEG).translate((0, cy)) + CrossSection.square((LOOP_OUT * 2, cy)).translate((-LOOP_OUT, 0))) - CrossSection.circle(LOOP_IN, SEG).translate((0, cy))
    draw("tap-tag", [(out, "base"), (ring, "#00a090"), (tap_icon(ICON_W).translate((0, -0.5)), "dots")], f"上から（緑の輪の下にNFC） 直径{D:.0f}mm")
    if POCKET_BOTTOM > 0:
        print(f"一時停止: 高さ {POCKET_TOP:.1f}mm（{round(POCKET_TOP / 0.2)}層目）を印刷し終えたところ")
    else:
        print(f"一時停止なし: 刷り上がったら裏のくぼみ（深さ{POCKET_TOP:.1f}mm）にシールを貼る")
