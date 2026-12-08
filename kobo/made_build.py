#!/usr/bin/env python3
"""MADE IN SEADICE の注文コードから、そのまま刷れる 3MF を作る。

  ~/.venv-kobo/bin/python kobo/made_build.py 'SC1.xxxx.ABCD'   （取引メッセージの文をまるごと渡してもよい）
  ~/.venv-kobo/bin/python kobo/made_build.py --sample           （カタログの見本＝SEADICE のロゴ入りを全品）

- 形は p/made/made.js の render() と同じ数字（SVG の1 = 1mm）。サイトで見た図がそのまま刷れる
- 1品ずつ kobo/out/made/<注文番号>/<行>-<品>.3mf と、上から見た図 .png を作る
- 色は地（本体）と字（上面に埋め込み）の2色。札は表も裏も埋め込む（裏は左右反転）。途中で止めない
- NFC の品は裏にシールのくぼみ。刷った後にシールへ url を書いて貼る（注文で NFC なし＝n:0 のときは、くぼみもマークも作らない）
"""
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kobo/designs"))
from common import CrossSection, Manifold, draw, rounded_rect, tap_icon  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
from craft_order import decode  # noqa: E402

OUT = ROOT / "kobo/out/made"
# made.js の COL と同じ（地, 字）
COL = {"白": ("#F2F3F5", "#05050C"), "黒": ("#1E2026", "#F2F3F5"), "青": ("#2F7BFF", "#05050C"),
       "グレー": ("#9AA1AC", "#05050C"), "白地に黒": ("#F2F3F5", "#05050C")}
INK = 0.4          # 字の厚さ（0.2mm × 2層）
TAG_D = 25.0       # NFC シール（直径25mm）のくぼみ
FONT = "Hiragino Sans"
CAT = {c["id"]: c for c in json.loads((ROOT / "made/catalog.json").read_text())}


# ---- SVG の座標（y 下向き）で形を作る小さな部品 ----
def R(x, y, w, h, r=0.0):
    c = rounded_rect(w, h, r) if r > 0 else CrossSection.square((w, h), center=True)
    return c.translate((x + w / 2, -(y + h / 2)))


def C(cx, cy, r):
    return CrossSection.circle(r, 128).translate((cx, -cy))


def ring(cx, cy, r, sw):
    return C(cx, cy, r + sw / 2) - C(cx, cy, r - sw / 2)


def frame(x, y, w, h, r, sw):
    return R(x - sw / 2, y - sw / 2, w + sw, h + sw, r + sw / 2) - R(x + sw / 2, y + sw / 2, w - sw, h - sw, max(.01, r - sw / 2))


def empty():
    return CrossSection()


def text(t, x, y, size, w=None):
    """made.js の txt() と同じ: 中央ぞろえ・幅 w に収まるよう字の大きさを下げる。"""
    if not t:
        return empty()
    from manifold3d import FillRule
    from matplotlib.font_manager import FontProperties, findfont
    from matplotlib.textpath import TextPath
    if w:
        units = sum(1 if ord(ch) > 255 else .74 if re.match(r"[A-Z0-9MW@&%]", ch) else .3 if ch == " " else .6 for ch in t)
        size = min(size, w / max(1, units))
    prop = FontProperties(fname=findfont(FontProperties(family=FONT, weight="heavy")))
    p = TextPath((0, 0), t, size=size, prop=prop)
    cs = CrossSection([[tuple(v) for v in poly] for poly in p.to_polygons()], FillRule.EvenOdd)
    x0, y0, x1, y1 = cs.bounds()
    return cs.translate((x - (x0 + x1) / 2, -y - (y0 + y1) / 2))


