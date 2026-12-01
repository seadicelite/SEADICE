#!/usr/bin/env python3
"""分散学習Box（ライトナー箱、1色）。~/.venv-kobo/bin/python kobo/designs/spacing_box.py

名刺サイズのカード（91 × 55mm、無地の名刺カードは100円ショップにもある）を立てて入れる4つの部屋。
右の部屋ほど広く、覚えたカードは右へ、間違えたカードは1の部屋へ戻す。
前の壁に部屋の番号を丸の数（1〜4個）の穴で抜く。文字を使わないので向きも言葉も選ばない。
材料のむだを減らすため1色（色替えで捨てる樹脂が出ない）。床は窓を抜き、桟でカードを支える。
箱全体と仕切りを TILT 度だけ右へ傾ける（横から見ると平行四辺形）。カードが仕切りにもたれて同じ角度でそろい、
「覚えたら右へ進む」が形で伝わる。傾き12°ならサポートなしで印刷できる。
口を上にして印刷するので、サポートは要らない。
"""
import math

from common import CrossSection, JoinType, Manifold, draw, export, logo, preview

CARD_W = 91.0                         # カードの長い辺（箱の奥行き方向）
CARD_H = 55.0                         # カードの短い辺（立てたときの高さ）
CLEAR = 2.0                           # カードと壁のすき間（合計）
ROOMS = [24.0, 33.0, 42.0, 51.0]      # 部屋の幅（左が1。右ほど長く置くカードが多い。2026-11-28 5→4部屋でゆとり）
WALL = 1.6                            # 外の壁（0.4mmノズル4本ぶん）
DIV = 1.2                             # 仕切り（3本ぶん）
FLOOR = 1.2                           # 床（0.2mm×6層）
BARS = 3                              # 床の桟の本数（カードの下の辺を支える）
BAR_W = 4.0                           # 桟の幅
RIM = 2.0                             # 床の窓のふち（壁・仕切りの根元を残す）
HEIGHT = 25.0                         # 箱の高さ。厚さ3cmの便（ゆうパケット）に入れるため低く。カードは30mmほど出てつまめる
DOT_D = 3.5                           # 番号の丸の直径
DOT_GAP = 5.5                         # 丸の中心の間隔（横一列）
DOT_Z = 15.0                          # 丸の列の高さ（床から）
MARK_W = 0.0                          # 背中に彫るマークの幅（0 で彫らない。2026-11-28 ユーザー判断で無し）
MARK_DEPTH = 0.6                      # 彫りの深さ（3層）
CORNER = 1.5                          # 横から見た角の丸み
TILT = 12.0                           # 右への傾き（度）。0 でまっすぐな箱


def side(pts, depth, y0):
    """横から見た形 pts（x, z）を奥行き depth だけ押し出し、y0〜y0+depth に置く。"""
    return CrossSection([pts]).extrude(depth).rotate((90, 0, 0)).translate((0, y0 + depth, 0))


