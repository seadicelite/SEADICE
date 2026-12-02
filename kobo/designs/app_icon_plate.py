#!/usr/bin/env python3
"""アプリのアイコンのプレート（NFCシール入り）。~/.venv-kobo/bin/python kobo/designs/app_icon_plate.py [名前] [--coaster]

--coaster を付けると、直径95mmの丸いコースター（マークは中央、アイコン70mm角の大きさ）にする。

アイコンの画像を色ごとに分けて、表の0.6mmに埋め込む。土台の色は地の色、ほかの色は PRESETS で決める。
名前を省くと全部作る。新しいアプリは PRESETS に1つ足す（画像・色分けの決まり・URL）。
印刷: 表を上に。途中で止めない。刷り上がったら裏のくぼみにシールを貼る。
"""
import sys
from pathlib import Path

import numpy as np
from contourpy import contour_generator
from manifold3d import FillRule
from PIL import Image, ImageFilter

from common import CrossSection, Manifold, SEG, draw, export, nfc_pocket, rounded_rect

HOME = Path.home() / "Developer"
# 色分け: (部品名, 図の色, 画素 a(R,G,B int) → True/False)。先に書いた色が優先
PRESETS = {
    "hiru10": dict(icon=HOME / "生産性系/hiru10/assets/icon/icon.png", out="hiru10-fuda", base="黒",
                   url="https://seadice.win/hiru10/start",
                   parts=[("white", "#f2f2f2", lambda a: a.min(2) > 200),
                          ("cyan", "dots", lambda a: a[:, :, 0] > 60)]),
    "evidence": dict(icon=HOME / "SEADICE/evidence/assets/icon/icon.png", out="evidence-plate", base="黒",
                     url="https://seadice.win/evidence/",
                     # E と軌道は影で崩れるので描き直す（vector）。画像から拾うのは下の文字だけ
                     parts=[("white", "#f2f2f2", lambda a: (a[:, :, 0] > 120) & (np.arange(a.shape[0])[:, None] > a.shape[0] * 0.68))],
                     vector=lambda: evidence_mark(),
                     coaster_split=True,   # コースターは 黒の土台・白（E と文字）・シアン（軌道・惑星・縁の輪）
                     coaster_colors={"base": "#262626", "white": "#f7f7f7", "cyan": "dots"}),
    "ijin": dict(icon=HOME / "哲学系/tetsujin-friends/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png",
                 out="ijin-plate", base="黒", url="https://apps.apple.com/jp/app/id6809145872",
                 parts=[], shapes_fn=lambda a: ijin_shapes(a), coaster_split=True,
                 coaster_colors={"base": "#262626", "white": "#f7f7f7", "cyan": "dots"}),
}
W = 56.0                 # 一辺
R = W * 0.2237           # 角の丸み（iPhone のアイコンに近い比）
H = 4.0
TAG_D = 25.0
POCKET_BOTTOM, POCKET_TOP = 0.0, 0.6   # 0 = 裏に開いたくぼみ（一時停止なし・刷った後に貼る）。中に閉じこめるなら元の 1.0, 2.0 で一時停止
INLAY = 0.6
MIN = 0.45               # これより細い線・点は消す（ノズル0.4mm）
PX = 512


def px(pts, size=1024):
    """アイコン画像の座標（1024px、y は下向き）→ mm。"""
    s = W / size
    return [((x - size / 2) * s, -(y - size / 2) * s) for x, y in pts]


def evidence_mark(split=False):
    """EVIDENCE の E と軌道を、元の絵の位置に合わせた図形で描く。
    split=True のときは (E, 軌道と惑星) に分けて返す（3色のコースター用）。"""
    import math
    e = None
    for poly in [[(318, 272), (390, 185), (745, 185), (668, 272)],        # 上の棒
                 [(318, 272), (412, 272), (412, 580), (318, 580)],        # 左の縦
                 [(412, 380), (668, 380), (606, 452), (412, 452)],        # 真ん中
                 [(318, 555), (690, 555), (755, 645), (380, 645)]]:       # 下の棒
        c = CrossSection([px(poly)[::-1]])
        e = c if e is None else e + c
    cx, cy = px([(520, 420)])[0]
    rx, ry, t = 310 * W / 1024, 105 * W / 1024, 1.0
    ring = (CrossSection.circle(1, 128).scale((rx + t / 2, ry + t / 2)) - CrossSection.circle(1, 128).scale((rx - t / 2, ry - t / 2)))
    ring = ring.rotate(18).translate((cx, cy))
    dx, dy = px([(780, 380)])[0]
    ring = ring + CrossSection.circle(1.0, 48).translate((dx, dy))
    orbit = ring - e.offset(0.8)
    if not split:
        return e + orbit
    px_r = 135 * W / 1024
    pcx, pcy = px([(525, 425)])[0]
    planet = CrossSection.circle(px_r, 128).translate((pcx, pcy)) - e.offset(0.8) - ring.offset(0.8)
    return e, orbit + planet


