#!/usr/bin/env python3
"""ねじれたペン立て（NFC入り・1色）。python3 kobo/designs/pen_stand.py

花びらのような断面（波の数 PETALS）を、上へ行くほどねじり（TWIST）、少し広げる（FLARE）。
底の裏に直径25mmのNFCシールのくぼみ。刷り上がったら裏へ貼る（途中で止めない）。
かざすと勉強タイマーなどが動く（ショートカットのNFCオートメーション）。
背が高いので、タイムラプス（スムーズ）向き。
"""
import math

from common import CrossSection, JoinType, Manifold, export, preview

R = 34.0          # 底の半径（花びらの平均）
WAVE = 0.07       # 花びらの深さ（半径に対する割合）
PETALS = 10       # 花びらの数
H = 100.0         # 高さ
TWIST = 120.0     # 下から上までのねじれ（度）。150を超えると花びらの斜面が45°を超えて垂れやすい
FLARE = 1.12      # 上の口の広がり（底に対する倍率）
WALL = 2.4        # 壁の厚さ（0.4mmノズルで6本）
FLOOR = 3.0       # 底の厚さ
TAG_D, TAG_T = 25.0, 0.6   # NFCシール（直径・くぼみの深さ）
N = 360


def outline():
    pts = []
    for i in range(N):
        a = 2 * math.pi * i / N
        r = R * (1 + WAVE * math.cos(PETALS * a))
        pts.append((r * math.cos(a), r * math.sin(a)))
    return CrossSection([pts])


def build():
    cs = outline()
    kw = dict(n_divisions=int(H / 0.5), twist_degrees=TWIST, scale_top=(FLARE, FLARE))
    outer = cs.extrude(H, **kw)
    inner = cs.offset(-WALL, JoinType.Round).extrude(H, **kw)
    floor = outer ^ Manifold.cube((4 * R, 4 * R, FLOOR), center=False).translate((-2 * R, -2 * R, 0))
    body = (outer - inner) + floor
    r = (TAG_D + 1.0) / 2
    pocket = Manifold.cylinder(TAG_T, r, r, 120)
    return {"base": body - pocket}


if __name__ == "__main__":
    meshes = export("pen-stand", build())
    preview("pen-stand", meshes, elev=22, azim=-60)
    print(f"高さ{H:.0f}mm・底の直径{2 * R:.0f}mm・口{2 * R * FLARE:.0f}mm・ねじれ{TWIST:.0f}°・花びら{PETALS}")
    print(f"一時停止なし: 刷り上がったら底の裏のくぼみ（深さ{TAG_T}mm）に直径{TAG_D:.0f}mmのNFCシールを貼る")
