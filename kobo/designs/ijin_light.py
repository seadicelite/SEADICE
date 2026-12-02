"""IJIN の窓あかり: 光にかざすと偉人の肖像が浮かぶ白い板（リトフェイン）＋NFC入りの台。

使い方: ~/.venv-kobo/bin/python kobo/designs/ijin_light.py [偉人のid ...]   （省略時 socrates）
        ~/.venv-kobo/bin/python kobo/designs/ijin_light.py --all
- 肖像はアプリの assets/portraits/{id}.jpg、名前と時代は lib/main.dart から読む
- 板は厚いほど暗く写る。白の PLA 1色。立てたまま印刷（書き出しの向きのまま）、中身100%
- 台は1つで全員に共通。途中で止めない。刷り上がったら台の裏のくぼみに NFC シールを貼る。シールには https://seadice.win/ijin/t/{id}（かざすとアプリでその偉人のチャットが開く。アプリがなければ案内ページ→App Store）
- 名言は入れない（出典を確かめにくく、言い過ぎになるため）。名前と時代だけ
"""
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh
from PIL import Image, ImageDraw, ImageFont, ImageOps

from common import OUT, export, nfc_pocket, preview, rounded_rect, tap_icon

APP = Path.home() / "Developer/哲学系/tetsujin-friends"
MINCHO = "/System/Library/Fonts/ヒラギノ明朝 ProN.ttc"
MINCHO_BOLD = 2       # ttc の中の太さ: 0=W3（細い）, 2=W6（太い）
NAME_STROKE = 2       # 名前のふちどり（画素・1画素=0.125mm）。さらに太くするなら 3
URL = "https://seadice.win/ijin/t/{}"  # 偉人の id。scripts/build_ijin_tags.py のページと IJIN アプリの Universal Link

PX = 0.125            # 1画素の大きさ mm（ノズル0.4mmの約3分の1）
IMG = 60.0            # 肖像の正方形 mm
BAND = 15.0           # 名前の帯 mm
T_MIN, T_MAX = 0.8, 3.0   # いちばん明るい所・暗い所の厚さ
FRAME, FRAME_T = 3.0, 3.6  # 縁の幅・厚さ
FOOT = 5.0            # 台に差しこむ下の縁（ここは光らない）
W = IMG + 2 * FRAME                  # 66
H = IMG + BAND + FRAME + FOOT        # 83

# 台
SLOT = FRAME_T + 0.4
BASE_W, BASE_D, BASE_H = 80.0, 34.0, 10.0
SLOT_DEPTH = 4.5
TAG_D = 25.0
POCKET_BOTTOM, POCKET_TOP = 0.0, 0.6   # 0 = 裏に開いたくぼみ（一時停止なし・刷った後に貼る）。中に閉じこめるなら元の 1.2, 2.2 で一時停止


def people():
    src = (APP / "lib/main.dart").read_text()
    out = {}
    for m in re.finditer(r"id: '(\w+)',\s*name: '([^']+)',.*?era: '([^']+)'", src, re.S):
        out[m.group(1)] = (m.group(2), m.group(3))
    return out


def picture(pid, name, era):
    """明るさ 0..1 の画像（1=明るい=薄い）。肖像＋名前の帯。"""
    n = round(IMG / PX)
    face = Image.open(APP / f"assets/portraits/{pid}.jpg").convert("L")
    face = ImageOps.fit(face, (n, n), Image.LANCZOS)
    face = ImageOps.autocontrast(face, cutoff=1)
    band_px = round(BAND / PX)
    canvas = Image.new("L", (n, n + band_px), 255)
    canvas.paste(face, (0, 0))
    d = ImageDraw.Draw(canvas)
    big = ImageFont.truetype(MINCHO, round(6.2 / PX), index=MINCHO_BOLD)
    small = ImageFont.truetype(MINCHO, round(3.0 / PX), index=MINCHO_BOLD)
    d.text((n / 2, n + band_px * 0.40), name, font=big, fill=0, anchor="mm", stroke_width=NAME_STROKE, stroke_fill=0)
    d.text((n / 2, n + band_px * 0.82), era.replace(" – ", "–"), font=small, fill=60, anchor="mm")
    a = np.asarray(canvas, dtype=float) / 255.0
    return a[:, ::-1]  # 平らな面を前にするので左右を返す


