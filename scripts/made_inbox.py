#!/usr/bin/env python3
"""MADE IN SEADICE の注文の受信箱（seadiceweb の Firestore `made_orders`）。

  python3 scripts/made_inbox.py            # 新しい注文を受け取る → kobo/out/made/inbox/<注文番号>.txt に保存して、サーバーからは消す
  python3 scripts/made_inbox.py --keep     # サーバーから消さずに見るだけ
  python3 scripts/made_inbox.py --notify   # 新しい注文があれば Mac に通知だけ出す（受け取らない・消さない）

受け取った注文の 3MF は Claude Code で作る（2026-12-08 ユーザー決定）:
  ~/.venv-kobo/bin/python kobo/made_build.py "$(cat kobo/out/made/inbox/SC-XXXX.txt)"
注文コードの中に、画像（40×40の1色）・文字・URL・色・デザイン・NFC あり/なしが全部入っている。
gcloud にログイン済みであること（gcloud auth print-access-token が通る）。
"""
import argparse
import json
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT = "seadiceweb"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents/made_orders"
INBOX = Path(__file__).resolve().parent.parent / "kobo/out/made/inbox"
JST = timezone(timedelta(hours=9))
GCLOUD = "/opt/homebrew/bin/gcloud"


def call(url, method="GET"):
    tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {tok}", "x-goog-user-project": PROJECT})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read() or b"{}")


def orders():
    docs, page = [], None
    while True:
        d = call(BASE + "?pageSize=300" + (f"&pageToken={page}" if page else ""))
        docs += d.get("documents", [])
        page = d.get("nextPageToken")
        if not page:
            break
    out = []
    for doc in docs:
        f = doc.get("fields", {})
        at = datetime.fromisoformat(doc["createTime"].replace("Z", "+00:00")).astimezone(JST)
        out.append({"name": doc["name"], "at": at, "no": f.get("no", {}).get("stringValue", ""),
                    "code": f.get("code", {}).get("stringValue", ""), "lines": f.get("lines", {}).get("stringValue", ""),
                    "yen": int(f.get("yen", {}).get("integerValue", 0))})
    return sorted(out, key=lambda o: o["at"])


def notify(title, text):
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    subprocess.run(["osascript", "-e", f'display notification "{esc(text)}" with title "{esc(title)}" sound name "Glass"'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--notify", action="store_true")
    a = ap.parse_args()
    os_ = orders()
    if a.notify:   # 一度知らせた注文は、もう知らせない
        seen_f = INBOX / ".notified"
        seen = set(seen_f.read_text().split()) if seen_f.exists() else set()
        new = [o for o in os_ if o["name"].rsplit("/", 1)[1] not in seen]
        if new:
            notify("MADE IN SEADICE 新しい注文", f"{len(new)}件 ・ " + " / ".join(f"{o['no']} {o['yen']:,}円" for o in new[:3]))
            INBOX.mkdir(parents=True, exist_ok=True)
            seen_f.write_text("\n".join(seen | {o["name"].rsplit("/", 1)[1] for o in new}))
        return
    if not os_:
        print("新しい注文はありません")
        return
    INBOX.mkdir(parents=True, exist_ok=True)
    for o in os_:
        path = INBOX / f"{o['no']}.txt"
        if path.exists() and path.read_text() != o["code"]:   # 同じ番号の別の注文（4桁なのでまれに重なる）
            path = INBOX / f"{o['no']}-{o['at']:%m%d%H%M%S}.txt"
        path.write_text(o["code"])
        print(f"{o['at']:%m/%d %H:%M}  {o['no']}  {o['yen']:,}円  {o['lines']}\n  → {path}")
        if not a.keep:
            call(f"https://firestore.googleapis.com/v1/{o['name']}", "DELETE")
    print(f"\n{len(os_)}件" + ("（サーバーには残しています）" if a.keep else "（サーバーからは消しました）"))


if __name__ == "__main__":
    main()
