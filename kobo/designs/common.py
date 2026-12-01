"""SEADICE 工房の設計で共通に使う部品: マーク・STL の書き出し・プレビュー画像。
必要なもの: pip install manifold3d numpy trimesh matplotlib"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

OUT = Path(__file__).resolve().parent / "out"
SEG = 180

# SEADICE のマーク（2026-12-01〜「Sで割れたタイル」。assets/logo/seadice-mark.svg と同じ図形。viewBox 0〜300、y は下向き）
# 角の丸い四角（30〜270・角の丸み28）が、直角の S のすき間（幅18）で上（黒）と下（青）に割れる
MARK_TILE = (240, 28)
MARK_UPPER = [(0, 0), (300, 0), (300, 86), (86, 86), (86, 159), (196, 159), (196, 196), (0, 196)]
MARK_LOWER = [(300, 104), (300, 300), (0, 300), (0, 214), (214, 214), (214, 141), (104, 141), (104, 104)]


def ccw(pts):
    """y を上向きにし、面積が正（反時計回り）になる並びにそろえる。"""
    p = [(x, -y) for x, y in pts]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))
    return p if area > 0 else p[::-1]


def mark_parts(size):
    """マークを一辺 size mm にした (外の四角, 上の部品, 下の部品) の断面を返す。中心は原点。"""
    tile = rounded_rect(MARK_TILE[0], MARK_TILE[0], MARK_TILE[1]).translate((150, -150))
    upper = CrossSection([ccw(MARK_UPPER)]) ^ tile
    lower = CrossSection([ccw(MARK_LOWER)]) ^ tile
    k = size / MARK_TILE[0]
    norm = lambda c: c.translate((-150, 150)).scale((k, k))
    return norm(tile), norm(upper), norm(lower)


def logo(width):
    """マークを幅 width mm にした (上の部品・黒, 下の部品・青) の断面を返す。中心は原点。
    すき間は何も置かないので、埋め込むと本体の色（白）が S に見える。"""
    _, upper, lower = mark_parts(width)
    return upper, lower


def tap_icon(width, arcs=3, line=None):
    """「かざす」の印（点と3本の弧）。幅 width mm、中心は原点。線の太さは幅の約1/9。"""
    import math
    line = line or width / 9
    span = math.radians(45)
    R = width * 0.62
    far = R * 3
    wedge = CrossSection([[(0, 0), (far * math.cos(span), -far * math.sin(span)), (far * math.cos(span), far * math.sin(span))]])
    out = CrossSection.circle(line * 0.9, 48)
    step = (R - line) / arcs
    for i in range(1, arcs + 1):
        r = line * 0.9 + step * i
        ring = CrossSection.circle(r, 96) - CrossSection.circle(r - line, 96)
        out = out + (ring ^ wedge)
    x0, y0, x1, y1 = out.bounds()
    return out.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))


def nfc_pocket(tag_d, bottom, top, clear=1.0):
    """NFCシールを入れるくぼみ（円柱）。top の層を印刷し終えたら一時停止して貼る。"""
    r = (tag_d + clear) / 2
    return Manifold.cylinder(top - bottom, r, r, SEG).translate((0, 0, bottom))


def rounded_rect(w, h, r):
    """角の丸い長方形の断面（中心は原点）。"""
    return CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, JoinType.Round, circular_segments=48)


def to_trimesh(m):
    mesh = m.to_mesh()
    v, f = np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)
    t = trimesh.Trimesh(v, f, process=True)
    if not t.is_watertight:  # 近い点をまとめると穴があく細かい形（2色に分けたカードなど）はそのまま使う
        t = trimesh.Trimesh(v, f, process=False)
    return t


def export(name, parts):
    """parts = {"base": Manifold, ...}。部品ごとに STL を書き、体積と重さの目安を出す。"""
    OUT.mkdir(parents=True, exist_ok=True)
    meshes = {}
    for part, m in parts.items():
        t = to_trimesh(m)
        assert t.is_watertight, f"{name}-{part} が閉じていない"
        f = OUT / (f"{name}.stl" if len(parts) == 1 else f"{name}-{part}.stl")
        t.export(f)
        meshes[part] = t
        lo, hi = t.bounds
        size = " × ".join(f"{v:.1f}" for v in hi - lo)
        print(f"{f.name:24s} {size} mm  体積 {t.volume / 1000:.2f} cm3（中身100%で PLA 約{t.volume / 1000 * 1.24:.1f} g）")
    return meshes


COLORS = {"base": "#f2f2f2", "lines": "#262626", "dots": "#2F7BFF", "gray": "#9aa3ad"}


def preview(name, meshes, elev=30, azim=-60, colors=None):
    """3D の見た目を out/{name}.png に描く（外部ソフト不要）。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    colors = {**COLORS, **(colors or {})}
    fig = plt.figure(figsize=(6, 6), facecolor="#d9dde3")
    ax = fig.add_subplot(projection="3d", facecolor="#d9dde3")
    light = np.array([0.4, -0.6, 1.0])
    light /= np.linalg.norm(light)
    allv, tris, fcs = [], [], []
    for part, t in meshes.items():
        tri = t.vertices[t.faces]
        n = np.nan_to_num(t.face_normals)
        shade = np.clip(n @ light, 0.0, 1.0) * 0.65 + 0.35
        rgb = np.array(matplotlib.colors.to_rgb(colors.get(part, colors["base"])))
        tris.append(tri)
        fcs.extend(rgb * s for s in shade)
        allv.append(t.vertices)
    # 部品ごとに分けると重なり順が崩れて埋め込みの色が隠れるので、1つにまとめて奥から描く
    ax.add_collection3d(Poly3DCollection(np.vstack(tris), facecolors=fcs, linewidths=0))
    v = np.vstack(allv)
    c = (v.max(0) + v.min(0)) / 2
    r = (v.max(0) - v.min(0)).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev, azim)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(OUT / f"{name}.png", dpi=90, facecolor="#d9dde3")
    plt.close(fig)


def draw(name, layers, title=""):
    """断面の図を out/{name}.png に描く。layers = [(CrossSection, 色), ...]。上から・横から見た正確な形。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as P
    plt.rcParams["font.family"] = "Hiragino Sans"
    fig, ax = plt.subplots(figsize=(6, 6), facecolor="#d9dde3")
    for cs, col in layers:
        polys = [np.array(p) for p in cs.to_polygons()]
        if not polys:
            continue
        verts = np.concatenate([np.vstack([p, p[:1]]) for p in polys])
        codes = []
        for p in polys:
            codes += [P.MOVETO] + [P.LINETO] * (len(p) - 1) + [P.CLOSEPOLY]
        ax.add_patch(PathPatch(P(verts, codes), fc=COLORS.get(col, col), ec="#555", lw=0.6))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.margins(0.08)
    ax.tick_params(labelsize=8, colors="#555")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(color="#c5cad1", lw=0.5)
    ax.set_title(title, fontsize=12)
    plt.tight_layout()
    plt.savefig(OUT / f"{name}.png", dpi=80, facecolor="#d9dde3")
    plt.close(fig)


__all__ = ["CrossSection", "Manifold", "JoinType", "logo", "mark_parts", "tap_icon", "nfc_pocket", "rounded_rect", "export", "preview", "draw", "SEG", "OUT"]
