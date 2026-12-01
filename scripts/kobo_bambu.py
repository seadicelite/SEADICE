#!/usr/bin/env python3
"""Bambu Lab のクラウドから印刷履歴を取り、工房（/kobo/）の実測に自動で足す。

使い方:
  python3 scripts/kobo_bambu.py login     # 最初の1回（と鍵が切れたとき）。メールとパスワード、届いた確認コードを入れる
  python3 scripts/kobo_bambu.py peek      # 取れた履歴をそのまま見る（何も書かない。状態の番号を確かめる用）
  python3 scripts/kobo_bambu.py sync      # kobo/prints_auto.json に新しい印刷を足す（足したら終了コード 0、何もなければ 3）

- 非公式の API（Bambu の公式の公開 API ではない）。仕様が変わると止まる。止まっても工房の記録が増えないだけ
- 鍵（accessToken）は ~/.config/seadice/bambu.json（chmod 600）だけに置く。パスワードは保存しない。git に入れない
- 1回の実行で履歴を1回だけ取る（2026-11 に他のツールの取りすぎで Bambu が通信を止めたため。OrcaSlicer などの名乗りは使わない）
- 工房の設計図（kobo/items.json）と名前が合う印刷だけを記録する。私物の印刷は記録しない
"""
import getpass
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "kobo/items.json"
AUTO = ROOT / "kobo/prints_auto.json"
SETTINGS = ROOT / "kobo/bambu_settings.json"
CONF = Path.home() / ".config/seadice/bambu.json"
API = "https://api.bambulab.com"
UA = "seadice-kobo/1.0 (personal print log, 1 request/day)"
JST = timezone(timedelta(hours=9))


def req(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method)
    r.add_header("User-Agent", UA)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(r, timeout=30) as res:
            return res.status, json.loads(res.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}


def save_token(resp):
    CONF.parent.mkdir(parents=True, exist_ok=True)
    keep = {k: resp[k] for k in ("accessToken", "refreshToken", "expiresIn", "refreshExpiresIn") if k in resp}
    keep["savedAt"] = datetime.now(JST).isoformat(timespec="seconds")
    CONF.write_text(json.dumps(keep, indent=2))
    os.chmod(CONF, 0o600)
    exp = keep.get("expiresIn")
    print("鍵を保存しました:", CONF, f"（有効 {round(exp / 86400)}日）" if isinstance(exp, (int, float)) else "（有効期限は不明）")


def login():
    email = input("Bambu のメールアドレス: ").strip()
    pw = getpass.getpass("パスワード（保存しません）: ")
    st, r = req("POST", "/v1/user-service/user/login", {"account": email, "password": pw, "apiError": ""})
    if r.get("accessToken"):
        return save_token(r)
    if r.get("loginType") == "verifyCode":
        req("POST", "/v1/user-service/user/sendemail/code", {"email": email, "type": "codeLogin"})
        code = input("メールに届いた確認コード: ").strip()
        st, r = req("POST", "/v1/user-service/user/login", {"account": email, "code": code})
        if r.get("accessToken"):
            return save_token(r)
    if r.get("loginType") == "tfa":
        sys.exit("2段階認証（アプリの認証コード）のアカウントには、まだ対応していません。")
    sys.exit(f"ログインできませんでした（HTTP {st}）: {json.dumps(r, ensure_ascii=False)[:300]}")


def token():
    if not CONF.exists():
        sys.exit("鍵がありません。先に python3 scripts/kobo_bambu.py login を実行してください。")
    return json.loads(CONF.read_text())["accessToken"]


def tasks():
    st, r = req("GET", "/v1/user-service/my/tasks?limit=50&deviceId=", token=token())
    if st == 401:
        sys.exit(2)  # 鍵切れ。呼び出し側（kobo_bambu_daily.sh）が通知を出す
    if st != 200:
        sys.exit(f"履歴を取れませんでした（HTTP {st}）: {json.dumps(r, ensure_ascii=False)[:300]}")
    return r.get("hits", [])


def norm(s):
    return re.sub(r"[\s_.]+", "-", (s or "").lower())


def matcher():
    """印刷の題名（3MF の名前）→ 工房の設計図。ID か STL のファイル名が題名に入っていれば一致（長い方を優先）。"""
    d = json.loads(ITEMS.read_text())
    items = d if isinstance(d, list) else d["items"]
    keys = []
    for it in items:
        if it.get("draft"):
            continue
        names = {it["id"]} | {Path(f).stem for _, f in it.get("files", [])} | set(it.get("bambu_titles", []))
        keys += [(norm(n), it) for n in names]
    keys.sort(key=lambda k: -len(k[0]))

    def find(title):
        t = norm(title)
        return next((it for k, it in keys if k and k in t), None)
    return find


def to_row(t, it, cfg):
    status = cfg.get("status", {}).get(str(t.get("status")))
    if status is None:
        return None  # 印刷中など、結果がまだの物
    grams = round(float(t.get("weight") or 0), 1) or None
    secs = t.get("costTime")
    mats = sorted({a.get("filamentType") for a in t.get("amsDetailMapping") or [] if a.get("filamentType")})
    ypk = cfg.get("yen_per_kg")
    start = t.get("startTime") or t.get("endTime") or ""
    try:
        date = datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(JST).date().isoformat()
    except ValueError:
        date = start[:10]
    return {"task_id": t["id"], "item": it["id"], "name": it["name"], "date": date,
            "material": " / ".join(mats) or it.get("material", ""), "settings": t.get("plateName") or "",
            "minutes": round(secs / 60) if isinstance(secs, (int, float)) and secs else None,
            "grams": grams, "yen": round(grams / 1000 * ypk) if grams and ypk else None,
            "result": status, "source": "Bambu Lab の印刷履歴（自動）"}


def sync():
    cfg = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
    have = json.loads(AUTO.read_text()) if AUTO.exists() else []
    seen = {r["task_id"] for r in have}
    find = matcher()
    added = []
    for t in tasks():
        if t.get("id") in seen:
            continue
        it = find(t.get("title")) or find(t.get("designTitle"))
        if not it:
            continue
        row = to_row(t, it, cfg)
        if row:
            added.append(row)
    if not added:
        print("新しい印刷はありません")
        sys.exit(3)
    AUTO.write_text(json.dumps(sorted(have + added, key=lambda r: (r["date"], r["task_id"]), reverse=True),
                               ensure_ascii=False, indent=2) + "\n")
    for r in added:
        print("足した:", r["date"], r["name"], r["result"], r["minutes"], "分", r["grams"], "g")


def peek():
    find = matcher()
    for t in tasks():
        it = find(t.get("title")) or find(t.get("designTitle"))
        print(t.get("id"), "| status", t.get("status"), "|", t.get("title"), "|", t.get("designTitle"),
              "|", t.get("weight"), "g |", t.get("costTime"), "|", t.get("startTime"), "| ->", it["id"] if it else "（工房の物ではない）")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"login": login, "sync": sync, "peek": peek}.get(cmd, lambda: sys.exit(__doc__))()
