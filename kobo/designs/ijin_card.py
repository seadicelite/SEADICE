"""IJIN の名刺（コレクションカード）: 偉人からもらう、超極薄のカード。光にかざすと肖像が浮かぶ。NFC なし。

使い方: ~/.venv-kobo/bin/python kobo/designs/ijin_card.py [偉人のid ...]   （省略時 socrates、--all で26人＋一覧の図）
- 縦 55 × 91mm、厚さ 0.8〜1.6mm。白の PLA 1色・一時停止なし
- 寝かせて（凸凹の面が上＝表）、積層ピッチ0.08mm・中身100%。はがすときはプレートを曲げる
- 集めたくなる作り: 通し番号 No.01〜26（アプリの並び順）・全員同じアーチ窓と二重の枠・欧文の名前
- 肖像は厚さ0.6〜1.6mm で明暗、地0.8mm、線と文字1.6mm（光がなくても浮き彫りで読める）
- 文字は3.2mm以上・線は0.6mm（小さい文字は印刷でつぶれた。時代と「/ 26」はなし、名前は姓だけ）
"""
import sys
import unicodedata

import numpy as np
from manifold3d import Manifold
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

from common import OUT, export, rounded_rect
from ijin_light import APP, MINCHO, PX, heightfield

SERIF = "/System/Library/Fonts/Optima.ttc"   # ExtraBlack（index=4）。Bold でも細い所が4割0.6mm未満で欠けた
GOTHIC = "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc"   # W6 は線がほぼ全部0.6mm未満だった

CW, CH = 55.0, 91.0
T_LO, T_HI, T_BG = 0.6, 1.6, 0.8
LINE = 0.6                      # 枠・線の太さ（ノズル0.4mmで出る太さ）
WX0, WX1, WY0, WY1 = 7.0, 48.0, 11.0, 59.0   # アーチ窓（上が半円）
BLACK = "--black" in sys.argv   # 文字と枠だけ黒（白＋黒の2部品）
NAME_STYLE = "latin"   # "latin"＝欧文＋日本語、"kana"＝日本語だけ大きく
LATIN = {"confucius": "Confucius", "laozi": "Laozi", "kenko": "Yoshida Kenkō",
         "ryoma": "Sakamoto Ryōma", "soseki": "Natsume Sōseki"}


def people():
    import re
    src = (APP / "lib/main.dart").read_text()
    pat = r"id: '(\w+)',\s*name: '([^']+)',\s*reading: '([^']*)',\s*oneLiner: '[^']+',\s*era: '([^']+)'"
    return [(m.group(1), m.group(2), LATIN.get(m.group(1), m.group(3)), m.group(4)) for m in re.finditer(pat, src)]


SHORT_LATIN = {"davinci": "da Vinci", "marcus": "Aurelius"}


ENGLISH = {"socrates", "plato", "aristotle", "epictetus", "epicurus"}   # ギリシャ語読みでなく英語のつづり
NAME_MM, NAME_SP, NAME_W = 4.6, 0.35, 41.5   # 名前は全員同じ大きさ（ExtraBlack は幅が広い）。内枠との余白2.7mm以上


def short_latin(pid, latin):
    """欧文は姓だけ。アクセント記号は外す（PLÁTON → PLATO）。"""
    t = pid.capitalize() if pid in ENGLISH else SHORT_LATIN.get(pid, latin.split()[-1])
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))


def short_name(name):
    """長い日本語名は最後の部分だけ（ヘンリー・デイヴィッド・ソロー → ソロー）。"""
    return name.split("・")[-1] if len(name) > 9 else name


def p(v):
    return v / PX


def font(path, size_mm):
    return ImageFont.truetype(path, round(p(size_mm)), index=4 if path == SERIF else 0)


def fit(draw, text, path, size_mm, max_w, spacing=0.0):
    s = size_mm
    while True:
        f = font(path, s)
        w = draw.textlength(text, font=f) * PX + spacing * (len(text) - 1)
        if w <= max_w or s < 3.2:
            return f
        s -= 0.1