def heightfield(a, z=None):
    """画像を厚さの面にした閉じた立体。x=横, y=縦（上が＋）, z=厚さ（z を渡せばそれを使う）。"""
    h, w = a.shape
    if z is None:
        z = T_MIN + (1.0 - a) * (T_MAX - T_MIN)
    xs = (np.arange(w) - (w - 1) / 2) * PX
    ys = ((h - 1) - np.arange(h)) * PX
    X, Y = np.meshgrid(xs, ys)
    top = np.stack([X, Y, z], -1).reshape(-1, 3)
    bot = np.stack([X, Y, np.zeros_like(z)], -1).reshape(-1, 3)
    v = np.vstack([top, bot])
    idx = np.arange(h * w).reshape(h, w)
    q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    f_top = np.vstack([q[:, [0, 2, 1]], q[:, [0, 3, 2]]])
    f_bot = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]) + h * w
    ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
    nxt = np.roll(ring, -1)
    off = h * w
    f_side = np.vstack([np.stack([ring, nxt, nxt + off], 1), np.stack([ring, nxt + off, ring + off], 1)])
    t = trimesh.Trimesh(v, np.vstack([f_top, f_bot, f_side]), process=True)
    trimesh.repair.fix_normals(t)
    assert t.is_watertight
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def panel(pid, name, era):
    a = picture(pid, name, era)
    relief = heightfield(a)
    ih = a.shape[0] * PX
    relief = relief.translate((0, FOOT + (H - FOOT - FRAME - ih) / 2, 0))
    outer = rounded_rect(W, H, 2.0).translate((0, H / 2))
    inner = rounded_rect(W - 2 * FRAME + 0.2, ih + 0.2, 0.8).translate((0, FOOT + ih / 2))
    frame = Manifold.extrude(outer - inner, FRAME_T)
    p = frame + relief
    # 立てる: 平らな面（z=0）を前（+y）、板の下の縁を床に
    return p.simplify(0.02).rotate((90, 0, 0)).rotate((0, 0, 90))  # A1 mini はベッドが前後に動くので、板の面を前後にそろえる


def stand():
    body = Manifold.extrude(rounded_rect(BASE_W, BASE_D, 4.0), BASE_H)
    slot = Manifold.cube((W + 0.6, SLOT, SLOT_DEPTH + 0.01), center=False).translate(
        (-(W + 0.6) / 2, -SLOT / 2 - 5.0, BASE_H - SLOT_DEPTH))
    mark = Manifold.extrude(tap_icon(12.0), 0.61).translate((0, 9.0, BASE_H - 0.6))
    return body - slot - mark - nfc_pocket(TAG_D, POCKET_BOTTOM, POCKET_TOP)


def glow(a, pid):
    """光にかざしたときの見え方の目安（厚さに応じて光が弱まる）。"""
    t = T_MIN + (1.0 - a[:, ::-1]) * (T_MAX - T_MIN)
    lum = np.exp(-1.6 * (t - T_MIN))
    rgb = np.stack([255 * lum, 214 * lum, 160 * lum], -1).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgb).resize((480, round(480 * a.shape[0] / a.shape[1]))).save(OUT / f"ijin-light-{pid}-glow.png")


def main(ids):
    table = people()
    for pid in ids:
        name, era = table[pid]
        print(f"— {name}")
        p = panel(pid, name, era)
        m = export(f"ijin-light-{pid}", {"base": p})
        preview(f"ijin-light-{pid}", m, elev=15, azim=-80)
        glow(picture(pid, name, era), pid)
    s = export("ijin-light-stand", {"base": stand()})
    preview("ijin-light-stand", s, elev=35, azim=-60)
    print(("台は一時停止なし（刷った後に裏へ貼る）" if POCKET_BOTTOM == 0 else f"台の一時停止: 高さ {POCKET_TOP:.1f}mm（{round(POCKET_TOP / 0.2)}層目）を印刷し終えたところ") + "。シール: " + ", ".join(URL.format(i) for i in ids))


if __name__ == "__main__":
    args = sys.argv[1:]
    main(sorted(people()) if args == ["--all"] else (args or ["socrates"]))
