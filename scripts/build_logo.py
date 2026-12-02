#!/usr/bin/env python3
"""SEADICE のロゴ（マーク＋文字）を assets/logo/ に SVG で書き出す。

文字は Unbounded の太さ800（Google Fonts・SIL OFL 1.1）を図形に変えて入れるので、字体が入っていない所でも崩れない。
字体のファイルは置いていないので、使うときに Google Fonts から落とす:
  curl -sSfL -o /tmp/Unbounded.ttf "https://github.com/google/fonts/raw/main/ofl/unbounded/Unbounded%5Bwght%5D.ttf"
  ~/.venv-kobo/bin/python scripts/build_logo.py /tmp/Unbounded.ttf

マークの形は assets/logo/seadice-mark.svg と同じ（2026-12-01 決定）。
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "assets" / "logo"
TEXT = "SEADICE"
WEIGHT = 800
TRACKING = 0.04          # 文字の間隔（em）
INK, BLUE, WHITE = "#0B1220", "#2F7BFF", "#FFFFFF"

# マーク（0〜240 の四角に置いた形）
MARK_UPPER = "M28 0H212A28 28 0 0 1 240 28V56H56V129H166V166H0V28A28 28 0 0 1 28 0Z"
MARK_LOWER = "M240 74V212A28 28 0 0 1 212 240H28A28 28 0 0 1 0 212V184H184V111H74V74Z"


def load(path):
    font = TTFont(path)
    if "fvar" in font:
        font = instantiateVariableFont(font, {"wght": WEIGHT})
    return font


def text_path(font, cap, x0, baseline):
    """TEXT を大文字の高さ cap にして、左端 x0・ベースライン baseline に置いた path の d と幅を返す。"""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    s = cap / font["OS/2"].sCapHeight
    track = TRACKING * font["head"].unitsPerEm
    d, x = [], 0.0
    for i, ch in enumerate(TEXT):
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, baseline)))
        d.append(pen.getCommands())
        x += gs[name].width + (track if i < len(TEXT) - 1 else 0)
    return " ".join(d), x * s


def mark(dx, dy, upper, lower, size=240):
    k = size / 240
    return (f'<g transform="translate({dx:.2f} {dy:.2f}) scale({k:.4f})">'
            f'<path fill="{upper}" d="{MARK_UPPER}"/><path fill="{lower}" d="{MARK_LOWER}"/></g>')


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">'
            f"<title>SEADICE</title>{body}</svg>\n")


def build(font):
    files = {}
    # 2色（白地用・黒地用）と1色（青・黒）。1色は地の色を選ばないので、アプリの起動画面・刻印・ハンコ用
    for suffix, text_c, up_c in (("", INK, INK), ("-reverse", WHITE, WHITE), ("-blue", BLUE, BLUE), ("-mono", INK, INK)):
        low_c = up_c if suffix in ("-blue", "-mono") else BLUE
        # 横並び: マーク 240、大文字の高さはマークの 0.40、すき間 64
        cap = 96
        d, tw = text_path(font, cap, 240 + 64, 120 + cap / 2)
        files[f"seadice-logo-horizontal{suffix}.svg"] = svg(240 + 64 + tw, 240,
            mark(0, 0, up_c, low_c) + f'<path fill="{text_c}" d="{d}"/>')
        # 縦並び: マークの下に文字。大文字の高さ 64、すき間 56
        cap = 64
        _, tw = text_path(font, cap, 0, 0)
        w = max(240, tw)
        d, _ = text_path(font, cap, (w - tw) / 2, 240 + 56 + cap)
        files[f"seadice-logo-stacked{suffix}.svg"] = svg(w, 240 + 56 + cap + 4,  # S・C の丸みが下に出る分 +4
           
            mark((w - 240) / 2, 0, up_c, low_c) + f'<path fill="{text_c}" d="{d}"/>')
        # 文字だけ（マークと並べられない細長い場所用）
        cap = 96
        d, tw = text_path(font, cap, 0, cap + 3)  # 丸みが上下に出る分 3 ずつ
        files[f"seadice-wordmark{suffix}.svg"] = svg(tw, cap + 6, f'<path fill="{text_c}" d="{d}"/>')
    return files


# ---- PNG のアイコン（字体は要らない）: python3 scripts/build_logo.py --icons ----
UPPER_POLY = [(0, 0), (240, 0), (240, 56), (56, 56), (56, 129), (166, 129), (166, 166), (0, 166)]
LOWER_POLY = [(240, 74), (240, 240), (0, 240), (0, 184), (184, 184), (184, 111), (74, 111), (74, 74)]
SITE = Path(__file__).resolve().parent.parent / "p"


def mark_png(size, bg=None, gap=WHITE, upper=INK, lower=BLUE, square=False, scale=1.0):
    """マークの PNG。bg=None なら外は透明。square=True は角を丸めない（OS が丸めるアイコン用）。
    scale<1 で余白をとる（Android のマスク用など）。すき間は gap の色で塗る。"""
    from PIL import Image, ImageChops, ImageDraw
    ss = 4
    n = size * ss
    m = int(round(n * scale))
    off = (n - m) // 2
    k = m / 240
    pt = lambda poly: [(off + x * k, off + y * k) for x, y in poly]

    def mask(fn):
        im = Image.new("L", (n, n), 0)
        fn(ImageDraw.Draw(im))
        return im

    box = (off, off, off + m - 1, off + m - 1)
    tile = mask(lambda d: d.rectangle(box, 255) if square else d.rounded_rectangle(box, 28 * k, 255))
    up = ImageChops.multiply(tile, mask(lambda d: d.polygon(pt(UPPER_POLY), 255)))
    lo = ImageChops.multiply(tile, mask(lambda d: d.polygon(pt(LOWER_POLY), 255)))
    img = Image.new("RGBA", (n, n), bg or (0, 0, 0, 0))
    if gap:
        img.paste(gap, mask=tile)
    img.paste(upper, mask=up)
    img.paste(lower, mask=lo)
    return img.resize((size, size), Image.LANCZOS)


ICONS = {
    # サイトのタブ（ファビコン）と PWA: 角は丸めて外は透明、すき間は白
    "favicon.png": dict(size=96),
    "icons/Icon-192.png": dict(size=192),
    "icons/Icon-512.png": dict(size=512),
    # iPhone のホーム画面・ストア用: 角は OS が丸めるので四角いまま
    "apple-touch-icon.png": dict(size=180, square=True),
    "icons/Icon-1024.png": dict(size=1024, square=True),
    # Android のマスク（丸く切られる）: 白地に 72% の大きさで置く
    "icons/Icon-maskable-192.png": dict(size=192, bg=WHITE, scale=0.72),
    "icons/Icon-maskable-512.png": dict(size=512, bg=WHITE, scale=0.72),
}


def icons():
    for name, opt in ICONS.items():
        f = SITE / name
        mark_png(**opt).save(f, optimize=True)
        print(f)
    # SNS（インスタ・X）のアイコン: 黒い丸の中に白＋青のマーク。サイトには置かず assets/logo に
    from PIL import Image, ImageDraw
    n = 1080
    sns = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    circle = Image.new("L", (n, n), 0)
    ImageDraw.Draw(circle).ellipse((0, 0, n - 1, n - 1), 255)
    sns.paste(INK, mask=circle)
    m = mark_png(n, gap=None, upper=WHITE, scale=0.56)
    sns.alpha_composite(m)
    sns.save(OUT / "seadice-sns-icon.png", optimize=True)
    print(OUT / "seadice-sns-icon.png")
    # 白い地に黒＋青のマーク（SNS の白い版・資料・印刷用）。丸く切られても欠けないよう 56% の大きさ
    for name, scale in (("seadice-sns-icon-white.png", 0.56), ("seadice-mark-on-white.png", 0.8)):
        mark_png(n, bg=WHITE, scale=scale).save(OUT / name, optimize=True)
        print(OUT / name)


if __name__ == "__main__":
    if sys.argv[1:] == ["--icons"]:
        icons()
        sys.exit()
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, body in build(load(sys.argv[1])).items():
        (OUT / name).write_text(body)
        print(OUT / name)
