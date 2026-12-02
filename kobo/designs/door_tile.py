#!/usr/bin/env python3
"""玄関の確認タグ（NFCシール入り・3色）。~/.venv-kobo/bin/python kobo/designs/door_tile.py

玄関のドアや壁に両面テープで貼る四角いタイル。出かける前にかざすと「鍵・財布・火の元」などの
確認メッセージや、ショートカット（外出の記録・照明オフなど）が動く。
部品: base（白）/ lines・dots（マーク・黒と青）/ mark（かざす印・シアン）
印刷: 表を上に。途中で止めない。刷り上がったら裏のくぼみにシールを貼り、その上から両面テープで貼る。
"""
from common import CrossSection, Manifold, SEG, draw, export, logo, nfc_pocket, preview, rounded_rect, tap_icon

W = 60.0
H = 4.0
R = 8.0
TAG_D = 25.0
POCKET_BOTTOM, POCKET_TOP = 0.0, 0.6   # 0 = 裏に開いたくぼみ（一時停止なし）。1.0, 2.0 で中に閉じこめる
LOGO_W, ICON_W, INLAY = 16.0, 14.0, 0.6
LOGO_Y, TAG_Y = 16.0, -8.0   # マークは上、シールと印は下


def build():
    body = rounded_rect(W, W, R).extrude(H)
    l, d = logo(LOGO_W)
    lines = l.extrude(INLAY).translate((0, LOGO_Y, H - INLAY))
    dots = d.extrude(INLAY).translate((0, LOGO_Y, H - INLAY))
    mark = tap_icon(ICON_W).extrude(INLAY).translate((0, TAG_Y, H - INLAY))
    base = body - nfc_pocket(TAG_D, POCKET_BOTTOM, POCKET_TOP).translate((0, TAG_Y, 0)) - lines - dots - mark
    return {"base": base, "lines": lines, "dots": dots, "mark": mark}


if __name__ == "__main__":
    meshes = export("door-tile", build())
    pr = (TAG_D + 1.0) / 2
    ring = CrossSection.circle(pr, 96) - CrossSection.circle(pr - 0.6, 96)
    l, d = logo(LOGO_W)
    o = (0, LOGO_Y)
    draw("door-tile", [(rounded_rect(W, W, R), "base"), (ring.translate((0, TAG_Y)), "#00a090"), (l.translate(o), "lines"), (d.translate(o), "dots"),
                       (tap_icon(ICON_W).translate((0, TAG_Y)), "dots")], f"上から（緑の輪の下にNFC） {W:.0f}×{W:.0f}×{H:.0f}mm")
    if POCKET_BOTTOM > 0:
        print(f"一時停止: 高さ {POCKET_TOP:.1f}mm（{round(POCKET_TOP / 0.2)}層目）を印刷し終えたところ")
    else:
        print(f"一時停止なし: 刷り上がったら裏のくぼみ（深さ{POCKET_TOP:.1f}mm）にシールを貼る")
