#!/usr/bin/env python3
"""App Store のアプリプレビュー（動画）を、録画とアプリの screenshots/preview.json から書き出す（docs/mockup.md）。

  python3 scripts/app_preview.py {アプリのフォルダ} --record 1   # 起動中のシミュレーターを録画 → screenshots/rec/1.mov（Enter で止める。--seconds 20 なら20秒で）
  python3 scripts/app_preview.py {アプリのフォルダ}              # 書き出し → 点検 → 開く

Apple の決まり: 中身はアプリの画面を録画したものだけ（文字を重ねるのは可）、15〜30秒、30fps。
形: 録画を縦のまま画面いっぱいに出し、下に見出しの帯を重ねるだけ（2026-11-11）。余白・枠・本体の縁・印（バッジ）・拡大窓は付けない。
  以前の「左に見出し、右に録画を枠で」は Guideline 2.3.4 で却下された（FBI式ボディランゲージ辞典 1.1.0:
  framing around the video screen capture / device frames / self-promotional ad）。色は mockup.json から読む。

preview.json:
{
  "clips": [{"video": "1.mov", "start": 0.5, "end": 6, "lines": ["1行目", "2行目（アクセント色）", "補足"]}, ...],
  # focus（拡大窓）は動画では使わない（枠で囲んだ絵を重ねると 2.3.4 の framing に取られうる）
  "en": {"clips": [...]}          # 英語版（録画は rec/en/）
}
録画: iPhone は screenshots/rec/（英語は rec/en/）、iPad は rec_ipad/（無ければ iPad の動画は作らない）
出力: screenshots/preview/{iphone,ipad}.mp4（英語は screenshots/en/preview/）
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from mockup import COLORS, HEAD_TRACK, PRICE_WORDS, fit, font, load, ocr_price, rgb, tdraw, tlen, use_font  # noqa: E402

# (名前, 幅, 高さ, 録画のフォルダ)。縦の録画を余白なしで出すので縦のサイズ（2026-11-11、横は余白が要り 2.3.4 で却下）
SIZES = [
    ("iphone", 886, 1920, "rec"),
    ("ipad", 1200, 1600, "rec_ipad"),
]
FPS = 30
FADE = 0.2
# 動き（2026-12-07 ユーザー「シンプルではなくオシャレでドーパミンが出るプレビュー。少し強引でいい」）。
# どれも録画を画面いっぱいのまま動かすだけで、枠・余白・本体の縁は作らない（2.3.4）
PUSH = 1.10        # 1場面のあいだに録画をゆっくり寄せる倍率（clip の "zoom": [x, y, 倍率] で寄せる先と倍率を変えられる。x・y は 0〜1）
ANIM = 0.6         # 見出しが入ってくる時間（秒）。帯がせり上がり→1行目→2行目がはずんで大きく→補足
XFADE = 0.3        # 場面の切り替え（秒）。黒に落とさず、ずらして入れ替える
TRANSITIONS = ["slideleft", "slideup"]   # 画面ごと押し出す。zoomin は画面がピンクににじみ、smooth系は重ねただけに見えた（2026-12-07 dopa-quest）


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg が失敗しました:\n{r.stderr[-1500:]}")
    return r.stdout


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))


def caption(path, W, H, colors, lines, at_top=False):
    """録画の上に重ねる見出しの帯（下の端。at_top で上の端）。帯の外は透明で、録画がそのまま見える"""
    c = colors
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = int(W * 0.07)
    room = W - pad * 2
    line1, line2, sub = lines
    hs = min(fit(line1, "W7", W * 0.085, room)[1], fit(line2, "W7", W * 0.085, room)[1])
    head = font("W7", hs)
    small, ss = fit(sub, "W6", hs * 0.5, room)
    # 帯は下の端に置く（上はアプリの見出しと核の操作があることが多く、下はタブバーで隠しても困らない）
    band = int(hs * 0.7) + int(hs * 1.3) * 2 + int(ss * 1.6) + int(hs * 0.5)
    y0 = 0 if at_top else H - band
    d.rectangle((0, y0, W, y0 + band), fill=c["bg"] + (240,))
    top = y0 + int(hs * 0.6)
    for i, (t, f, col, tr) in enumerate(((line1, head, c["text"], HEAD_TRACK), (line2, head, c["accent"], HEAD_TRACK))):
        tdraw(d, ((W - tlen(t, f, tr)) / 2, top + int(hs * 1.3) * i), t, f, col, tr)
    tdraw(d, ((W - tlen(sub, small)) / 2, top + int(hs * 2.7)), sub, small, c["sub"])
    im.save(path)


def _ease(p, back=0.0):
    """0→1 の動きを、最後にふわっと止める（back > 0 で少し行き過ぎて戻る＝はずむ）"""
    p = min(max(p, 0.0), 1.0)
    if back:
        q = p - 1
        return 1 + (back + 1) * q ** 3 + back * q ** 2
    return 1 - (1 - p) ** 3


def caption_frames(folder, W, H, colors, lines, at_top=False, animate=True):
    """見出しのコマ（透明の地に帯と文字）。animate のとき ANIM 秒ぶん動き、最後のコマで止まる。
    1本目は animate=False（最初のコマが App Store の静止画・読み込み中の絵になるので、0秒目から読めるように）"""
    folder.mkdir(parents=True, exist_ok=True)
    full = folder / "full.png"
    caption(full, W, H, colors, lines, at_top)
    final = Image.open(full)
    if not animate:
        final.save(folder / "000.png")
        return 1
    # 帯と各行を、仕上がりの絵から切り出して動かす（文字の置き方は caption と同じになる）
    bbox = final.getchannel("A").getbbox()
    y0, y1 = bbox[1], bbox[3]
    band_h = y1 - y0
    c = colors
    line1, line2, sub = lines
    pad = int(W * 0.07)
    hs = min(fit(line1, "W7", W * 0.085, W - pad * 2)[1], fit(line2, "W7", W * 0.085, W - pad * 2)[1])
    top = y0 + int(hs * 0.6)
    rows = [(top - int(hs * 0.15), top + int(hs * 1.15)), (top + int(hs * 1.15), top + int(hs * 2.45)), (top + int(hs * 2.45), y1)]
    bg = Image.new("RGBA", (W, band_h), c["bg"] + (240,))
    pieces = []
    for a, b in rows:
        a, b = max(a, y0), min(b, y1)
        piece = final.crop((0, a, W, b))
        under = Image.new("RGBA", piece.size, c["bg"] + (240,))
        # 文字だけを取り出す（帯の色との差）
        diff = Image.new("RGBA", piece.size, (0, 0, 0, 0))
        pa, ua = piece.load(), under.load()
        da = diff.load()
        for yy in range(piece.height):
            for xx in range(piece.width):
                px = pa[xx, yy]
                if abs(px[0] - ua[xx, yy][0]) + abs(px[1] - ua[xx, yy][1]) + abs(px[2] - ua[xx, yy][2]) > 24:
                    da[xx, yy] = px[:3] + (255,)
        pieces.append((diff, a))
    n = int(ANIM * FPS)
    starts = [0.0, 0.12, 0.26, 0.42]          # 帯・1行目・2行目・補足 が動き出す時刻（秒）
    span = [0.28, 0.26, 0.34, 0.22]
    for k in range(n + 1):
        t = k / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = _ease((t - starts[0]) / span[0])
        off = int((1 - p) * band_h) * (-1 if at_top else 1)
        im.alpha_composite(bg, (0, y0 + off))
        for j, (piece, a) in enumerate(pieces):
            pj = (t - starts[j + 1]) / span[j + 1]
            if pj <= 0:
                continue
            if j == 1:   # 2行目（アクセント色）は大きく入って、はずんで止まる
                sc = 1.0 + 0.35 * (1 - _ease(pj, back=2.2)) if pj < 1 else 1.0
                sc = max(sc, 0.85)
                w2, h2 = int(piece.width * sc), int(piece.height * sc)
                pz = piece.resize((w2, h2), Image.LANCZOS)
                al = min(1.0, pj * 3)
                if al < 1:
                    pz.putalpha(pz.getchannel("A").point(lambda v: int(v * al)))
                im.alpha_composite(pz, ((W - w2) // 2, a + off + (piece.height - h2) // 2))
            else:        # 1行目・補足は下からすっと上がる
                e = _ease(pj)
                dy = int((1 - e) * hs * 0.6)
                pz = piece.copy()
                if e < 1:
                    pz.putalpha(pz.getchannel("A").point(lambda v: int(v * e)))
                im.alpha_composite(pz, (0, a + off + dy))
        im.save(folder / f"{k:03d}.png")
    return n + 1


def build(out, recs, size, colors, badge, clips, tmp):
    name, W, H, _ = size
    segs = []
    durs = []
    for i, cl in enumerate(clips):
        # 結果が画面の下に出る場面は、clip に "band": "top"（iPad だけなら "band_ipad": "top"）で帯を上に置く（2026-11-30 dopa-quest）
        band = cl.get(f"band_{name}", cl.get("band", "bottom"))
        # 1本目は 0 秒目から見出しが読める（最初のコマが App Store の静止画になる。真っ暗にもしない 2026-11-11）
        cap = tmp / f"{name}_{i}_cap"
        caption_frames(cap, W, H, colors, cl["lines"], at_top=band == "top", animate=i > 0)
        dur = cl["end"] - cl["start"]
        last = i == len(clips) - 1
        hold = 0 if last else XFADE   # 次の場面と重なる分、最後のコマを伸ばす（見える長さを preview.json のとおりにする）
        zx, zy, zf = cl.get("zoom", [0.5, 0.5, PUSH])
        # 寄せ: 録画を画面いっぱいに広げてから、時間とともに zf 倍まで寄せる（枠は作らない）
        z = f"(1+{zf - 1:.4f}*(1-pow(1-min(t/{dur:.3f}\\,1)\\,2)))"
        seg = tmp / f"{name}_{i}.mp4"
        run(["ffmpeg", "-y", "-v", "error",
             "-ss", str(cl["start"]), "-t", str(dur), "-i", str(recs / cl["video"]),
             "-framerate", str(FPS), "-i", str(cap / "%03d.png"),
             "-filter_complex",
             f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
             f"scale=w='ceil({W}*{z}/2)*2':h='ceil({H}*{z}/2)*2':eval=frame,"
             f"crop={W}:{H}:x='(iw-{W})*{zx}':y='(ih-{H})*{zy}',tpad=stop_mode=clone:stop_duration={hold}[v];"
             f"[1:v]tpad=stop_mode=clone:stop_duration={dur + hold}[c];"
             f"[v][c]overlay=0:0:shortest=0[m];"
             f"[m]" + (f"fade=t=out:st={dur - FADE}:d={FADE}," if last else "") + "format=yuv420p",
             "-t", str(dur + hold), "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", str(FPS), str(seg)])
        segs.append(seg)
        durs.append(dur)
    out.parent.mkdir(parents=True, exist_ok=True)
    # 場面のつなぎ: 黒に落とさず、ずらして入れ替える（xfade）
    inputs, chain, prev, at = [], [], "[0:v]", 0.0
    for s in segs:
        inputs += ["-i", str(s)]
    for i in range(1, len(segs)):
        at += durs[i - 1]
        tr = TRANSITIONS[(i - 1) % len(TRANSITIONS)]
        chain.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={XFADE}:offset={at:.3f}[x{i}]")
        prev = f"[x{i}]"
    vf = ";".join(chain) if chain else "[0:v]null[x0]"
    vout = prev if chain else "[x0]"
    music = clips[0].get("_music")
    total = sum(durs)
    # 音: preview.json の "music"（権利を確かめた音源だけ）があれば入れる。無ければ無音のステレオ（無いと受け付けられないことがある）
    if music:
        ain = ["-i", str(music)]
        af = f";[{len(segs)}:a]atrim=0:{total:.3f},afade=t=in:d=0.3,afade=t=out:st={total - 1.2:.3f}:d=1.2,volume=0.85[a]"
    else:
        ain = ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        af = f";[{len(segs)}:a]atrim=0:{total:.3f}[a]"
    run(["ffmpeg", "-y", "-v", "error", *inputs, *ain,
         "-filter_complex", vf + af, "-map", vout, "-map", "[a]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", str(FPS), "-pix_fmt", "yuv420p",
         "-profile:v", "high", "-maxrate", "10M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-ar", "48000",
         "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)])


def check(out, W, H):
    info = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                "-of", "csv=p=0", str(out)]).strip().split(",")
    d = duration(out)
    errors = []
    if (int(info[0]), int(info[1])) != (W, H):
        errors.append(f"サイズが {info[0]}×{info[1]}（{W}×{H} のはず）")
    if info[2] != f"{FPS}/1":
        errors.append(f"フレームレートが {info[2]}")
    if not 15 <= d <= 30:
        errors.append(f"長さが {d:.1f} 秒（15〜30秒）")
    if out.stat().st_size > 500 * 1024 * 1024:
        errors.append("500MB を超えています")
    return d, errors


def record(shots_dir, name, seconds=None):
    out = shots_dir / "rec" / f"{name}.mov"
    out.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(["xcrun", "simctl", "io", "booted", "recordVideo", "--codec=h264", "--force", str(out)])
    if seconds:  # Claude が録るとき（Enter を押せない）は秒数で止める
        try:
            p.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            pass
    else:
        input("録画中です。シミュレーターでアプリを操作して、終わったら Enter を押してください: ")
    p.send_signal(2)
    p.wait()
    print(f"録画しました: {out}（{duration(out):.1f}秒）。preview.json に start・end を書いてください")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("app", type=Path, help="アプリのフォルダ")
    ap.add_argument("--record", metavar="名前", help="起動中のシミュレーターを録画する")
    ap.add_argument("--seconds", type=float, help="--record を指定の秒数で止める")
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    shots_dir = a.app.resolve() / "screenshots"
    if a.record:
        return record(shots_dir, a.record, a.seconds)

    cfg = load(shots_dir / "preview.json", ("clips",))
    mock = shots_dir / "mockup.json"
    mcfg = json.loads(mock.read_text()) if mock.exists() else {}
    use_font(a.app.resolve(), mcfg.get("font", "gothic"))
    colors = {k: rgb(v) for k, v in {**COLORS, **mcfg.get("colors", {})}.items()}
    if cfg.get("music"):
        mp = (shots_dir / cfg["music"]).resolve()
        if not mp.is_file():
            sys.exit(f"音源がありません: {mp}")
        for cl in cfg["clips"] + cfg.get("en", {}).get("clips", []):
            cl["_music"] = mp
    sets = [("ja", mcfg.get("badge", ""), cfg["clips"])]
    if "en" in cfg:
        sets.append(("en", mcfg.get("en", {}).get("badge", ""), cfg["en"]["clips"]))

    errors = []
    for lang, badge, clips in sets:
        for i, cl in enumerate(clips, 1):
            if len(cl.get("lines", [])) != 3:
                errors.append(f"[{lang}] {i}本目: lines は [1行目, 2行目, 補足] の3つ")
                continue
            if not 0 <= cl.get("start", -1) < cl.get("end", 0) or cl["end"] - cl["start"] < 1:
                errors.append(f"[{lang}] {i}本目: start・end は 0 ≦ start、end − start ≧ 1秒")
                continue
            rec = shots_dir / "rec" / ("en" if lang == "en" else "") / cl.get("video", "")
            if rec.is_file() and cl["end"] > duration(rec) + 0.05:
                errors.append(f"[{lang}] {i}本目: end {cl['end']} 秒が録画の長さ {duration(rec):.1f} 秒を超えています")
            for t in [badge, *cl["lines"]]:
                if PRICE_WORDS.search(t):
                    errors.append(f"[{lang}] {i}本目に価格の言葉: {t}（Guideline 2.3.7）")
        total = sum(cl.get("end", 0) - cl.get("start", 0) for cl in clips)
        if not 15 <= total <= 29.9:  # 30秒ちょうどは書き出しで少し延びることがあるので 29.9 まで
            errors.append(f"[{lang}] 合計 {total:.1f} 秒です（15〜29.9秒）")
        elif total > 15.5:  # 短いほうがよい（2026-11-10 ユーザー）。Apple の下限の15秒を基本にする
            print(f"注意: [{lang}] 合計 {total:.1f} 秒です。3場面×5秒＝15秒を基本にしています")
    if errors:
        sys.exit("書き出しを止めました:\n  " + "\n  ".join(errors))

    outs = []
    with tempfile.TemporaryDirectory() as t:
        for lang, badge, clips in sets:
            base = shots_dir if lang == "ja" else shots_dir / "en"
            for size in SIZES:
                recs = shots_dir / size[3] / ("en" if lang == "en" else "")
                missing = [cl["video"] for cl in clips if not (recs / cl["video"]).exists()]
                if missing:
                    if size[0] == "iphone":
                        sys.exit(f"[{lang}] 録画がありません: {recs} の {', '.join(missing)}")
                    print(f"[{lang}] {recs} に録画がないので、iPad のプレビューは作りません")
                    continue
                out = base / "preview" / f"{size[0]}.mp4"
                build(out, recs, size, colors, badge, clips, Path(t))
                d, errs = check(out, size[1], size[2])
                frames = Path(t) / f"frames_{lang}_{size[0]}"
                frames.mkdir()
                run(["ffmpeg", "-v", "error", "-i", str(out), "-vf", "fps=1", str(frames / "%03d.png")])
                errs += ocr_price(frames.glob("*.png"))  # 録画の中に価格の言葉が映っていないか（1秒ごと）
                if errs:
                    sys.exit(f"{out}: " + "・".join(errs))
                print(f"書き出しました: {out}（{size[1]}×{size[2]}・{d:.1f}秒・{FPS}fps、確認済み）")
                outs.append(out)
    if not a.no_open:
        subprocess.run(["open", *map(str, outs)], check=False)


if __name__ == "__main__":
    main()
