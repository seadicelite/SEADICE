#!/usr/bin/env python3
"""伏せトレイ（NFCシール入り・2色）。~/.venv-kobo/bin/python kobo/designs/face_down_tray.py

スマホを画面を下にして置くと、上の端のシールに iPhone の上部（NFCの読み取り部）が重なり、
ショートカットの「NFC」オートメーション（集中モードをオン・タイマーなど）が動く。
部品: base（土台）/ mark（置く向きの「かざす」印・上の端の縁に埋め込み）
印刷: 底を下に。途中で止めない。刷り上がったら裏のくぼみにシールを貼る。サポート不要。
"""
from common import CrossSection, Manifold, SEG, draw, export, nfc_pocket, preview, rounded_rect, tap_icon

IN_W, IN_L = 84.0, 172.0  # 内側（Pro Max ＋ケースまで入る）
WALL = 2.4                # 縁の厚さ
FLOOR = 2.0               # 床の厚さ（シールの上は0.6mm）
RIM = 6.0                 # 縁の高さ（床から）
R = 10.0                  # 角の丸み
TAG_D = 25.0              # NFCシールの直径
TAG_FROM_END = 26.0       # 内側の上の端からシールの中心まで（iPhone の読み取り部は上の端の近く）
POCKET_BOTTOM, POCKET_TOP = 0.0, 0.6   # 0 = 裏に開いたくぼみ（一時停止なし・刷った後に貼る）。中に閉じこめるなら元の 0.8, 1.4 で一時停止
ICON_W, INLAY = 14.0, 0.6
FINGER_W = 30.0           # 持ち上げるための指の切り欠き（下の端）


def build():
    ow, ol = IN_W + 2 * WALL, IN_L + 2 * WALL
    h = FLOOR + RIM
    body = rounded_rect(ow, ol, R).extrude(h) - rounded_rect(IN_W, IN_L, R - WALL).extrude(h).translate((0, 0, FLOOR))
    finger = Manifold.cylinder(h, FINGER_W / 2, FINGER_W / 2, SEG).scale((1, 0.6, 1)).translate((0, -ol / 2, FLOOR + 1.5))
    ty = IN_L / 2 - TAG_FROM_END
    pocket = nfc_pocket(TAG_D, POCKET_BOTTOM, POCKET_TOP).translate((0, ty, 0))
    # 印は床の上面、シールの真上に（置く位置の目印）
    mark = tap_icon(ICON_W).extrude(INLAY).translate((0, ty, FLOOR - INLAY))
    return {"base": body - finger - pocket - mark, "mark": mark}


if __name__ == "__main__":
    parts = build()
    meshes = export("face-down-tray", parts)
    pr = (TAG_D + 1.0) / 2
    ring = CrossSection.circle(pr, 96) - CrossSection.circle(pr - 0.6, 96)
    ty = IN_L / 2 - TAG_FROM_END
    ow, ol = IN_W + 2 * WALL, IN_L + 2 * WALL
    draw("face-down-tray", [(rounded_rect(ow, ol, R), "base"), (rounded_rect(IN_W, IN_L, R - WALL), "#e4e4e4"),
                            (ring.translate((0, ty)), "#00a090"), (tap_icon(ICON_W).translate((0, ty)), "dots")],
         f"上から（緑の輪の下にNFC） {ow:.0f}×{ol:.0f}×{FLOOR + RIM:.0f}mm")
    if POCKET_BOTTOM > 0:
        print(f"一時停止: 高さ {POCKET_TOP:.1f}mm（{round(POCKET_TOP / 0.2)}層目）を印刷し終えたところ")
    else:
        print(f"一時停止なし: 刷り上がったら裏のくぼみ（深さ{POCKET_TOP:.1f}mm）にシールを貼る")
