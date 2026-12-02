#!/usr/bin/env python3
"""工房のタイムラプスをつないで、YouTube ショート（縦 1080×1920）を1本作る。

  BAMBU_CODE=アクセスコード python3 kobo/timelapse_short.py          # プリンターから新しいタイムラプスを取り込んでつなぐ
  python3 kobo/timelapse_short.py --no-fetch                          # 取り込み済みの分だけでつなぐ
  python3 kobo/timelapse_short.py --no-fetch a.avi b.avi              # 選んだものだけ

- 取り込み先: ~/Movies/SEADICE工房/timelapse/（プリンターの SD の timelapse/*.avi。消さない・フォルダも残す）
- まだショートに使っていないものだけをつなぐ（使ったものは used.txt に書く）
- 映像は真ん中に、上下はぼかした同じ映像。最後に SEADICE のマークを1.5秒
- アクセスコードは保存しない（環境変数で渡す）。プリンターは LAN のみ・FTPS 990
"""
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

PRINTER = "192.168.1.4"
DIR = Path.home() / "Movies/SEADICE工房/timelapse"
USED = DIR / "used.txt"
MARK = Path(__file__).resolve().parents[1] / "assets/logo/seadice-mark-on-white.png"
MAX_SEC = 58          # ショートの上限より少し短く
END_SEC = 1.5         # 最後のマーク


def ftp(path, *args):
    code = os.environ.get("BAMBU_CODE")
    if not code:
        sys.exit("BAMBU_CODE（プリンターのアクセスコード）を付けて実行してください")
    return subprocess.run(["curl", "-s", "--max-time", "120", "--ssl-reqd", "-k", "-u", f"bblp:{code}",
                           f"ftps://{PRINTER}:990/{path}", *args], capture_output=True, text=True)


def fetch():
    names = [l.split()[-1] for l in ftp("timelapse/").stdout.splitlines() if l.endswith(".avi")]
    for n in names:
        dst = DIR / n
        if dst.exists():
            continue
        r = ftp(f"timelapse/{n}", "-o", str(dst))
        print(("取り込み " if r.returncode == 0 else "失敗 ") + n)


def duration(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def main():
    DIR.mkdir(parents=True, exist_ok=True)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--no-fetch" not in sys.argv:
        fetch()
    used = set(USED.read_text().split()) if USED.exists() else set()
    clips = [DIR / a if not Path(a).is_absolute() else Path(a) for a in args] if args else \
        sorted(f for f in DIR.glob("*.avi") if f.name not in used)
    if not clips:
        sys.exit("つなぐタイムラプスがありません")
    total, pick = 0.0, []
    for c in clips:
        d = duration(c)
        if total + d > MAX_SEC - END_SEC:
            break
        pick.append(c)
        total += d
    out = DIR / f"short-{datetime.now():%m%d-%H%M}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for i, c in enumerate(pick):   # 1本ずつ同じ形（縦・30fps）にそろえる
            p = Path(tmp) / f"{i}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(c), "-filter_complex",
                            "[0]fps=30,split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                            "boxblur=30:2,eq=brightness=-0.08[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1",
                            "-an", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(p)], check=True)
            parts.append(p)
        end = Path(tmp) / "end.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=white:s=1080x1920:d={END_SEC}:r=30",
                        "-i", str(MARK), "-filter_complex", "[1]scale=360:-1[m];[0][m]overlay=(W-w)/2:(H-h)/2,setsar=1",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(end)], check=True)
        lst = Path(tmp) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts + [end]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", str(out)], check=True)
    with USED.open("a") as f:
        f.writelines(c.name + "\n" for c in pick)
    print(f"{out}（{len(pick)}本・{total + END_SEC:.1f}秒）")
    left = len(clips) - len(pick)
    if left:
        print(f"58秒を超えるので {left} 本は次のショートに回しました")
    subprocess.run(["open", "-R", str(out)])


if __name__ == "__main__":
    main()