def fill_holes(mask):
    """外とつながっていない穴（髪のすき間の影など）を埋める。外側から広げて届いた所だけを外とみなす。"""
    free = ~np.pad(mask, 1)
    reach = np.zeros_like(free)
    reach[0, :] = reach[-1, :] = reach[:, 0] = reach[:, -1] = True
    while True:
        grow = reach.copy()
        grow[1:] |= reach[:-1]; grow[:-1] |= reach[1:]; grow[:, 1:] |= reach[:, :-1]; grow[:, :-1] |= reach[:, 1:]
        grow &= free
        if (grow == reach).all():
            break
        reach = grow
    return ~reach[1:-1, 1:-1]


def serif_text(letters, font="/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf", thicken=0.15):
    """文字を1字ずつ、アイコンの位置（1024px の左端 x・上 top・下 base）に合わせて描く。"""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    fp = FontProperties(fname=font)
    out = None
    for ch, x0, top, base in letters:
        tp = TextPath((0, 0), ch, size=100, prop=fp)
        ref = TextPath((0, 0), "I", size=100, prop=fp).get_extents()   # 大文字の高さの基準
        k = (base - top) / ref.height
        ext = tp.get_extents()
        polys = [[((x0 + (x - ext.x0) * k), (base - y * k)) for x, y in p] for p in tp.to_polygons()]
        cs = CrossSection([px(p) for p in polys], FillRule.EvenOdd)
        out = cs if out is None else out + cs
    return out.offset(thicken)


def ijin_shapes(a):
    """IJIN: 胸像（横顔のシルエット）と吹き出し＝白、金の輪と文字＝シアン。"""
    yy, xx = np.mgrid[0:PX, 0:PX] / PX * 1024
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    gold = (r - b > 45) & (r > 120)
    light = (a.mean(2) > 95) & ~gold
    bubble = light & (xx > 625) & (yy > 300) & (yy < 560)
    marble = (a.max(2) > 50) & ~(b > r + 12)      # 黒い地でも青い円でもない所＝胸像（大理石の明るい所は金に近い色なので金で除かない）
    on_ring = np.abs(np.hypot(xx - 525, yy - 392) - 310) < 18   # 金の輪の上（輪はシアンで描き直す）
    bust = marble & (xx < 660) & (yy < 760) & ~bubble & ~(on_ring & (yy < 300))
    # 塗りつぶすと横顔が消えるので、明暗をそのまま版画のように残す（細すぎる所は to_cs が消す。金の細い輪もここで消える）
    text = (r - b > 25) & (r > 80) & (yy > 720)
    # 吹き出しは画像から拾うと欠けるので、丸・しっぽ・点3つで描き直す
    bx, by = px([(770, 432)])[0]
    br = 103 * W / 1024
    tail = CrossSection([px([(628, 466), (700, 418), (706, 478)])[::-1]])
    tail = tail if tail.area() > 0 else CrossSection([px([(628, 466), (700, 418), (706, 478)])])
    bub = CrossSection.circle(br, 128).translate((bx, by)) + tail
    for dx in (718, 768, 818):
        cx_, cy_ = px([(dx, 432)])[0]
        bub = bub - CrossSection.circle(max(13 * W / 1024, 0.55), 48).translate((cx_, cy_))
    white = (to_cs(bust).offset(-0.1).offset(0.1) + bub)
    # 金の輪は細すぎるので描き直す。左下（胸像の後ろ）は描かない
    cx, cy = px([(525, 392)])[0]
    rad, t = 310 * W / 1024, 1.0
    ring = CrossSection.circle(rad + t / 2, 160) - CrossSection.circle(rad - t / 2, 160)
    big = 2 * W
    lower_left = CrossSection.square((big, big)).translate((cx - big, cy - big))
    ring = (ring - lower_left).translate((cx, cy)) if False else (ring.translate((cx, cy)) - lower_left)
    # 文字は金のグラデーションで欠けるので、セリフ体で描き直す（位置はアイコンで測った値）
    word = serif_text([("I", 246, 755, 880), ("J", 374, 755, 880), ("I", 526, 755, 880), ("N", 640, 755, 880)])
    cyan = (word + ring) - white.offset(0.8)
    return [("white", "#f2f2f2", white), ("cyan", "dots", cyan)]


def to_cs(mask):
    img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    z = np.pad(np.asarray(img, float) / 255, 1)
    s = W / PX
    polys = [[((x - 1 - PX / 2) * s, -(y - 1 - PX / 2) * s) for x, y in ln] for ln in contour_generator(z=z).lines(0.5) if len(ln) > 8]
    cs = CrossSection(polys, FillRule.EvenOdd).simplify(0.05)
    return cs.offset(-MIN / 2).offset(MIN / 2) ^ rounded_rect(W - 1.2, W - 1.2, R - 0.6)


