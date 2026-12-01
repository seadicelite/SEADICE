#!/usr/bin/env python3
"""スマホスタンド（1色）。python3 kobo/designs/phone_stand.py

横から見た形を幅方向に押し出した作り。横に寝かせた向き（横から見た形が床につく）で
書き出すので、サポートは要らない。下の受けには充電ケーブルを通す切り欠きがある。
SLOT をケースを付けたスマホの厚さ＋1mm くらいにする。
"""
import math

from common import CrossSection, JoinType, Manifold, draw, export

WIDTH = 70.0      # スタンドの幅
SLOT = 12.0       # スマホを置く溝の幅（ケース込みの厚さ＋すき間）
ANGLE = 65.0      # 背もたれの傾き（床からの角度）
BACK_L = 80.0     # 背もたれの長さ
BASE_L = 85.0     # 底の長さ（奥行き）
T = 5.0           # 板の厚さ（背もたれの付け根が折れないよう5mm）
LIP_H = 10.0      # 前の受けの高さ
CABLE_W = 14.0    # 充電ケーブルの切り欠きの幅


def build():
    a = math.radians(ANGLE)
    # 横から見た形（x=奥行き, y=高さ）。前の受け → 溝 → 背もたれ → 底へ戻る
    x0 = 0.0
    x1 = T                    # 受けの後ろ
    x2 = x1 + SLOT            # 背もたれの付け根（前側）
    top = (x2 + BACK_L * math.cos(a), BACK_L * math.sin(a))
    profile = [
        (x0, 0), (BASE_L, 0), (BASE_L, T),                     # 底
        (x2 + T / math.sin(a) + (T) / math.tan(a), T),        # 底の上 → 背もたれの後ろ側の付け根
        (top[0] + T / math.sin(a), top[1]),                   # 背もたれの後ろ側の上
        top,                                                  # 背もたれの前側の上
        (x2, T),                                              # 背もたれの前側の付け根
        (x1, T), (x1, LIP_H), (x0, LIP_H),                    # 溝の底 → 受け
    ]
    global PROFILE
    PROFILE = CrossSection([profile]).offset(-0.8, JoinType.Round).offset(0.8, JoinType.Round)
    body = PROFILE.extrude(WIDTH)
    cable = Manifold.cube((T + SLOT + 2, LIP_H + 2, CABLE_W)).translate((-1, -1, WIDTH / 2 - CABLE_W / 2))
    return {"base": body - cable}


if __name__ == "__main__":
    export("phone-stand", build())
    draw("phone-stand", [(PROFILE, "gray")], f"横から（左の溝にスマホ・溝{SLOT:.0f}mm） 幅{WIDTH:.0f}mm")
