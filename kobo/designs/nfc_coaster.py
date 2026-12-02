#!/usr/bin/env python3
"""NFCタグ入りコースター（3色）。python3 kobo/designs/nfc_coaster.py

部品: base（白・中にNFCタグのくぼみ）/ lines（マークの上・黒）/ dots（マークの下・青）
印刷: 3つを「1つの物の部品」として読み込み、色を割り当てる。積層0.2mmで、
      途中で止めない。刷り上がったら裏のくぼみにタグを貼る（中に閉じこめたいときは POCKET_BOTTOM=1.0 で一時停止）。
冷たい飲み物用（PLA は60℃前後でやわらかくなる）。
"""
from common import CrossSection, Manifold, SEG, draw, export, logo

D = 95.0            # 直径
H = 4.4             # 厚さ（0.2mm × 22層）
CHAMFER = 0.6       # 上の角の面取り
TAG_D = 25.0        # NFCタグの直径
TAG_CLEAR = 1.0     # タグの周りのすき間（直径に足す）
POCKET_BOTTOM = 0.0 # くぼみの底の高さ。0 = 裏に開いたくぼみ（一時停止なし・刷った後に貼る）。1.0 にすると中に閉じこめる
POCKET_TOP = 0.6    # くぼみの上の高さ（POCKET_BOTTOM>0 のときはここで一時停止）
LOGO_W = 56.0       # マークの幅
INLAY = 0.6         # 色を埋め込む深さ（3層）


def build():
    r = D / 2
    body = Manifold.cylinder(H - CHAMFER, r, r, SEG) + Manifold.cylinder(CHAMFER, r, r - CHAMFER, SEG).translate((0, 0, H - CHAMFER))
    pr = (TAG_D + TAG_CLEAR) / 2
    pocket = Manifold.cylinder(POCKET_TOP - POCKET_BOTTOM, pr, pr, SEG).translate((0, 0, POCKET_BOTTOM))
    lines_cs, dots_cs = logo(LOGO_W)
    lines = lines_cs.extrude(INLAY).translate((0, 0, H - INLAY))
    dots = dots_cs.extrude(INLAY).translate((0, 0, H - INLAY))
    return {"base": body - pocket - lines - dots, "lines": lines, "dots": dots}


if __name__ == "__main__":
    export("coaster", build())
    l, d = logo(LOGO_W)
    pr = (TAG_D + TAG_CLEAR) / 2
    tag = CrossSection.circle(pr, 96) - CrossSection.circle(pr - 0.6, 96)
    draw("coaster", [(CrossSection.circle(D / 2, SEG), "base"), (tag, "#00a090"), (l, "lines"), (d, "dots")], f"上から（緑の輪の下にNFCタグ） 直径{D:.0f}mm")
    if POCKET_BOTTOM > 0:
        print(f"一時停止: 高さ {POCKET_TOP:.1f}mm（{round(POCKET_TOP / 0.2)}層目）を印刷し終えたところ")
    else:
        print(f"一時停止なし: 刷り上がったら裏のくぼみ（深さ{POCKET_TOP:.1f}mm）にシールを貼る")
