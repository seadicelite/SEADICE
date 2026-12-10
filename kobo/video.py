#!/usr/bin/env python3
"""工房の印刷の録画1本から、YouTube に出すもの一式を作る（2026-12-02）。

  python3 kobo/video.py 録画.mov --name "New SEADICE mark" --name-ja "SEADICE の新しいマーク" [--slug mark] \
      [--oneline "One line in English"] [--oneline-ja "日本語の1行"]
  動画の中の文字・タイトル・説明は英語が基本。日本語は YouTube の翻訳として入れ、日本の人には日本語で出る
  python3 kobo/video.py --upload ~/Movies/kobo/2026-12-01-mark [--privacy public]

作るもの（~/Movies/kobo/{録画の日付}-{slug}/）:
  long.mp4   横 1920×1080・約3分（印刷の全体を早送り、最後に仕上がりを2秒止める）
  short.mp4  縦 1080×1920・20秒（最初の1.5秒に仕上がり → 早送り）
  thumb.jpg  サムネ 1280×720（仕上がりのコマ＋品の名前）
  meta.json  タイトル・説明・タグ（ロングとショート）。手で直してから --upload してよい

文字は盛らない（「すごい」「話題」などは使わない）。音は入れない。
--upload は youtube-auto の認証（token.pickle）を使い、既定は非公開で上げる。
"""
import argparse, json, re, subprocess, sys, tempfile
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets/fonts/NotoSansJP-VariableFont_wght.ttf"
BRAND_BLUE = (47, 123, 255)
OUT_BASE = Path.home() / "Movies/kobo"
YT = Path.home() / "Developer/youtube-auto"
LABEL = "SEADICE CRAFT"  # 動画での名前（2026-12-02 ユーザー）
LONG_SEC, SHORT_SEC, HOOK = 180, 20, 1.5


def font(size, bold=True):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name("Bold" if bold else "Regular")
    except Exception:
        pass
    return f


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    return float(j["format"]["duration"]), j["streams"][0]["width"], j["streams"][0]["height"]


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)


def pill(draw, xy, text, f, pad=(22, 10), fill=(0, 0, 0, 150), color=(255, 255, 255, 255), anchor="la"):
    x, y = xy
    l, t, r, b = draw.textbbox((x, y), text, font=f, anchor=anchor)
    draw.rounded_rectangle((l - pad[0], t - pad[1], r + pad[0], b + pad[1]), radius=8, fill=fill)
    draw.text((x, y), text, font=f, fill=color, anchor=anchor)


def overlay_long(path, minutes, out_min):
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, (60, 56), LABEL, font(40))
    pill(d, (1860, 1024), f"{minutes} min → {out_min} min", font(36, False), anchor="rd")
    im.save(path)


def overlay_short(path, minutes, name=None):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, (540, 170), LABEL, font(46), anchor="mt")
    if name:  # 最初の1.5秒（仕上がり）にだけ出す
        pill(d, (540, 1560), name, font(64), anchor="mm", fill=(0, 0, 0, 170))
    pill(d, (540, 1700), f"{minutes} min → {SHORT_SEC} sec", font(48, False), anchor="mm")
    im.save(path)


def thumbnail(frame, path, name, minutes):
    im = Image.open(frame).convert("RGB").resize((1280, 720))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 520, 1280, 720), fill=(5, 5, 12, 200))
    d.rectangle((0, 520, 14, 720), fill=BRAND_BLUE + (255,))
    f = font(64)
    while d.textlength(name, font=f) > 1180 and f.size > 36:
        f = font(f.size - 4)
    d.text((52, 560), name, font=f, fill="white")
    d.text((52, 650), f"{minutes} min of 3D printing", font=font(38, False), fill=(220, 225, 235))
    pill(d, (1240, 40), LABEL, font(34), anchor="ra", fill=(5, 5, 12, 190))
    im.save(path, quality=90)