def build():
    t = math.tan(math.radians(TILT))
    inner_w = CARD_W + CLEAR
    length = sum(ROOMS) + DIV * (len(ROOMS) - 1) + WALL * 2
    width = inner_w + WALL * 2
    H = HEIGHT
    prof = CrossSection([[(0, 0), (length, 0), (length + H * t, H), (H * t, H)]])
    prof = prof.offset(-CORNER, JoinType.Miter).offset(CORNER, JoinType.Round, circular_segments=32)
    box = prof.extrude(width).rotate((90, 0, 0)).translate((0, width, 0))
    x = WALL
    centers = []
    top = H + 1
    for w in ROOMS:
        room = [(x + FLOOR * t, FLOOR), (x + w + FLOOR * t, FLOOR), (x + w + top * t, top), (x + top * t, top)]
        box = box - side(room, inner_w, WALL)
        # 床の窓: 桟（奥行きの途中に BARS 本）を残して抜く
        win = Manifold.cube((w - 2 * RIM, inner_w - 2 * RIM, FLOOR + 2)).translate((x + RIM, WALL + RIM, -1))
        for k in range(BARS):
            yc = WALL + inner_w * (k + 1) / (BARS + 1)
            win = win - Manifold.cube((w, BAR_W, FLOOR + 4)).translate((x, yc - BAR_W / 2, -2))
        box = box - win
        centers.append(x + w / 2)
        x += w + DIV
    # 前の壁（y=0 の面）に丸の穴を n 個、同じ高さに横一列で抜く（左から右へ 1〜4 個）
    dots = None
    for n, cx in enumerate(centers, start=1):
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * DOT_GAP + DOT_Z * t
            d = Manifold.cylinder(WALL + 2, DOT_D / 2, DOT_D / 2, 64).rotate((-90, 0, 0)).translate((x, -1, DOT_Z))
            dots = d if dots is None else dots + d
    # 背中（y=width の面）に SEADICE のマークを浅く彫る（後ろから見て正しい向き）
    if MARK_W > 0:
        lines, ldots = logo(MARK_W)
        mz = H / 2
        mark = (lines + ldots).scale((-1, 1)).extrude(MARK_DEPTH + 1).rotate((90, 0, 0))
        mark = mark.translate((length / 2 + mz * t, width + 1, mz))
        box = box - mark
    return {"base": box - dots}, length, width


def front_view():
    """前から見た図（丸の数で部屋の番号、箱と同じ傾き）。"""
    t = math.tan(math.radians(TILT))
    _, L, _ = build()
    wall = CrossSection([[(0, 0), (L, 0), (L + HEIGHT * t, HEIGHT), (HEIGHT * t, HEIGHT)]])
    dots = None
    x = WALL
    for n, w in enumerate(ROOMS, start=1):
        cx = x + w / 2
        for i in range(n):
            c = CrossSection.circle(DOT_D / 2, 64).translate((cx + (i - (n - 1) / 2) * DOT_GAP + DOT_Z * t, DOT_Z))
            dots = c if dots is None else dots + c
        x += w + DIV
    draw("spacing-box-front", [(wall, "base"), (dots, "#d9dde3")], f"前から 幅{L + HEIGHT * t:.0f}mm 高さ{HEIGHT:.0f}mm 傾き{TILT:.0f}°")


def top_view():
    """上から見た床（窓と桟）。"""
    parts, L, W = build()
    cs = parts["base"].slice(FLOOR / 2)
    draw("spacing-box-top", [(cs, "base")], "上から見た床（四角い枠が抜いた窓、そのあいだが桟）")


def back_view():
    """後ろから見た図（彫ったマーク）。"""
    t = math.tan(math.radians(TILT))
    _, L, _ = build()
    wall = CrossSection([[(0, 0), (L, 0), (L + HEIGHT * t, HEIGHT), (HEIGHT * t, HEIGHT)]])
    lines, ldots = logo(MARK_W)
    mz = HEIGHT / 2
    mark = (lines + ldots).translate((L / 2 + mz * t, mz))
    flip = lambda c: c.scale((-1, 1)).translate((L + HEIGHT * t, 0))   # 後ろから見ると左右が逆
    draw("spacing-box-back", [(flip(wall), "base"), (flip(mark.scale((-1, 1)).translate((2 * (L / 2 + mz * t), 0))), "#9aa3ad")], f"後ろ（マークは深さ{MARK_DEPTH}mmの彫り）")


if __name__ == "__main__":
    parts, L, W = build()
    meshes = export("spacing-box", parts)
    preview("spacing-box", meshes, elev=25, azim=-70)
    front_view()
    top_view()
    if MARK_W > 0:
        back_view()
    print(f"外寸 {L + HEIGHT * math.tan(math.radians(TILT)):.1f} × {W:.1f} × {HEIGHT:.0f} mm（A1 mini は180mm角まで）")