def logo(b64, x, y, s):
    """40×40 の1ビット（made.js の logoFrom）を四角の集まりにする。"""
    if not b64:
        return empty()
    bits = base64.urlsafe_b64decode(b64 + "=" * (-len(b64) % 4))
    m, out = s / 40, []
    for i in range(1600):
        if bits[i >> 3] >> (7 - (i & 7)) & 1:
            out.append(R(x + (i % 40) * m - .005, y + (i // 40) * m - .005, m + .01, m + .01))
    return CrossSection.batch_boolean(out, __import__("manifold3d").OpType.Add) if out else empty()


def qr(u, x, y, s):
    if not u:
        return empty()
    import segno
    rows = [list(r) for r in segno.make(u, error="l", micro=False, boost_error=False).matrix]
    m = s / len(rows)
    sq = [R(x + i * m - .005, y + j * m - .005, m + .01, m + .01) for j, r in enumerate(rows) for i, v in enumerate(r) if v]
    return CrossSection.batch_boolean(sq, __import__("manifold3d").OpType.Add)


def nfc_mark(cx, cy, s):
    return tap_icon(s * .62).translate((cx, -cy))


def mark(v, cx, cy, s):
    if v.get("logo"):
        return logo(v.get("logo"), cx - s * .6, cy - s * .6, s * 1.2)
    return empty() if v.get("nonfc") else nfc_mark(cx, cy, s)


# ---- 品ごとの形: (本体の断面, 厚さ, 表の字, 裏の字, 白い窓) ----
def shape(item, v, d):
    sh = CAT[item]["shape"]
    d = d or CAT[item]["designs"][0]["id"]
    L = bool(v.get("logo"))
    back, win, pocket = empty(), empty(), False
    if sh == "plate":
        top, fr = d == "top", d == "frame"
        body = R(5, 5, 46, 58, 4)
        ty = 13 if top else (53 if fr else 55)
        ink = (frame(7, 7, 42, 54, 3, 2) if fr else empty()) + qr(v.get("url"), 12 if fr else 10, 22 if top else (12 if fr else 10), 32 if fr else 36) + \
            logo(v.get("logo"), 11 if fr else 9, ty - 4.5, 9) + text(v.get("text"), 32.5 if L else 28, ty, 6, (26 if fr else 30) if L else (34 if fr else 40))
        return body, 2.4, ink, back, win, pocket
    if sh == "coaster":
        body, pocket = C(52.5, 52.5, 47.5), True
        if d == "big":
            ink = text(v.get("text"), 52.5, 50, 18, 64) + mark(v, 52.5, 76, 12)
        elif d == "ring":
            ink = ring(52.5, 52.5, 42, 2) + ring(52.5, 52.5, 37, 1) + mark(v, 52.5, 44, 20) + text(v.get("text"), 52.5, 66, 8, 54)
        else:
            ink = mark(v, 52.5, 42, 26) + text(v.get("text"), 52.5, 70, 10, 64)
        return body, 4.4, ink, back, win, pocket
    if sh == "card":
        body, pocket = R(4, 4, 91, 55, 3), bool(v.get("url"))
        if d == "center":
            win = R(38, 31, 23, 23, 1.5)
            ink = text(v.get("text"), 49.5, 17, 7, 80) + text(v.get("text2"), 49.5, 26, 3.6, 80) + qr(v.get("url"), 39.5, 32.5, 20) + logo(v.get("logo"), 9, 44, 10)
        else:
            qx, tx = (9, 66) if d == "left" else (62, 32)
            win = R(qx, 15, 28, 28, 1.5)
            ink = text(v.get("text"), tx, 25, 8, 46) + text(v.get("text2"), tx, 36, 4, 46) + qr(v.get("url"), qx + 2, 17, 24) + mark(v, 84 if d == "left" else 15, 50, 7)
        return body, 1.6, ink, back, win, pocket
    if sh == "door":
        rd = d == "round"
        body = (C(45, 45, 40) if rd else R(5, 5, 80, 80, 6)) - C(45, 8, 1.7)   # 上の真ん中に吊るす穴（フックにかけて裏返す）

        def face(word):
            wy = 52 if L else (41 if v.get("shop") else 45)
            f = (frame(11, 11, 68, 68, 3, 2) if d == "frame" else ring(45, 45, 34.5, 1) if rd else empty()) + \
                logo(v.get("logo"), 34, 15 if rd else 14, 22) + text(word, 45, wy, 17, 54 if rd else 60)
            if v.get("shop"):
                a, b = (33, 57) if rd else (30, 60)
                f = f + R(a, wy + 11 - .3, b - a, .6) + text(v["shop"], 45, wy + 17, 5.5, 40 if rd else 56)
            return f
        return body, 4.0, face(v.get("text")), face(v.get("text2")).mirror((1, 0)).translate((90, 0)), win, pocket
    if sh == "tag":
        body = {"square": R(9, 18, 32, 32, 5), "drop": None}.get(d) or C(25, 34, 16.5)
        if d == "drop":   # しずく: 円と三角
            body = C(25, 37, 16.5) + CrossSection.hull_points([(25, -14), (9.6, -32), (40.4, -32)])
        body = body + ring(25, 10, 5, 3) + R(23.5, 14, 3, 6)   # 輪と本体をつなぐ
        return body, 3.0, mark(v, 25, 38 if d == "drop" else 34, 16), back, win, bool(CAT[item].get("nfc_add"))   # 画像キーホルダーは NFC なし
    if sh == "keybar":   # 横長のキーホルダー 64×22・厚さ3・左に穴（made.js と同じ数字）
        body = R(3, 3, 64, 22, 11 if d == "pill" else 3) - C(10, 14, 2.6)
        ink = frame(5, 5, 60, 18, 2, 1) if d == "frame" else empty()
        if L:
            ink = ink + logo(v.get("logo"), 16, 6, 16) + text(v.get("text"), 48.5, 14, 8, 29)
        else:
            ink = ink + text(v.get("text"), 39.5, 14, 9, 45)
        return body, 3.0, ink, back, win, pocket
    if sh == "stand":   # 上から見た図。奥にカードを差す溝（build で切る）、手前の上面に店名とロゴ
        w = 104 if d == "wide" else 64
        body = R(3, 3, w, 28, 3)
        if L:
            ink = logo(v.get("logo"), 8, 13, 12) + text(v.get("text"), 3 + (w + 17) / 2, 19, 9 if d == "wide" else 7, w - 26)
        else:
            ink = text(v.get("text"), 3 + w / 2, 19, 9 if d == "wide" else 7, w - 12)
        return body, 10.0, ink, back, win, pocket
    raise SystemExit(f"{item} はまだ3MFの型がありません")


STAND_SLOT = (1.4, 7.0)   # カードを差す溝（幅・深さ mm）。紙のカードもアクリル1mmも入る


def sign(v, d):
    """立体サイン: 文字とロゴを寝かせて刷る板（字の形に沿った裏板つき・下が平ら）。base は溝のある台を別に刷って差す。"""
    L = bool(v.get("logo"))
    if d == "plate":
        body = R(3, 6, 124, 36, 4)
        ink = logo(v.get("logo"), 10, 12, 24) + text(v.get("text"), 79 if L else 65, 24, 20, 84 if L else 108)
        return [("body", body.extrude(4) - ink.extrude(INK).translate((0, 0, 4 - INK)), 0), ("ink", ink.extrude(INK).translate((0, 0, 4 - INK)), 1)], body, ink
    ink = text(v.get("text"), 79 if L else 65, 24, 22, 88 if L else 112)
    lg = logo(v.get("logo"), 8, 11, 26)
    if L:
        ink = ink + lg
    x0, y0, x1, y1 = ink.bounds()
    from manifold3d import JoinType
    back = ink.offset(3, JoinType.Round).offset(-1.2, JoinType.Round) + CrossSection.square((x1 - x0 + 2, 3)).translate((x0 - 1, y0 - 2.2))
    T, BACK = 6.0, 1.6
    parts = [("body", back.extrude(BACK) + ink.extrude(T), 0)]
    if d != "plain":   # 台: 114 × 24 × 5mm、文字の厚み＋0.3 の溝に差す
        bx0, _, bx1, _ = back.bounds()
        w = max(114, bx1 - bx0 + 8)
        slot = CrossSection.square((bx1 - bx0 + .4, T + .3), center=True)
        base = CrossSection.square((w, 24), center=True)
        parts.append(("base", (base.extrude(8) - slot.extrude(5).translate((0, 0, 3))).translate(((bx0 + bx1) / 2, y0 - 40, 0)), 0))
    return parts, back, ink


def build(n, x, folder):
    item, v, d = x["i"], x.get("f") or {}, x.get("d")
    nonfc = CAT[item].get("nfc_add") and x.get("n") == 0   # NFC なしを選んだ注文（n が無い古い注文は NFC あり）
    if nonfc:
        v = dict(v, nonfc=1)
    bg, fg = COL.get(x.get("c"), COL["白"])
    name = f"{n}-{item}"
    if CAT[item]["shape"] == "sign":
        parts, body2d, ink2d = sign(v, d or "base")
        cols = [bg, fg]
        files = []
        for k, m, ci in parts:
            files.append((write_stl(folder / f"{name}-{k}.stl", m), cols[ci]))
        draw_png(folder / f"{name}.png", body2d, ink2d, bg, fg, x)
        return make(folder / f"{name}.3mf", files)
    body2d, T, front, back, win, pocket = shape(item, v, d)
    if nonfc:
        pocket = False
    WHITE = "#F2F3F5"
    top = lambda c: Manifold() if c.is_empty() else c.extrude(INK).translate((0, 0, T - INK))
    under = lambda c: Manifold() if c.is_empty() else c.extrude(INK)
    win3 = top(win)
    front3 = top(front ^ body2d)
    qr_on_win = top(front ^ win)
    body = body2d.extrude(T)
    for cut in (top(front), win3, under(back)):   # 空の形を引くと全部消えるので、中身のある物だけ引く
        if not cut.is_empty():
            body = body - cut
    if CAT[item]["shape"] == "stand":   # 奥の溝（両端3mmを残す）
        x0, _, x1, _ = body2d.bounds()
        sw, sd = STAND_SLOT
        body = body - Manifold.cube((x1 - x0 - 6, sw, sd + 1)).translate((x0 + 3, -8 - sw, T - sd))   # 形は y を反転して持つ（R と同じ）
    if pocket:   # 裏のくぼみ（深さ0.6mm）。札・カードは裏の字を避けて真ん中に
        cx, cy = center(body2d)
        body = body - Manifold.cylinder(.6, TAG_D / 2 + .5, TAG_D / 2 + .5, 96).translate((cx, cy, 0))
    groups = [(body, bg), (front3 - qr_on_win if not qr_on_win.is_empty() else front3, fg)]
    if not win.is_empty():   # カードの QR の白い窓（地が黒でも読めるように白）。QR の黒は字の色でなく黒
        groups += [(win3 - qr_on_win if not qr_on_win.is_empty() else win3, WHITE), (qr_on_win, "#05050C")]
    if not back.is_empty():
        groups.append((under(back), fg))
    by_col = {}
    for m, c in groups:
        if not m.is_empty() and m.volume() > 0:
            by_col[c] = by_col[c] + m if c in by_col else m
    files = [(write_stl(folder / f"{name}-{i}.stl", m), c) for i, (c, m) in enumerate(by_col.items())]
    draw_png(folder / f"{name}.png", body2d, front, bg, fg, x, win)
    return make(folder / f"{name}.3mf", files)


def center(cs):
    x0, y0, x1, y1 = cs.bounds()
    return (x0 + x1) / 2, (y0 + y1) / 2


def write_stl(path, m):
    from common import to_trimesh
    t = to_trimesh(m)
    t.export(path)
    return path


def draw_png(path, body, ink, bg, fg, x, win=None):
    import common
    old = common.OUT
    common.OUT = path.parent
    layers = [(body, bg)] + ([(win, "#F2F3F5")] if win is not None and not win.is_empty() else []) + [(ink, fg)]
    f = x.get("f") or {}
    draw(path.stem, layers, f"{CAT[x['i']]['name']} / {x.get('c')} / {f.get('text', '')}")
    common.OUT = old


def make(out, files):
    args = [sys.executable, str(ROOT / "kobo/make_3mf.py"), str(out)] + [f"{p}:{c}" for p, c in files] + ["--set", "wall_loops=3"]
    r = subprocess.run(args, capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip()[-800:])
    return out


def sample():
    """カタログの見本（SEADICE のロゴ入り）を全品。"""
    items = []
    for c in CAT.values():
        items.append({"i": c["id"], "d": c["designs"][0]["id"], "c": c["colors"][0], "q": 1, "f": c.get("sample", {})})
    return "sample", items


def main():
    if sys.argv[1:] == ["--sample"]:
        no, items = sample()
    else:
        no, items = decode(" ".join(sys.argv[1:]) or sys.stdin.read())
    folder = OUT / no
    folder.mkdir(parents=True, exist_ok=True)
    for n, x in enumerate(items, 1):
        print(f"{n}. {CAT[x['i']]['name']}（{x.get('c')}・{x['q']}個）")
        build(n, x, folder)
    print(f"\n→ {folder}")
    subprocess.run(["open", str(folder)])


if __name__ == "__main__":
    main()