def spaced(d, cx, cy, text, font, spacing):
    """字間をあけて中央に書く（mm）。"""
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + p(spacing) * (len(text) - 1)
    x = cx - total / 2
    for c, w in zip(text, widths):
        d.text((x, cy), c, font=font, fill=0, anchor="lm")
        x += w + p(spacing)


def arch(d, inset, width):
    r = (WX1 - WX0) / 2 - inset
    cx, top = (WX0 + WX1) / 2, WY0 + inset
    box = [p(cx - r), p(top), p(cx + r), p(top + 2 * r)]
    w = round(p(width))
    d.arc(box, 180, 360, fill=0, width=w)
    d.line([(p(cx - r) + w / 2, p(top + r)), (p(cx - r) + w / 2, p(WY1 - inset))], fill=0, width=w)
    d.line([(p(cx + r) - w / 2, p(top + r)), (p(cx + r) - w / 2, p(WY1 - inset))], fill=0, width=w)
    d.line([(p(cx - r), p(WY1 - inset) - w / 2), (p(cx + r), p(WY1 - inset) - w / 2)], fill=0, width=w)


def picture(no, total, pid, name, latin, era):
    """厚さの表（mm）。行0がカードの上。"""
    W, H = round(p(CW)), round(p(CH))
    ink = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(ink)
    cx = p(CW / 2)
    lw = round(p(LINE))
    # 二重の枠
    d.rounded_rectangle([p(2.0), p(2.0), W - p(2.0), H - p(2.0)], radius=p(2.0), outline=0, width=lw)
    d.rounded_rectangle([p(3.4), p(3.4), W - p(3.4), H - p(3.4)], radius=p(1.2), outline=0, width=lw)
    # 上の段: 番号と IJIN
    lat = Image.new("L", (W, H), 255)   # 名前のローマ字は別の層に書いて、あとで線を太らせる（番号は穴がつぶれるので太らせない）
    ld = ImageDraw.Draw(lat)
    top = font(SERIF, 4.4)   # 小さい文字は印刷でつぶれるので 3.2mm 未満の文字は置かない
    d.text((p(WX0 - 1.0), p(7.0)), f"No.{no:02d}", font=top, fill=0, anchor="lm")
    d.text((p(WX1 + 1.0), p(7.0)), "IJIN", font=top, fill=0, anchor="rm")
    # 肖像（アーチの中）
    r = (WX1 - WX0) / 2
    face = Image.open(APP / f"assets/portraits/{pid}.jpg").convert("L")
    size = (round(p(WX1 - WX0)), round(p(WY1 - WY0)))
    face = ImageOps.autocontrast(ImageOps.fit(face, size, Image.LANCZOS, centering=(0.5, 0.3)), cutoff=1)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.pieslice([p(WX0), p(WY0), p(WX1), p(WY0 + 2 * r)], 180, 360, fill=255)
    md.rectangle([p(WX0), p(WY0 + r), p(WX1), p(WY1)], fill=255)
    arch(d, 0, LINE)
    arch(d, -1.5, LINE)
    # 名前
    d.line([(cx - p(5), p(63.5)), (cx + p(5), p(63.5))], fill=0, width=lw)
    d.regular_polygon((cx, p(63.5), p(1.1)), 4, fill=0)
    # Optima には Ō・Ē などの長音記号がないので外す（á・é はある）
    jp = short_name(name)
    if NAME_STYLE == "kana":   # 日本語の名前だけを大きく1行
        d.text((cx, p(77.0)), jp, font=fit(d, jp, GOTHIC, 6.5, WX1 - WX0 + 2), fill=0, anchor="mm")
    else:                      # 欧文（姓）＋日本語
        up = short_latin(pid, latin).upper()
        f = font(SERIF, NAME_MM)
        sp = NAME_SP   # 長い名前は字間だけ詰める（大きさはそろえたまま）
        while sp > 0 and d.textlength(up, font=f) * PX + sp * (len(up) - 1) > NAME_W:
            sp = round(sp - 0.05, 2)
        spaced(ld, cx, p(70.4), up, f, sp)
        d.text((cx, p(79.8)), jp, font=fit(d, jp, GOTHIC, 5.2, NAME_W), fill=0, anchor="mm")   # W8・5.2mm（長い名前だけ縮む）

    # ローマ字の線を片側1画素（0.125mm）太らせる。0.45mm未満の細い所が約4割→約1%
    ink = ImageChops.darker(ink, lat.filter(ImageFilter.MinFilter(3)))
    z = T_BG + (1.0 - np.asarray(ink, float) / 255.0) * (T_HI - T_BG)
    fz = np.full((H, W), T_BG)
    fz[round(p(WY0)):round(p(WY0)) + size[1], round(p(WX0)):round(p(WX0)) + size[0]] = \
        T_LO + (1.0 - np.asarray(face, float) / 255.0) * (T_HI - T_LO)
    m = np.asarray(mask) > 127
    z[m] = np.maximum(fz[m], z[m])
    picture.ink = (np.asarray(ink) < 128) & ~m   # 文字・枠（肖像の外）
    return z


