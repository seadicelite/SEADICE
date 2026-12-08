#!/usr/bin/env python3
"""診断の絵（ピクトグラム×近未来、白黒青）を作る。外部の通信なし。
使い方: python3 p/diagnosis/make_art.py            # 全部
        python3 p/diagnosis/make_art.py crt trolley  # 指定した診断だけ
出力: assets/img/{slug}-thumb.webp（900x315・一覧）, {slug}-art.webp（900x500・ページ上部）, {slug}-og.png（1200x630・共有）
新しい診断を足すときは MOTIFS と INFO に1行ずつ足す。
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "img"
FONT = str(ROOT.parents[1] / "assets" / "fonts" / "BIZUDGothic-Bold.ttf")
FONT_R = str(ROOT.parents[1] / "assets" / "fonts" / "BIZUDGothic-Regular.ttf")
SS = 3  # 描いてから縮める倍率（線をなめらかに）

# 白い地・黒い線・青は要所だけ（ロゴの白黒青）。W は「線の色」、BG は「地の色」
BG = (244, 245, 247)
DOT = (214, 218, 226)
W = (17, 19, 24)
B = (47, 123, 255)
B2 = B
MUTED = (93, 97, 112)
RANK = {"a": ((20, 120, 92), "研究で確かめられた尺度"), "b": ((29, 78, 216), "研究の尺度・日本語は未確認"),
        "c": ((150, 100, 20), "裏付けが弱い・質問は独自"), "d": ((90, 96, 112), "楽しむための診断")}

# slug: (タイトル, ひとこと, ランク)
INFO = {
    "attachment-style": ("愛着スタイル診断", "恋人・友人・親ごとに、不安と回避を点数に", "a"),
    "self-esteem": ("自己肯定感診断", "研究で最も使われる10問で、自己肯定感を点数に", "a"),
    "bigfive-tipi": ("ビッグファイブ性格診断", "研究で確かめられた10問で、5つの特性を点数に", "a"),
    "life-satisfaction": ("人生満足度診断", "幸福研究で使われる5問で、人生の満足度を点数に", "b"),
    "saifu-no-himo": ("財布の紐診断", "あなたが弱い「売る側の仕掛け」と対抗のしかた", "c"),
    "loss-aversion": ("損失回避度チェック", "3つの賭けで、損を得の何倍に感じるかがわかる", "c"),
    "crt": ("バットとボール問題", "直感の答えはほぼ不正解。じっくり考える力を試す", "b"),
    "enneagram": ("エニアグラム性格診断", "9タイプそれぞれの点数と、上位タイプの差", "c"),
    "mbti-lite": ("簡易MBTI風 4気質診断", "分析家・外交官・番人・探検家の4タイプ", "c"),
    "trolley": ("トロッコ問題", "3つの場面に答えて、42か国の回答とくらべる", "d"),
    "blood-type": ("血液型性格診断は当たる？", "1万人以上の調査でわかった本当のところ", "d"),
    "right-left-brain": ("右脳派・左脳派は本当？", "1,011人の脳を調べた研究の答え", "d"),
    "learning-style": ("学習スタイル診断は当たる？", "型に合わせた勉強は効く？研究で答え合わせ", "d"),
    "hidden-personality": ("「隠れた性格」診断", "普段は見せていない一面を、遊びで", "d"),
    "renai-type": ("恋愛タイプ診断", "一途型・自由型・尽くす型など5タイプ", "d"),
    "career-type": ("キャリア適性タイプ診断", "仕事で力を発揮しやすいタイプを6つから", "d"),
    "stress-type": ("ストレス対処タイプ診断", "ストレスの溜め方・逃し方を5タイプで", "d"),
    "dark-tetrad": ("サイコパス診断", "4つの「ダークな性格」の強さを28問で点数に", "b"),
    "procrastination": ("先延ばし度診断", "先延ばし研究の9問で、先延ばしのしやすさを点数に", "b"),
    "smartphone": ("スマホ依存度チェック", "研究で使われている10問。|日本の大人の平均とくらべる", "b"),
    "chronotype": ("朝型・夜型診断", "研究で使われている5問で、朝型か夜型かを判定", "b"),
    "self-compassion": ("セルフ・コンパッション診断", "自分にやさしくできているかを12問で点数に", "b"),
    "optimism": ("楽観性診断", "研究で使われている10問で、楽観的か悲観的かを点数に", "b"),
    "conscientiousness": ("誠実性診断", "きちんとさ・計画性・粘り強さを、|研究の10問で点数に", "b"),
    "profile": ("診断プロフィール帳", "結果が自動でたまり、1枚の画像にまとまる", None),
    "rank": ("信ぴょう性ランク", "その診断はどれくらい科学的？A〜Dで表示", None),
    "hub": ("無料診断まとめ", "研究にもとづく、自分の取扱説明書", None),
}


# 写真の上部画像・一覧画像を持つ診断（絵は共有用だけ作る）。道具のページも共有用だけ
PHOTO = {"profile", "rank", "hub"}


class Pen:
    """中心(cx,cy)・大きさsの箱に、0〜1の座標で描く"""
    def __init__(self, d, cx, cy, s):
        self.d, self.cx, self.cy, self.s = d, cx, cy, s
        self.lw = max(2, int(s * 0.035))

    def p(self, x, y):
        return (self.cx + (x - .5) * self.s, self.cy + (y - .5) * self.s)

    def line(self, pts, c=W, w=1.0):
        pts = [self.p(*q) for q in pts]
        lw = int(self.lw * w)
        self.d.line(pts, fill=c, width=lw, joint="curve")
        r = lw / 2
        for q in (pts[0], pts[-1]):
            self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=c)

    def circle(self, x, y, r, c=W, fill=None, w=1.0):
        a, b = self.p(x - r, y - r), self.p(x + r, y + r)
        self.d.ellipse([a, b], outline=None if fill else c, fill=fill, width=int(self.lw * w))

    def rect(self, x0, y0, x1, y1, c=W, fill=None, rad=.04, w=1.0):
        self.d.rounded_rectangle([self.p(x0, y0), self.p(x1, y1)], radius=rad * self.s,
                                 outline=None if fill else c, fill=fill, width=int(self.lw * w))

    def poly(self, pts, c=W, fill=None, w=1.0):
        pts = [self.p(*q) for q in pts]
        if fill:
            self.d.polygon(pts, fill=fill)
        else:
            self.line([((q[0] - self.cx) / self.s + .5, (q[1] - self.cy) / self.s + .5) for q in pts + [pts[0]]], c, w)

    def arc(self, x, y, r, a0, a1, c=W, w=1.0, n=48):
        self.line([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], c, w)

    def text(self, x, y, t, size, c=W):
        f = ImageFont.truetype(FONT, int(size * self.s))
        self.d.text(self.p(x, y), t, font=f, fill=c, anchor="mm")


def m_attachment(P):
    P.circle(.38, .5, .24); P.circle(.62, .5, .24, B)
    P.line([(.5, .32), (.5, .68)], B2, .6)

def m_selfesteem(P):
    P.circle(.42, .28, .1, fill=W)
    P.rect(.28, .42, .56, .86, fill=W, rad=.12)
    P.line([(.76, .78), (.76, .26)], B); P.line([(.64, .38), (.76, .26), (.88, .38)], B)

def m_bigfive(P):
    pts = [(.5 + .4 * math.cos(math.radians(-90 + 72 * i)), .53 + .4 * math.sin(math.radians(-90 + 72 * i))) for i in range(5)]
    P.poly(pts, W)
    for q in pts: P.line([(.5, .53), q], DOT, .6)
    v = [.9, .55, .75, .4, .65]
    inner = [(.5 + (q[0] - .5) * k, .53 + (q[1] - .53) * k) for q, k in zip(pts, v)]
    P.poly(inner, fill=B); P.poly(inner, B2, w=.7)

def m_life(P):
    P.line([(.08, .7), (.92, .7)])
    P.arc(.5, .7, .22, 180, 360, B, 1.2)
    for a in range(200, 341, 35):
        r0, r1 = .3, .4
        P.line([(.5 + r0 * math.cos(math.radians(a)), .7 + r0 * math.sin(math.radians(a))), (.5 + r1 * math.cos(math.radians(a)), .7 + r1 * math.sin(math.radians(a)))], B2, .8)

def m_saifu(P):
    P.rect(.14, .34, .78, .78, rad=.08)
    P.line([(.14, .46), (.78, .46)], W, .7)
    P.rect(.6, .52, .86, .66, B, rad=.05)
    P.line([(.46, .34), (.4, .2), (.56, .14), (.64, .24)], B2, .8)

def m_loss(P):
    P.line([(.5, .2), (.5, .82)]); P.line([(.34, .82), (.66, .82)])
    a = math.radians(14)
    l, r = (.5 - .36 * math.cos(a), .3 + .36 * math.sin(a)), (.5 + .36 * math.cos(a), .3 - .36 * math.sin(a))
    P.line([l, r])
    P.line([l, (l[0] - .1, l[1] + .2)], B, .7); P.line([l, (l[0] + .1, l[1] + .2)], B, .7)
    P.arc(l[0], l[1] + .2, .1, 0, 180, B, 1.0)
    P.line([r, (r[0] - .1, r[1] + .2)], W, .7); P.line([r, (r[0] + .1, r[1] + .2)], W, .7)
    P.arc(r[0], r[1] + .2, .1, 0, 180, W, 1.0)
    P.text(l[0], l[1] + .26, "−", .1, B2); P.text(r[0], r[1] + .26, "+", .1, W)

def m_crt(P):
    P.d.polygon([P.p(.2, .82), P.p(.26, .86), P.p(.72, .24), P.p(.64, .18)], fill=W)
    P.circle(.74, .7, .1, fill=B)
    P.text(.42, .3, "?", .22, B2)

def m_enneagram(P):
    pts = [(.5 + .38 * math.sin(math.radians(40 * i)), .5 - .38 * math.cos(math.radians(40 * i))) for i in range(9)]
    P.circle(.5, .5, .38, DOT, w=.8)
    for a, b in [(1, 4), (4, 2), (2, 8), (8, 5), (5, 7), (7, 1)]: P.line([pts[a], pts[b]], W, .6)
    P.poly([pts[0], pts[3], pts[6]], B, w=.8)
    for i, q in enumerate(pts): P.circle(q[0], q[1], .035, fill=B2 if i % 3 == 0 else W)

def m_mbti(P):
    for i, (x, y) in enumerate([(.18, .18), (.52, .18), (.18, .52), (.52, .52)]):
        P.rect(x, y, x + .3, y + .3, fill=B if i == 1 else None, rad=.05)

def m_trolley(P):
    P.line([(.06, .6), (.44, .6)], W, .8)
    P.line([(.44, .6), (.94, .36)], B, .8); P.line([(.44, .6), (.94, .84)], W, .8)
    P.rect(.12, .38, .36, .54, fill=W, rad=.03)
    P.circle(.17, .58, .035, fill=B2); P.circle(.31, .58, .035, fill=B2)

def m_blood(P):
    # しずく: 上の先から、円に接する2本の線（接点は真上から±60°）
    cx, cy, r = .5, .6, .24
    pts = [(cx, cy - 2 * r)] + [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-30, 211, 6)]
    P.poly(pts, W)
    P.text(.5, .62, "?", .24, B)

def m_brain(P):
    P.arc(.44, .5, .3, 90, 270, W, 1.0); P.line([(.44, .2), (.44, .8)], W)
    P.arc(.56, .5, .3, -90, 90, B, 1.0); P.line([(.56, .2), (.56, .8)], B)
    for y in (.38, .5, .62): P.line([(.44, y), (.56, y)], B2, .5)

def m_learning(P):
    P.arc(.5, .82, .46, 225, 315, W); P.arc(.5, .18, .46, 45, 135, W)
    P.circle(.5, .5, .12, fill=B)
    P.line([(.14, .9), (.86, .1)], B2, .7)

def m_hidden(P):
    P.circle(.5, .5, .34)
    P.d.pieslice([P.p(.16, .16), P.p(.84, .84)], 90, 270, fill=B)

def m_renai(P):
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((.5 + x / 40, .48 - y / 40))
    P.poly(pts, B)
    P.circle(.5, .48, .05, fill=W)

def m_career(P):
    P.rect(.14, .32, .86, .8, rad=.06); P.rect(.38, .2, .62, .32, rad=.03, w=.8)
    P.line([(.14, .52), (.86, .52)], W, .7); P.rect(.44, .46, .56, .58, fill=B, rad=.02)

def m_stress(P):
    pts = [(x / 60, .5 - .3 * math.exp(-3 * x / 60) * math.sin(x / 60 * 16)) for x in range(61)]
    P.line([(.04 + q[0] * .92, q[1]) for q in pts], B, 1.0)
    P.line([(.04, .5), (.96, .5)], DOT, .5)

def m_profile(P):
    P.rect(.26, .14, .82, .78, DOT, rad=.05, w=.8)
    P.rect(.18, .22, .74, .86, fill=BG, rad=.05); P.rect(.18, .22, .74, .86, rad=.05)
    P.circle(.32, .38, .06, fill=B)
    for i, y in enumerate((.56, .66, .76)): P.line([(.28, y), (.64 - .1 * i, y)], B2 if i == 0 else W, .7)

def m_rank(P):
    for i, h in enumerate((.25, .4, .55, .7)):
        x = .16 + i * .19
        P.rect(x, .84 - h, x + .13, .84, fill=B if i == 3 else None, rad=.03)
    P.line([(.1, .84), (.9, .84)], W, .7)

def m_tetrad(P):
    # 仮面: 上はまっすぐ、下は鼻の切れこみ。目の片方だけ青
    pts = [(.1, .36), (.3, .3), (.5, .34), (.7, .3), (.9, .36), (.86, .56), (.66, .66), (.56, .6), (.5, .54), (.44, .6), (.34, .66), (.14, .56)]
    P.poly(pts, fill=W)
    P.d.ellipse([P.p(.24, .41), P.p(.4, .52)], fill=BG)
    P.d.ellipse([P.p(.6, .41), P.p(.76, .52)], fill=B)
    P.line([(.1, .4), (.02, .3)], W, .6); P.line([(.9, .4), (.98, .3)], W, .6)

def m_procrastination(P):
    P.circle(.5, .52, .32)
    P.line([(.5, .52), (.5, .32)], W, .9); P.line([(.5, .52), (.64, .6)], B, .9)
    P.arc(.5, .52, .42, -150, -40, B2, .8); P.line([(.82, .25), (.82, .26)], B2, .8)

def m_smartphone(P):
    P.rect(.32, .12, .68, .88, rad=.07)
    P.line([(.45, .8), (.55, .8)], W, .7)
    P.circle(.5, .5, .035, fill=B)
    for r in (.08, .14): P.arc(.5, .5, r, -140, -40, B, .7)

def m_chronotype(P):
    P.circle(.36, .5, .2)
    P.circle(.66, .46, .2, fill=B); P.circle(.74, .4, .17, fill=BG)
    P.line([(.08, .82), (.92, .82)], DOT, .7)

def m_selfcompassion(P):
    P.arc(.5, .55, .36, 200, 340, W); P.arc(.5, .55, .36, 20, 160, W)
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((.5 + x / 80, .53 - y / 80))
    P.poly(pts, fill=B)

def m_optimism(P):
    P.line([(.3, .18), (.36, .84), (.64, .84), (.7, .18)])
    P.d.polygon([P.p(.33, .5), P.p(.36, .82), P.p(.64, .82), P.p(.67, .5)], fill=B)
    P.line([(.33, .5), (.67, .5)], B2, .7)

def m_conscientiousness(P):
    P.rect(.22, .14, .78, .88, rad=.05)
    for i, y in enumerate((.32, .5, .68)):
        P.line([(.32, y), (.37, y + .05), (.46, y - .05)], B if i < 2 else DOT, .8)
        P.line([(.54, y), (.68, y)], W if i < 2 else DOT, .7)

def m_hub(P):
    for r in range(3):
        for c in range(3):
            x, y = .14 + c * .25, .14 + r * .25
            P.rect(x, y, x + .2, y + .2, fill=B if (r, c) == (1, 1) else None, rad=.04, w=.8)

MOTIFS = {"attachment-style": m_attachment, "self-esteem": m_selfesteem, "bigfive-tipi": m_bigfive, "life-satisfaction": m_life,
          "saifu-no-himo": m_saifu, "loss-aversion": m_loss, "crt": m_crt, "enneagram": m_enneagram, "mbti-lite": m_mbti,
          "trolley": m_trolley, "blood-type": m_blood, "right-left-brain": m_brain, "learning-style": m_learning,
          "hidden-personality": m_hidden, "renai-type": m_renai, "career-type": m_career, "stress-type": m_stress,
          "dark-tetrad": m_tetrad, "procrastination": m_procrastination, "smartphone": m_smartphone,
          "chronotype": m_chronotype, "self-compassion": m_selfcompassion, "optimism": m_optimism,
          "conscientiousness": m_conscientiousness,
          "profile": m_profile, "rank": m_rank, "hub": m_hub}


def canvas(w, h):
    im = Image.new("RGB", (w * SS, h * SS), BG)
    d = ImageDraw.Draw(im)
    return im, d


def logo(d, x, y, s):
    """SEADICE のマーク（Sで割れたタイル）を左上(x,y)・一辺sで"""
    k = s / 240
    q = lambda a, b: (x + (a - 30) * k, y + (b - 30) * k)
    d.polygon([q(30, 30), q(270, 30), q(270, 86), q(86, 86), q(86, 159), q(196, 159), q(196, 196), q(30, 196)], fill=W)
    d.polygon([q(270, 104), q(270, 270), q(30, 270), q(30, 214), q(214, 214), q(214, 141), q(104, 141), q(104, 104)], fill=B)


def save(im, path, w, h, webp=True):
    im = im.resize((w, h), Image.LANCZOS)
    if webp:
        im.save(path, "WEBP", quality=68, method=6)
    else:
        im.save(path, "PNG", optimize=True)


def make(slug):
    fn = MOTIFS[slug]
    title, sub, rank = INFO[slug]
    # 一覧用 900x315（絵は右寄り、左は空けて静かに）
    if slug not in PHOTO:
        im, d = canvas(900, 315)
        fn(Pen(d, 900 * SS * .5, 315 * SS * .5, 250 * SS))
        save(im, OUT / f"{slug}-thumb.webp", 900, 315)
        # ページ上部 900x500
        im, d = canvas(900, 500)
        fn(Pen(d, 900 * SS * .5, 500 * SS * .5, 340 * SS))
        save(im, OUT / f"{slug}-art.webp", 900, 500)
    # 共有 1200x630
    im, d = canvas(1200, 630)
    fn(Pen(d, 930 * SS, 300 * SS, 360 * SS))
    f1 = ImageFont.truetype(FONT, 64 * SS); f2 = ImageFont.truetype(FONT_R, 30 * SS); f3 = ImageFont.truetype(FONT, 26 * SS)
    tsize = 64
    while d.textlength(title, font=f1) > 640 * SS and tsize > 40:
        tsize -= 4; f1 = ImageFont.truetype(FONT, tsize * SS)
    d.text((80 * SS, 190 * SS), title, font=f1, fill=W)
    # ひとことは2行まで
    lines = []
    for part in sub.split("|"):
        line = ""
        for ch in part:
            if d.textlength(line + ch, font=f2) > 700 * SS:
                cut = max(line.rfind(c) for c in "、。・ でにをはがとの")
                if cut >= 6:
                    lines.append(line[:cut + 1]); line = line[cut + 1:]
                else:
                    lines.append(line); line = ""
            line += ch
        lines.append(line)
    for i, l in enumerate(lines[:2]):
        d.text((80 * SS, (300 + i * 46) * SS), l, font=f2, fill=MUTED)
    if rank:
        col, label = RANK[rank]
        txt = f"信ぴょう性 {rank.upper()}  ·  {label}"
        tw = d.textlength(txt, font=f3)
        d.rounded_rectangle([80 * SS, 448 * SS, 80 * SS + tw + 44 * SS, 500 * SS], radius=10 * SS, fill=col)
        d.text((102 * SS, 474 * SS), txt, font=f3, fill=W, anchor="lm")
    logo(d, 80 * SS, 548 * SS, 36 * SS)
    d.text((130 * SS, 566 * SS), "SEADICE", font=ImageFont.truetype(FONT, 28 * SS), fill=W, anchor="lm")
    d.rectangle([0, 0, 1200 * SS, 8 * SS], fill=B)
    save(im, OUT / f"{slug}-og.png", 1200, 630, webp=False)
    print("ok", slug)


if __name__ == "__main__":
    for s in (sys.argv[1:] or list(MOTIFS)):
        make(s)