def make(src, name, slug, oneline, name_ja, oneline_ja):
    dur, w, h = probe(src)
    minutes = round(dur / 60)
    m = re.search(r"(\d{4}-\d{2}-\d{2})", src.name)
    day = m.group(1) if m else datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d")
    out = OUT_BASE / f"{day}-{slug}"
    out.mkdir(parents=True, exist_ok=True)
    long_sec = min(LONG_SEC, dur)
    out_min = max(1, round(long_sec / 60))
    tmp = Path(tempfile.mkdtemp())

    # 仕上がりのコマ（終わり5秒前。最後は手が入ることがあるため）
    last = tmp / "last.png"
    ff("-ss", max(0, dur - 5), "-i", src, "-frames:v", 1, last)
    thumbnail(last, out / "thumb.jpg", name, minutes)

    enc = ["-c:v", "h264_videotoolbox", "-b:v", "12M", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart"]

    # ロング: 早送り＋最後に2秒止める
    ol = tmp / "ol.png"
    overlay_long(ol, minutes, out_min)
    k = dur / (long_sec - 2)
    ff("-hwaccel", "videotoolbox", "-i", src, "-i", ol, "-filter_complex",
       f"[0:v]setpts=PTS/{k:.4f},fps=30,scale=1920:1080,tpad=stop_mode=clone:stop_duration=2[v];[v][1:v]overlay=0:0",
       "-t", long_sec, *enc, out / "long.mp4")

    # ショート: 縦に切り出し、最初の1.5秒は仕上がり、そのあと早送り
    os1, os2 = tmp / "os1.png", tmp / "os2.png"
    overlay_short(os1, minutes, name)
    overlay_short(os2, minutes)
    k2 = dur / (SHORT_SEC - HOOK)
    crop = "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920"
    ff("-loop", 1, "-t", HOOK, "-i", last, "-hwaccel", "videotoolbox", "-i", src, "-i", os1, "-i", os2,
       "-filter_complex",
       f"[0:v]{crop},fps=30,setsar=1[h0];[h0][2:v]overlay=0:0[h];"
       f"[1:v]setpts=PTS/{k2:.4f},fps=30,{crop},setsar=1[t0];[t0][3:v]overlay=0:0[t];"
       "[h][t]concat=n=2:v=1:a=0[v]",
       "-map", "[v]", "-t", SHORT_SEC, *enc, out / "short.mp4")

    speed = round(dur / (long_sec - 2))
    kobo = "https://seadice.win/kobo/"
    # 英語が基本、日本語は YouTube の翻訳（localizations）で出す（2026-12-02 ユーザー: 海外にも届ける）
    desc = "\n".join(([oneline] if oneline else []) + [
        f"A {minutes}-minute print on a Bambu Lab A1 mini, sped up {speed}x.",
        "",
        "🔴 Watch the 3D printer at work, live every day on this channel.",
        "",
        "SEADICE CRAFT:",
        kobo,
        "",
        "SEADICE is a one-person studio making apps and websites in Japan.",
        "https://seadice.win/",
    ])
    desc_ja = "\n".join(([oneline_ja] if oneline_ja else []) + [
        f"Bambu Lab A1 mini で {minutes}分かかった印刷を、{speed}倍の早送りにしました。",
        "使っているプリンター（紹介リンク）:",
        "https://jp.store.bambulab.com/referral/3dprinter?ref=EIQIYT01GJNU&skr=yes",
        "",
        "🔴 毎日のライブ配信で、3Dプリンターの作業風景が見られます。",
        "",
        "SEADICE CRAFT:",
        kobo,
        "",
        "SEADICE（シーダイス）は、個人でアプリとサイトを作っているスタジオです。",
        "https://seadice.win/",
    ])
    nj = name_ja or name
    tags = ["3D printing", "Bambu Lab", "A1 mini", "timelapse", "SEADICE", name, "3Dプリンター", "タイムラプス", nj]
    meta = {
        "long": {"file": "long.mp4", "title": f"{name} | {minutes}-min 3D print in {out_min} min | {LABEL}",
                 "description": desc, "tags": tags,
                 "ja": {"title": f"{nj}を3Dプリンターで刷る（{minutes}分を{out_min}分で）| {LABEL}", "description": desc_ja}},
        "short": {"file": "short.mp4", "title": f"{name}: {minutes}-min 3D print in {SHORT_SEC} sec #Shorts",
                  "description": desc, "tags": tags,
                 "ja": {"title": f"{nj}、{minutes}分の印刷を{SHORT_SEC}秒で #Shorts", "description": desc_ja}},
        "thumbnail": "thumb.jpg",
    }
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    for f in ("long.mp4", "short.mp4"):
        print(f, "%.1f秒" % probe(out / f)[0])
    print(out)
    return out


def upload(out, privacy):
    sys.path.insert(0, str(YT))
    import os
    os.chdir(YT)
    from upload import get_youtube_client  # youtube-auto の認証を使う
    from googleapiclient.http import MediaFileUpload
    meta = json.loads((out / "meta.json").read_text())
    yt = get_youtube_client()
    done = meta.get("uploaded", {})
    for key in ("long", "short"):
        if key in done:
            print(key, "上げ済み", done[key]); continue
        m = meta[key]
        body = {"snippet": {"title": m["title"][:100], "description": m["description"], "tags": m["tags"],
                            "categoryId": "26", "defaultLanguage": "en", "defaultAudioLanguage": "zxx"},
                "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
        if m.get("ja"):
            body["localizations"] = {"ja": {"title": m["ja"]["title"][:100], "description": m["ja"]["description"]}}
        r = yt.videos().insert(part="snippet,status,localizations" if m.get("ja") else "snippet,status", body=body,
                               media_body=MediaFileUpload(str(out / m["file"]), resumable=True)).execute()
        vid = r["id"]
        if key == "long":
            try:
                yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(out / meta["thumbnail"]))).execute()
            except Exception as e:  # 電話番号の確認が済んでいないチャンネルはサムネを設定できない
                print("サムネを設定できませんでした（YouTube Studio で手で設定）:", e)
        done[key] = f"https://youtu.be/{vid}"
        print(key, done[key])
        meta["uploaded"] = done
        (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("--name")
    ap.add_argument("--slug", default="print")
    ap.add_argument("--oneline", default="")
    ap.add_argument("--name-ja", default="")
    ap.add_argument("--oneline-ja", default="")
    ap.add_argument("--upload", type=Path)
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    a = ap.parse_args()
    if a.upload:
        upload(a.upload.expanduser(), a.privacy)
    elif a.src and a.name:
        make(Path(a.src).expanduser(), a.name, a.slug, a.oneline, a.name_ja, a.oneline_ja)
    else:
        ap.error("録画と --name、または --upload フォルダ")
