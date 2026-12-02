#!/usr/bin/env python3
"""SEADICE の立体文字（2色）。~/.venv-kobo/bin/python kobo/designs/word_art.py

ロゴの文字（Unbounded・assets/logo/seadice-wordmark.svg と同じ形）に奥行きをつけて、机に立てて飾る。
文字の下を細い線でつなぎ、1つの物としてそのまま立つ（S・C の丸い底も平らになる）。
部品: face（表の色・下の3層）/ body（横と奥）
印刷: 表を下に寝かせて刷る。表の色は最初の3層だけなので色替えは1回（AMS lite で一時停止なし）。
"""
import re
from pathlib import Path

from common import CrossSection, draw, export, preview
from manifold3d import FillRule

SVG = Path(__file__).resolve().parents[2] / "assets/logo/seadice-wordmark.svg"
WORD_W = 150.0    # 文字の幅（A1 mini は18cm角まで）
DEPTH = 12.0      # 奥行き（立てたときの厚み）
FACE = 0.6        # 表の色の厚さ（0.2mm × 3層）
FILL = FillRule.NonZero  # 文字の図形は重ねて描かれているので、偶奇でなく非ゼロで塗る
BAR = 1.6         # 文字の下をつなぐ線の高さ（立てたときの床に接する所）


def svg_word(width=None):
    """ワードマーク全体の断面（幅 width mm）。"""
    return CrossSection(svg_polys(width or WORD_W), FILL)


def svg_letters(width):
    """ワードマークを1文字ずつの断面に分ける（左から S・E・A・D・I・C・E）。"""
    groups = []
    for p in svg_polys(width):
        x0, x1 = min(x for x, _ in p), max(x for x, _ in p)
        for g in groups:
            if x0 < g[1] and x1 > g[0]:
                g[0], g[1] = min(g[0], x0), max(g[1], x1)
                g[2].append(p)
                break
        else:
            groups.append([x0, x1, [p]])
    groups.sort(key=lambda g: g[0])
    return [CrossSection(g[2], FILL) for g in groups]


def svg_polys(width):
    """ワードマークの SVG パス（M・L・H・V・Q・Z の絶対座標だけ）を多角形にする。y は上向き。"""
    text = SVG.read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', text).group(1).split()]
    d = re.search(r' d="([^"]+)"', text).group(1)
    tokens = re.findall(r"[MLHVQZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
    polys, cur, i, cmd, pos = [], [], 0, None, (0.0, 0.0)
    num = lambda: float(tokens[i])
    while i < len(tokens):
        t = tokens[i]
        if t in "MLHVQZ":
            cmd = t
            i += 1
            if t == "Z":
                if cur:
                    polys.append(cur)
                cur = []
            continue
        if cmd == "M":
            if cur:
                polys.append(cur)
            pos = (num(), float(tokens[i + 1])); i += 2
            cur = [pos]; cmd = "L"
        elif cmd == "L":
            pos = (num(), float(tokens[i + 1])); i += 2; cur.append(pos)
        elif cmd == "H":
            pos = (num(), pos[1]); i += 1; cur.append(pos)
        elif cmd == "V":
            pos = (pos[0], num()); i += 1; cur.append(pos)
        elif cmd == "Q":
            c = (num(), float(tokens[i + 1])); e = (float(tokens[i + 2]), float(tokens[i + 3])); i += 4
            for k in range(1, 9):
                s = k / 8
                cur.append(((1 - s) ** 2 * pos[0] + 2 * (1 - s) * s * c[0] + s * s * e[0],
                            (1 - s) ** 2 * pos[1] + 2 * (1 - s) * s * c[1] + s * s * e[1]))
            pos = e
    if cur:
        polys.append(cur)
    k = width / vb[2]
    polys = [[((x - vb[2] / 2) * k, -(y - vb[3] / 2) * k) for x, y in p] for p in polys]
    return polys


def build():
    word = svg_word()
    x0, y0, x1, y1 = word.bounds()
    # 表を下に刷るので、下から見て正しく読めるよう左右を反転しておく
    word = word.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).mirror((1, 0))
    w, h = x1 - x0, y1 - y0
    # 文字の下をつなぐ線（S・C の丸い底から一番下まで）
    bar = CrossSection.square((w - 1.0, BAR)).translate((-w / 2 + 0.5, -h / 2))
    shape = word + bar
    face = shape.extrude(FACE)
    body = shape.extrude(DEPTH - FACE).translate((0, 0, FACE))
    return {"face": face, "body": body}, shape


if __name__ == "__main__":
    parts, shape = build()
    meshes = export("word-art", parts)
    # 刷る向き（表が下）のままだと表が見えないので、プレビューは立てた向きにする
    stood = {}
    for k, v in meshes.items():
        m = v.copy()
        m.apply_transform([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])  # 表（z=0）を手前に立てる
        stood[k] = m
    preview("word-art", stood, elev=20, azim=-60, colors={"face": "#0B1220", "body": "#f2f2f2"})
    draw("word-art-front", [(shape.mirror((1, 0)), "#0B1220")], f"正面 幅{WORD_W:.0f}mm・奥行き{DEPTH:.0f}mm（表を下に刷る）")
