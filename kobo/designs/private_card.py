#!/usr/bin/env python3
"""私用の名刺（超薄型・白＋黒＋青）。~/.venv-kobo/bin/python kobo/designs/private_card.py

名前・電話・LINE の QR は private_card.json から読む（json も書き出しも .gitignore 済み・公開しない）。
  {"name": "…", "phone": "…", "line_url": "https://line.me/ti/p/…"}
左上に小さくマーク＋SEADICE、左に名前と電話、右に LINE の QR。大きさ・厚さ・刷り方は seadice_card.py と同じ。
部品: base（白い本体）/ black（上2層の黒い地・ダーク）または黒の文字（--light）/ blue（マークの下）
印刷前に out/private-card.png の QR をスマホで読んで、LINE の友だち追加が開くか確かめる。
"""
import json
from pathlib import Path

import segno

from common import CrossSection, draw, export, mark_parts, rounded_rect
from seadice_card import CH, CR, CW, INK, text_cs

BOTH_BLACK = "--white-back" not in __import__("sys").argv   # 既定は両面黒（裏も黒）。--white-back で裏が白・0.32mm
T = 0.56 if BOTH_BLACK else 0.32   # 両面黒: 裏の黒0.24＋白4層0.32（白が透けて灰色にならない厚さ）。裏白: 1層目0.16（白）＋黒2層
BACK = 0.24                        # 裏の黒（1層目0.16＋0.08）。光にかざしても白い文字が透けない厚さ。「最初の層の高さ」は0.16
from word_art import svg_word

CONF = json.loads((Path(__file__).resolve().parent / "private_card.json").read_text())
PAD = 7.0          # 左右のふち（上下は QR のかたまりで決まる）
QR = 29.0          # QR の黒白の部分（29マスで1マス約1.0mm）
LABEL_H, LABEL_GAP = 3.2, 2.5   # QR の上の「LINE」
MARK = 9.0
WORD_W = 30.0
NAME_H = 6.0       # 名前の大文字の高さ基準（漢字はこれより少し大きく出る）
NAME_GAP = 3.0     # 名前と電話のすき間
PHONE_H = 3.4
DARK = "--light" not in __import__("sys").argv   # 既定はダーク（地が黒・文字が白）。--light で白地
TILE_PAD, TILE_R = 2.6, 2.0   # ダークの QR の白いタイル（まわりの白＝読み取りの余白）


def qr_cs(url, size):
    q = segno.make(url, error="m", micro=False)
    rows = [list(r) for r in q.matrix]
    m = size / len(rows)
    out = None
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v:
                c = CrossSection.square((m + 0.01, m + 0.01)).translate((-size / 2 + i * m, size / 2 - (j + 1) * m))
                out = c if out is None else out + c
    return out, len(rows), m


def place(c, x=None, top=None, bottom=None, cx=None):
    """断面 c を、左端 x（または横の中心 cx）・上端 top（または下端 bottom）に合わせて置く。"""
    x0, y0, x1, y1 = c.bounds()
    dx = (x - x0) if x is not None else (cx - (x0 + x1) / 2)
    dy = (top - y1) if top is not None else (bottom - y0)
    return c.translate((dx, dy))


def layout():
    # 右の列: 上に「LINE」、その下に QR。ひとかたまりにして上下の中央
    qr, n, m = qr_cs(CONF["line_url"], QR)
    label = text_cs("LINE", LABEL_H)
    box = QR + 2 * TILE_PAD if DARK else QR             # ダークは QR を白いタイルに載せる
    block_h = box + LABEL_GAP + LABEL_H
    top, bottom = block_h / 2, -block_h / 2          # 左の列もこの上端・下端にそろえる
    qcx = CW / 2 - PAD - box / 2
    if DARK:
        tile = rounded_rect(box, box, TILE_R).translate((qcx, bottom + box / 2))
        code = (tile - place(qr, cx=qcx, bottom=bottom + TILE_PAD))   # 白いタイルから黒の模様を抜く（地の黒が見える）
    else:
        code = place(qr, cx=qcx, bottom=bottom)
    black = place(label, cx=qcx, top=top) + code

    # 左の列: 上にマーク＋SEADICE、下に名前と電話（電話の下端＝LINE の下端）
    left = -CW / 2 + PAD
    _, upper, lower = mark_parts(MARK)
    mark_top = place(upper + lower, x=left, top=top).bounds()
    dx, dy = mark_top[0] - (upper + lower).bounds()[0], mark_top[3] - (upper + lower).bounds()[3]
    upper, lower = upper.translate((dx, dy)), lower.translate((dx, dy))
    word = svg_word(WORD_W)
    mcy = (mark_top[1] + mark_top[3]) / 2
    wx0, wy0, _, wy1 = word.bounds()
    black = black + upper + word.translate((mark_top[2] + 2.5 - wx0, mcy - (wy0 + wy1) / 2))
    phone = place(text_cs(CONF["phone"], PHONE_H), x=left, bottom=bottom)
    name = place(text_cs(CONF["name"], NAME_H), x=left, bottom=phone.bounds()[3] + NAME_GAP)
    black = black + name + phone
    return black, lower, n, m


def build():
    card2d = rounded_rect(CW, CH, CR)
    fg, blue, n, m = layout()   # fg = 地と反対の色（ダークは白・ライトは黒）
    ink = lambda c: c.extrude(INK).translate((0, 0, T - INK))
    if DARK and BOTH_BLACK:
        # 本体は黒。文字・QR のタイルは1層目の上から白、マークの下は白の上に青を載せる
        light = (fg + blue).extrude(T - BACK).translate((0, 0, BACK)) - ink(blue)
        base = card2d.extrude(T) - light - ink(blue)
        return {"base": base, "white": light, "blue": ink(blue)}, (card2d, fg, blue, n, m)
    if DARK:
        # 白い本体の上2層を黒で覆い、文字の所だけ黒を抜く（白の文字は下の白がそのまま見える）。
        # 薄い白を黒の上に載せると透けて灰色になるので、黒を上に載せる（黒は薄くても透けない）
        black = ink(card2d) - ink(fg) - ink(blue)
        base = card2d.extrude(T) - black - ink(blue)
        return {"base": base, "black": black, "blue": ink(blue)}, (card2d, fg, blue, n, m)
    base = card2d.extrude(T) - ink(fg) - ink(blue)
    return {"base": base, "black": ink(fg), "blue": ink(blue)}, (card2d, fg, blue, n, m)


if __name__ == "__main__":
    parts, (card2d, fg, blue, n, m) = build()
    export("private-card", parts)
    bg_c, fg_c = ("#0B1220", "#f4f4f4") if DARK else ("#ffffff", "#0B1220")
    draw("private-card", [(card2d, bg_c), (fg, fg_c), (blue, "#2F7BFF")],
         f"私用の名刺（{'ダーク' if DARK else 'ライト'}） {CW:.0f}×{CH:.0f}mm・QR {n}×{n}マス・1マス{m:.2f}mm")