def card(z):
    body = heightfield(z, z).translate(((z.shape[1] - 1) * PX / 2, 0, 0))
    outline = Manifold.extrude(rounded_rect(CW - 0.4, CH - 0.4, 2.5).translate((CW / 2, CH / 2)), T_HI + 1)
    return (body ^ outline).simplify(0.02)  # 0.02mm（積層0.08mmの1/4）まで面をまとめる。63MB→約6.5MB


BLACK_TOP = 0.32   # 黒にする上の厚さ（0.08mm×4層）。色替えはこの4層だけ


def black_part(body, z):
    """文字と枠の上 BLACK_TOP だけを黒の部品にする。返り値 (白, 黒)。"""
    from contourpy import contour_generator
    from manifold3d import CrossSection, FillRule
    h = z.shape[0]
    mk = np.pad(picture.ink.astype(float), 1)
    polys = [[((x - 1) * PX, (h - 1 - (y - 1)) * PX) for x, y in ln]
             for ln in contour_generator(z=mk).lines(0.5) if len(ln) > 4]
    cs = CrossSection(polys, FillRule.EvenOdd).simplify(0.02)
    slab = Manifold.extrude(cs, BLACK_TOP + 0.5).translate((0, 0, T_HI - BLACK_TOP))
    ink = body ^ slab
    return body - ink, ink


def glow_img(z):
    lum = np.exp(-1.6 * (z - T_LO))
    rgb = np.stack([255 * lum, 214 * lum, 160 * lum], -1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb).resize((330, 546), Image.LANCZOS)


def main(ids, sheet=False):
    ppl = people()
    total = len(ppl)
    imgs = []
    for no, (pid, name, latin, era) in enumerate(ppl, 1):
        if pid not in ids:
            continue
        z = picture(no, total, pid, name, latin, era)
        g = glow_img(z)
        g.save(OUT / f"ijin-card-{pid}-glow.png")
        imgs.append(g)
        if BLACK:
            white, black = black_part(card(z), z)
            export(f"ijin-card-{pid}", {"base": white, "ink": black})
            Image.fromarray(np.where(picture.ink, 30, 0).astype(np.uint8)).save(OUT / f"ijin-card-{pid}-ink.png")
        else:
            export(f"ijin-card-{pid}", {"base": card(z)})
    if sheet and imgs:
        cols = 7
        rows = (len(imgs) + cols - 1) // cols
        s = Image.new("RGB", (cols * 340 + 10, rows * 556 + 10), "#05050C")
        for i, g in enumerate(imgs):
            s.paste(g, (10 + (i % cols) * 340, 10 + (i // cols) * 556))
        s.save(OUT / "ijin-card-all.png")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--black"]
    if a == ["--all"]:
        main([x[0] for x in people()], sheet=True)
    elif a == ["--preview"]:   # STL を書かず、全員の見え方の図だけ
        ppl = people()
        imgs = []
        for no, (pid, name, latin, era) in enumerate(ppl, 1):
            imgs.append(glow_img(picture(no, len(ppl), pid, name, latin, era)))
        cols = 7
        s = Image.new("RGB", (cols * 340 + 10, 4 * 556 + 10), "#05050C")
        for i, g in enumerate(imgs):
            s.paste(g, (10 + (i % cols) * 340, 10 + (i // cols) * 556))
        s.save(OUT / "ijin-card-all.png")
    else:
        main(a or ["socrates"])
