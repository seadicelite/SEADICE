#!/usr/bin/env python3
"""今の本番（Firebase Hosting seadiceweb）に、指定したフォルダのファイルだけを差し替えて出す。

  python3 scripts/hosting_patch.py made            # p/made/ の中だけ差し替え（ほかのページは本番のまま）
  python3 scripts/hosting_patch.py made --dry-run  # 何が変わるかだけ見る

手元に未公開のページがあっても、`firebase deploy` と違ってそれらは出ない。
本番の最新リリースの全ファイル（ハッシュ）と設定をそのまま引き継ぎ、指定フォルダの分だけ入れ替えた新しい版を出す。
指定フォルダの中で手元から消えたファイルは、本番からも消す。gcloud にログイン済みであること。
"""
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

SITE = "seadiceweb"
API = "https://firebasehosting.googleapis.com/v1beta1/"
PUBLIC = Path(__file__).resolve().parent.parent / "p"


def tok():
    return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()


def call(method, url, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url if url.startswith("http") else API + url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {TOK}", "Content-Type": ctype, "x-goog-user-project": SITE})
    with urllib.request.urlopen(req) as r:
        t = r.read()
        return json.loads(t) if t else {}


def main():
    global TOK
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    TOK = tok()
    rel = call("GET", f"sites/{SITE}/channels/live/releases?pageSize=1")["releases"][0]
    ver = rel["version"]
    print(f"本番の今の版: {ver['name'].rsplit('/', 1)[1]}（{rel.get('releaseTime', '')}）")
    files, page = {}, ""
    while True:
        d = call("GET", f"{ver['name']}/files?pageSize=1000" + (f"&pageToken={page}" if page else ""))
        for f in d.get("files", []):
            files[f["path"]] = f["hash"]
        page = d.get("nextPageToken")
        if not page:
            break
    print(f"本番のファイル: {len(files)}")
    new, blobs = dict(files), {}
    for folder in a.folders:
        pre = "/" + folder.strip("/") + "/"
        local = {}
        for p in sorted((PUBLIC / folder.strip("/")).rglob("*")):
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(PUBLIC).parts):
                gz = gzip.compress(p.read_bytes(), mtime=0)
                h = hashlib.sha256(gz).hexdigest()
                local["/" + str(p.relative_to(PUBLIC))] = h
                blobs[h] = gz
        gone = [k for k in files if k.startswith(pre) and k not in local]
        changed = [k for k, h in local.items() if files.get(k) != h]
        for k in gone:
            new.pop(k)
        new.update(local)
        print(f"{pre}: 変更 {len(changed)}・消す {len(gone)}")
        for k in changed:
            print("  ~", k)
        for k in gone:
            print("  -", k)
    if new == files:
        print("変更はありません")
        return
    if a.dry_run:
        return
    v = call("POST", f"sites/{SITE}/versions", {"config": ver.get("config", {})})
    r = call("POST", f"{v['name']}:populateFiles", {"files": new})
    need = r.get("uploadRequiredHashes", [])
    for h in need:
        call("POST", f"{r['uploadUrl']}/{h}", raw=blobs[h], ctype="application/octet-stream")
    print(f"アップロード: {len(need)}")
    call("PATCH", f"{v['name']}?update_mask=status", {"status": "FINALIZED"})
    call("POST", f"sites/{SITE}/releases?versionName={v['name']}", {"message": "hosting_patch: " + " ".join(a.folders)})
    print(f"公開しました: {v['name'].rsplit('/', 1)[1]}")


if __name__ == "__main__":
    sys.exit(main())
