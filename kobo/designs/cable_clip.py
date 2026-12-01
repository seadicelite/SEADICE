#!/usr/bin/env python3
"""ケーブルをまとめるクリップ（1色）。python3 kobo/designs/cable_clip.py

C の字の輪で、すき間からケーブルを押し込む。平らな向きで印刷するのでサポートは要らない。
BUNDLE_D をまとめたいケーブルの太さに合わせる（何本かまとめるなら束の太さ）。
PLA は硬いので、すき間は少しせまくして「パチッ」と入る程度にする。合わなければ GAP を 0.5mm ずつ変える。
"""
import math

from common import CrossSection, draw, export

BUNDLE_D = 10.0   # まとめる束の太さ（直径）
WALL = 2.4        # 輪の厚さ（ノズル0.4mm × 6本）
WIDTH = 8.0       # クリップの幅（高さ方向）
GAP = 0.7         # 入口の幅（BUNDLE_D に対する割合）


def one():
    r_in = BUNDLE_D / 2
    ring = CrossSection.circle(r_in + WALL, 96) - CrossSection.circle(r_in, 96)
    g = BUNDLE_D * GAP
    cut = CrossSection.square((g, r_in + WALL + 1), center=False).translate((-g / 2, 0))
    # 入口の角を丸める（手とケーブルを傷めない）
    global SHAPE
    SHAPE = (ring - cut).offset(-0.4, 0).offset(0.4, 0)
    return SHAPE.extrude(WIDTH)


def build():
    # 1個だけ書き出す。数は Bambu Studio の「複製」で増やす
    return {"base": one()}


if __name__ == "__main__":
    export("cable-clip", build())
    draw("cable-clip", [(SHAPE, "gray")], f"上から（束の太さ{BUNDLE_D:.0f}mm用） 幅{WIDTH:.0f}mm")
