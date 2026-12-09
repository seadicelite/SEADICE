"""ダビデ像（ミケランジェロ）の置物: Scan the World の3Dスキャンを縮め、3つに分けて刷って組み立てる。

使い方: ~/.venv-kobo/bin/python kobo/designs/david.py [像の高さmm] [--one-piece] [--scan-base]   （省略時 150mm）
- 組み立て式（ふつう）: 横に2か所で切り、①脚と台 ②腰 ③上半身（切り口を下）の3つ。どれも立てて刷る
  一体のまま刷ると、持ち上げた左ひじ（高さの約2/3）と右手が宙に浮き、長い木の支えがぐらついて腕が崩れる。
  上の切り口は左ひじのいちばん下に合わせてあり、ひじも右の二の腕も切り口から立ち上がる。
  腰の右腕は、手が太ももにつながっているところから上へ伸びる。
- 左手の指先は肩の前で皿から15〜20mm浮き、真下に何もない。細い木の支えでは揺れるので、皿から立つ支えの棒を像に足す
  （下に円盤、指にふれる先は細い。刷ったあと折り取る）。皿まで何もない浮いた所は自動で見つけて棒を立てる。残りの小さな支えは木の枝まかせ
- ピンは下のパーツの切り口に上向きにくっついている（①の上に2本、②の上に2本）。上のパーツの穴に差して①→②→③と重ねる
  少しきつめ（ゆるければ瞬間接着剤を1滴）。HOLE_CLEAR で調整
- 3つが A1 mini の皿（180mm角）に並ぶときは1枚の 3MF、入らない大きさのときはパーツごとの 3MF
- --one-piece で前の一体型（右手・左ひじに木の支え。高さ180mmまで）。--scan-base は一体型で元の台座のまま
- 元データ: Wikimedia Commons「File:David (Michelangelo).stl」（Scan the World、CC BY-SA 4.0）
  初回だけ ~/.cache/kobo/david.stl に落とす（約60MB・高さ395mm・約120万面・閉じた形）
- 売るときは「3D scan: Scan the World (MyMiniFactory) / CC BY-SA 4.0」を添える。形を変えたデータを配るなら同じ CC BY-SA で
- 白 PLA 1色・0.12mm・木の枝の支え。一時停止なし
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, Mesh

from common import OUT

CUT = 0.04          # スキャンの台座の板（高さの4%。150mm で6mm）をここで切る
PLINTH_H = 10.0     # 台の高さ（150mm のとき。像に比例）
SINK = 1.5          # 台の上面に像を沈める（足元の岩の切り口を隠す）
CHAMFER = 1.0
MARGIN = 3.5        # 足元の岩のはしから台のふちまで

# 切る高さ（元のスキャンを150mmにしたときの高さ。像の大きさに比例）
CUT_LEGS = 57.0     # 両ひざの上。右手の指先（58）より下で、脚の断面は2つだけ
CUT_CHEST = 100.5   # 左ひじのいちばん下（99.5）のすぐ上。ひじの先を1mmだけ平らにして上半身の切り口に乗せる
PIN_DEPTH = 5.0     # 穴の深さ（150mm のとき）。ピンはこれより0.5mm短い
PIN_MAX = 4.0       # ピンの太さの上限（150mm のとき）
PIN_MIN = 2.0       # これより細くしか入らない断面はピンなし（接着）
WALL = 1.2          # ピンの穴のまわりに残す壁
HOLE_CLEAR = 0.25   # 穴をピンより太くする量（直径）
GAP = 6.0           # 皿に並べるときのすきま
PROP_D = 2.0        # 支えの棒の太さ（150mm のとき）
PROP_TIP = 0.8      # 指にふれる先の太さ（ここで折り取る）
PROP_MIN_Z = 5.0    # これより低い浮きは木の枝の支えで足りる
PROP_MIN_AREA = 0.1 # これより小さい浮きは木の枝まかせ（指先は最初の層で0.25mm²ほど）
BED = 175.0         # A1 mini の皿（180mm）から少し引いた使える幅

URL = "https://upload.wikimedia.org/wikipedia/commons/4/4d/David_%28Michelangelo%29.stl"
CACHE = Path.home() / ".cache/kobo/david.stl"
ROOT = Path(__file__).resolve().parents[2]
PROCESS = ["--process", "0.12mm Fine @BBL A1M", "--set", "enable_support=1", "--set", "support_type=tree(auto)",
           "--set", "wall_loops=3", "--set", "brim_type=no_brim"]


def load(height):
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(URL, headers={"User-Agent": "kobo-script/1.0"})
        CACHE.write_bytes(urllib.request.urlopen(req).read())
    m = trimesh.load(CACHE)
    m.apply_scale(height / m.extents[2])
    m.apply_translation(-m.bounds[0])
    return m


def to_manifold(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def to_trimesh(man):
    out = man.to_mesh()
    return trimesh.Trimesh(out.vert_properties[:, :3], out.tri_verts)


def to_bed(man):
    """皿の上（z=0）に置き、xy の左下を原点に。"""
    (x0, y0, z0, *_) = man.bounding_box()
    return man.translate((-x0, -y0, -z0))


def main(height=150.0):
    m = load(height)
    if "--one-piece" in sys.argv:
        return one_piece(m, height)
    k = height / 150.0
    body = to_manifold(m)
    cut = CUT * height
    body = body.trim_by_plane((0, 0, 1), cut)
    z1, z2 = CUT_LEGS * k, CUT_CHEST * k

    legs = body.trim_by_plane((0, 0, -1), -z1)
    hips = drop_crumbs(body.trim_by_plane((0, 0, 1), z1).trim_by_plane((0, 0, -1), -z2))
    top = body.trim_by_plane((0, 0, 1), z2)

    # 継ぎ目ごとに、下のパーツへ上向きのピンを足し、上のパーツに穴をあける
    depth = PIN_DEPTH * k
    for z, lo, hi in ((z1, "legs", "hips"), (z2, "hips", "top")):
        ps = {"legs": legs, "hips": hips, "top": top}
        for x, y, d in pin_spots(ps[lo].slice(z - 0.05), k):
            ps[lo] = ps[lo] + pin(d, depth - 0.5).translate((x, y, z - 0.01))
            ps[hi] = ps[hi] - Manifold.cylinder(depth + 0.01, (d + HOLE_CLEAR) / 2, circular_segments=32).translate((x, y, z - 0.01))
            print(f"  ピン ⌀{d:.1f} × {depth - 0.5:.1f}mm  高さ {z:.1f}mm  ({x:.1f}, {y:.1f})")
        legs, hips, top = ps["legs"], ps["hips"], ps["top"]

    legs = plinth(legs, k, cut)
    parts = [("1-legs", to_bed(legs)), ("2-hips", to_bed(hips)), ("3-top", to_bed(top))]
    parts = [(tag, props(p, k, tag)) for tag, p in parts]

    name = f"david-{round(height)}-kit"
    plate = layout([p for _, p in parts])
    if plate is not None:
        export(name, plate)
    else:
        print("  皿に並びきらないので、パーツごとに分けます")
        for tag, p in parts:
            export(f"{name}-{tag}", p)


def drop_crumbs(man, keep=0.02):
    """切ったあとに残る小さなかけら（左ひじの先など）を捨てる。"""
    pieces = man.decompose()
    big = max(p.volume() for p in pieces)
    return Manifold.batch_boolean([p for p in pieces if p.volume() > keep * big], __import__("manifold3d").OpType.Add)


def props(man, k, tag):
    """皿まで何もない宙に浮く所（左手の指先）を見つけ、皿から支えの棒を立てる。"""
    step, prev, spots = 0.2, None, []
    top = man.bounding_box()[5]
    for z in np.arange(0.1, top, step):
        cs = man.slice(z)
        if prev is not None and z > PROP_MIN_Z * k:
            for isl in cs.decompose():
                if isl.area() < PROP_MIN_AREA or (isl - prev).area() < isl.area() - 1e-3:
                    continue   # 下の層とつながっている
                x0, y0, x1, y1 = isl.bounds()
                x, y = (x0 + x1) / 2, (y0 + y1) / 2
                probe = CrossSection.circle(0.4).translate((x, y))
                if any((man.slice(zz) ^ probe).area() > 0.01 for zz in np.arange(z - 0.5, 0.1, -0.5)):
                    continue   # 下に像がある（短い木の支えで足りる）
                if all(np.hypot(x - sx, y - sy) > PROP_D * k for sx, sy, _ in spots):
                    spots.append((x, y, z))
        prev = cs
    d = PROP_D * k
    for x, y, z in spots:
        foot = Manifold.cylinder(0.6, d * 1.5, d, circular_segments=24)
        col = Manifold.cylinder(z - 1.0, d / 2, circular_segments=16)
        tip = Manifold.cylinder(1.4, d / 2, PROP_TIP / 2, circular_segments=16).translate((0, 0, z - 1.0))
        man = man + (foot + col + tip).translate((x, y, 0))
        print(f"  支えの棒 {tag}: 高さ {z:.1f}mm  ({x:.1f}, {y:.1f})")
    return man


def pin_spots(section, k):
    """断面の島ごとに、いちばん奥まった点とそこに入るピンの太さ。細すぎる島（ひじの先など）は飛ばす。"""
    spots = []
    for island in section.decompose():
        s, step, inner = 0.0, 0.2, island
        while True:
            nxt = island.offset(-(s + step), JoinType.Round)
            if nxt.is_empty() or nxt.area() < 1e-3:
                break
            s, inner = s + step, nxt
        d = min(PIN_MAX * k, 2 * (s - WALL))
        d = np.floor(d * 2) / 2
        if d < PIN_MIN:
            continue
        core = max(inner.decompose(), key=lambda c: c.area())
        x0, y0, x1, y1 = core.bounds()
        spots.append(((x0 + x1) / 2, (y0 + y1) / 2, d))
    return spots


def pin(d, length):
    """切り口から上へ伸びるピン。先を少し細くして差しやすく。"""
    c = 0.4
    body = Manifold.cylinder(length - c, d / 2, circular_segments=32)
    tip = Manifold.cylinder(c, d / 2, d / 2 - c, circular_segments=32).translate((0, 0, length - c))
    return body + tip


def layout(parts):
    """パーツを左から並べる。皿に入らなければ None。"""
    placed, x = [], 0.0
    for p in parts:
        x0, y0, _, x1, y1, _ = p.bounding_box()
        placed.append(p.translate((x - x0, -y0, 0)))
        x += (x1 - x0) + GAP
    allm = Manifold.batch_boolean(placed, __import__("manifold3d").OpType.Add)
    x0, y0, _, x1, y1, _ = allm.bounding_box()
    if x1 - x0 > BED or y1 - y0 > BED:
        return None
    return allm


def export(name, man):
    t = to_trimesh(man)
    stl = OUT / f"{name}.stl"
    t.export(stl)
    print(f"{stl.name}  {' × '.join(f'{v:.1f}' for v in t.extents)} mm")
    subprocess.run(["python3", str(ROOT / "kobo/make_3mf.py"), str(OUT / f"{name}.3mf"), f"{stl}:#FFFFFF", *PROCESS],
                   check=True)


def one_piece(m, height):
    name = f"david-{round(height)}"
    if "--scan-base" in sys.argv:
        name += "-scan"
        man = to_manifold(m)
    else:
        cut = CUT * height
        man = plinth(to_manifold(m).trim_by_plane((0, 0, 1), cut), height / 150.0, cut)
    export(name, to_bed(man))


def plinth(body, k, cut):
    """スキャンの台座を切ったあとの像（下の切り口が z=cut）を、正方形の台に乗せる。"""
    x0, y0, x1, y1 = body.slice(cut + 0.05).bounds()
    side = max(x1 - x0, y1 - y0) + 2 * MARGIN * k
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    h, c = PLINTH_H * k, CHAMFER * k
    lower = Manifold.cube((side, side, h - c)).translate((-side / 2, -side / 2, 0))
    # 上のふちを面取り（下が side、上が side-2c の台形）
    top = Manifold.extrude(CrossSection.square((side, side), center=True), c,
                           scale_top=((side - 2 * c) / side, (side - 2 * c) / side)).translate((0, 0, h - c))
    base = (lower + top).translate((cx, cy, 0))
    return base + body.translate((0, 0, h - SINK * k - cut))


if __name__ == "__main__":
    nums = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(float(nums[0]) if nums else 150.0)
