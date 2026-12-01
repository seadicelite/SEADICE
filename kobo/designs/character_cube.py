#!/usr/bin/env python3
"""シーダイス（キャラ）の立体キーホルダー。~/.venv-kobo/bin/python kobo/designs/character_cube.py

正面向きの丸い立方体＋頭の水しぶき（1本）。水しぶきの大きな輪を閉じて、金具やひもを通す輪にする。
部品: base（体・白）/ face（目・口・黒か紺）/ splash（水しぶき・好きな色。白でもよい）
顔を上に向けて寝かせて印刷する（背中が床）。目と口は一番上の3層だけなので色替えは3回ほど。
水しぶきは背中の面にそろえて付け、床に触れる側を平らに切ってある。サポート不要。
"""
from common import CrossSection, Manifold, draw, export, rounded_rect

W, H, D = 24.0, 19.0, 20.0   # 体の幅・高さ・奥行き（mm）
R = 4.0                      # 角の丸み
INLAY = 0.6                  # 顔の深さ
PX = 38.3                    # 元絵の 1mm あたりのピクセル（立方体の幅 920px = 24mm）
CX, TOP = 656, 370           # 元絵の立方体の中心 x・上の辺 y
SPLASH = 1.5                 # 水しぶきの大きさ（輪を広げるため絵より少し大きく）
TUBE = 1.2                   # 水しぶきの太さ（半径）

# 水しぶきの中心線（元絵のピクセル）。大きな輪は先を幹につないで閉じる
CURL = [(650, 470), (650, 380), (660, 320), (700, 265), (740, 195), (735, 120), (690, 75), (620, 70),
        (565, 110), (550, 170), (565, 225), (600, 265), (650, 290), (685, 285)]


def px(p, s=1.0):
    x, y = p
    return ((x - CX) / PX * s, (TOP - y) / PX * s)


def smooth(pts, k=8):
    """Catmull-Rom で点の間をなめらかにつなぐ。"""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(k):
            t = j / k
            f = lambda a, b, c, d: 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
            out.append((f(x0, x1, x2, x3), f(y0, y1, y2, y3)))
    out.append(pts[-1])
    return out


def splash_paths():
    curl = smooth([(x, H + z) for x, z in (px(q, SPLASH) for q in CURL)])
    return curl


def rounded_box(w, d, h, r):
    s = Manifold.sphere(r, 32)
    pts = [(x, y, z) for x in (-w / 2 + r, w / 2 - r) for y in (-d / 2 + r, d / 2 - r) for z in (r, h - r)]
    return Manifold.batch_hull([s.translate(p) for p in pts])


def tube(path, r0, r1):
    """中心線に沿った丸い管（x-z 平面、y=0）。半径は r0 から r1 へ細くなる。"""
    n = len(path) - 1
    parts = []
    for i in range(n):
        ra = r0 + (r1 - r0) * i / n
        rb = r0 + (r1 - r0) * (i + 1) / n
        (xa, za), (xb, zb) = path[i], path[i + 1]
        parts.append(Manifold.batch_hull([Manifold.sphere(ra, 24).translate((xa, 0, za)),
                                          Manifold.sphere(rb, 24).translate((xb, 0, zb))]))
    return Manifold.batch_boolean(parts, __import__("manifold3d").OpType.Add)


def front(cs):
    """x-z 平面の断面を、正面（y = -D/2）から INLAY の深さで押し込んだ立体にする。"""
    return cs.extrude(INLAY).rotate((90, 0, 0)).translate((0, -D / 2 + INLAY, 0))


def face_cs():
    z_eye = H - (760 - TOP) / PX
    eyes = None
    for sx in (-1, 1):
        x = sx * 5.35
        e = CrossSection.circle(1.0, 64).scale((2.1, 2.6)).translate((x, z_eye))
        hi = CrossSection.circle(0.8, 32).translate((x - 0.05, z_eye + 1.0))
        e = e - hi
        eyes = e if eyes is None else eyes + e
    z_m = H - (875 - TOP) / PX
    mouth = CrossSection.circle(1.0, 64).scale((1.9, 2.0)).translate((0, z_m))
    mouth = mouth - CrossSection.square((6, 3)).translate((-3, z_m))       # 下半分だけ
    mouth = mouth + CrossSection.square((3.8, 0.7)).translate((-1.9, z_m - 0.35))
    mouth = mouth - CrossSection.circle(0.45, 24).translate((0, z_m + 0.3))  # 上の「w」の真ん中
    return eyes + mouth


def build():
    body = rounded_box(W, D, H, R)
    back = D / 2 - TUBE * 0.8                    # 水しぶきを背中側へ（床に触れる面を平らにする）
    splash = tube(splash_paths(), TUBE * 1.25, TUBE).translate((0, back, 0))
    keep = Manifold.cube((100, 100, 100)).translate((-50, D / 2 - 100, -50))
    splash = (splash ^ keep) - body             # 背中より出た所を切り、体にめり込んだ所は体の色
    face = front(face_cs()) ^ body
    parts = {"base": body - face, "face": face, "splash": splash}
    # 背中を床に、顔を上に（y=+D/2 が z=0）
    return {k: m.rotate((-90, 0, 0)).translate((0, 0, D / 2)) for k, m in parts.items()}


if __name__ == "__main__":
    export("character-cube", build())
    # 正面から見た図
    def tube2(path, r0, r1):
        n = len(path) - 1
        segs = [CrossSection.batch_hull([CrossSection.circle(r0 + (r1 - r0) * i / n, 32).translate(path[i]),
                                         CrossSection.circle(r0 + (r1 - r0) * (i + 1) / n, 32).translate(path[i + 1])])
                for i in range(n)]
        out = segs[0]
        for g in segs[1:]:
            out = out + g
        return out
    body = rounded_rect(W, H, R).translate((0, H / 2))
    sp = tube2(splash_paths(), TUBE * 1.25, TUBE) - body
    draw("character-cube", [(body, "base"), (face_cs(), "#1d3f9e"), (sp, "#5aa9f0")],
         f"正面から 体 {W:.0f}×{H:.0f}mm・奥行き{D:.0f}mm")
