#!/usr/bin/env python3
"""QRシールを貼る卓上の台（1色）。python3 kobo/designs/qr_stand.py

三角の枠の形で、前の斜めの面に QRシール（STICKER mm角）を貼る位置の浅いくぼみがある。
三角の断面を床につけた向きで書き出すので、サポートは要らない。
"""
import math

from common import CrossSection, JoinType, Manifold, draw, export

WIDTH = 60.0      # 台の幅
STICKER = 40.0    # QRシールの大きさ（正方形）
RECESS = 0.4      # シール位置のくぼみの深さ（2層）
ANGLE = 70.0      # 前の面の傾き（床からの角度）
FACE_L = 56.0     # 前の面の長さ
DEPTH = 40.0      # 奥行き
T = 3.0           # 枠の厚さ


def build():
    a = math.radians(ANGLE)
    u = (math.cos(a), math.sin(a))                       # 前の面の向き
    top = (FACE_L * u[0], FACE_L * u[1])
    outer = CrossSection([[(0, 0), (DEPTH, 0), top]])
    global PROFILE
    PROFILE = outer - outer.offset(-T, JoinType.Miter)
    frame = PROFILE.extrude(WIDTH)   # z が幅方向
    mid = FACE_L / 2
    rec = Manifold.cube((STICKER, RECESS * 2, STICKER), center=True).rotate((0, 0, ANGLE)).translate((u[0] * mid, u[1] * mid, WIDTH / 2))
    return {"base": frame - rec}


if __name__ == "__main__":
    export("qr-stand", build())
    draw("qr-stand", [(PROFILE, "gray")], f"横から（左の斜めの面にQRシール） 幅{WIDTH:.0f}mm")