COASTER_D, COASTER_H, CHAMFER = 95.0, 3.0, 0.6
COASTER_POCKET = (0.0, 0.6)   # シールのくぼみ（底・上）。0 = 裏に開く（一時停止なし）。閉じこめるなら (0.6, 1.2)
RING_IN, RING_W = 4.0, 1.2   # 縁の輪（外から4mm内側・幅1.2mm）
LIP_W, LIP_H = 2.4, 2.0      # 一番外側の高い縁（幅・表から上の高さ）。水滴を受ける。0で平ら


def outline(coaster):
    return CrossSection.circle(COASTER_D / 2, SEG) if coaster else rounded_rect(W, W, R)


def build(p, coaster=False):
    a = np.asarray(Image.open(p["icon"]).convert("RGB").resize((PX, PX), Image.LANCZOS)).astype(int)
    taken = np.zeros(a.shape[:2], bool)
    shapes, used = ([], None) if not p.get("shapes_fn") else (p["shapes_fn"](a), None)
    for name, col, rule in p["parts"]:
        m = rule(a) & ~taken
        taken |= m
        cs = to_cs(m)
        if used is not None:
            cs = cs - used.offset(0.05)
        used = cs if used is None else used + cs
        if name == "white" and p.get("vector"):
            if coaster and p.get("coaster_split"):
                e, cy_cs = evidence_mark(split=True)
                cs = cs + e
                shapes.append((name, col, cs))
                shapes.append(("cyan", "dots", cy_cs - cs.offset(0.6)))
                used = cs + cy_cs
                continue
            cs = cs + p["vector"]()
            used = cs
        shapes.append((name, col, cs))
    h = COASTER_H if coaster else H
    if coaster:
        # マーク全体を真ん中へ。白には縁の内側の細い輪を足す
        allcs = None
        for _, _, cs in shapes:
            allcs = cs if allcs is None else allcs + cs
        x0, y0, x1, y1 = allcs.bounds()
        shapes = [(n, col, cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))) for n, col, cs in shapes]
        rr = COASTER_D / 2 - RING_IN
        ring = CrossSection.circle(rr, SEG) - CrossSection.circle(rr - RING_W, SEG)
        ring_to = len(shapes) - 1 if p.get("coaster_split") else 0   # 3色のときは輪をシアンに
        shapes = [(n, col, cs + ring if i == ring_to else cs) for i, (n, col, cs) in enumerate(shapes)]
        r = COASTER_D / 2
        top = h + LIP_H
        body = Manifold.cylinder(top - CHAMFER, r, r, SEG) + Manifold.cylinder(CHAMFER, r, r - CHAMFER, SEG).translate((0, 0, top - CHAMFER))
        if LIP_H > 0:
            body = body - Manifold.cylinder(LIP_H + 1, r - LIP_W, r - LIP_W, SEG).translate((0, 0, h))
    else:
        body = rounded_rect(W, W, R).extrude(h)
    inl = {n: cs.extrude(INLAY).translate((0, 0, h - INLAY)) for n, _, cs in shapes}
    allinl = None
    for m in inl.values():
        allinl = m if allinl is None else allinl + m
    pb, pt = COASTER_POCKET if coaster else (POCKET_BOTTOM, POCKET_TOP)
    return {"base": body - nfc_pocket(TAG_D, pb, pt) - allinl, **inl}, shapes


if __name__ == "__main__":
    coaster = "--coaster" in sys.argv
    keys = [a for a in sys.argv[1:] if not a.startswith("--")] or list(PRESETS)
    if coaster:
        W = 70.0  # マークの大きさ（アイコン全体をこの角に合わせる）
    for key in keys:
        p = PRESETS[key]
        parts, shapes = build(p, coaster)  # shapes は中央にそろえた後の形
        out = p["out"].replace("-plate", "") + "-coaster" if coaster else p["out"]
        export(out, parts)
        cols = p.get("coaster_colors", {}) if coaster else {}
        draw(out, [(outline(coaster), cols.get("base", "#262626"))] + [(cs, cols.get(n, col)) for n, col, cs in shapes],
             f"{key}（中央の下にNFC） " + (f"直径{COASTER_D:.0f}×{COASTER_H}mm（縁{COASTER_H + LIP_H:.1f}mm）" if coaster else f"{W:.0f}×{W:.0f}×{H:.0f}mm"))
        pt = COASTER_POCKET[1] if coaster else POCKET_TOP
        pb = COASTER_POCKET[0] if coaster else POCKET_BOTTOM
        print(f"  シールのURL: {p['url']}  " + (f"一時停止: {pt:.1f}mm（{round(pt / 0.2)}層目）の後" if pb > 0 else "一時停止なし（刷った後に裏へ貼る）"))
