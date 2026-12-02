"""トップページ（英語 p/index.html・日本語 p/ja/index.html）の数字の行を、生成スクリプトから最新に保つ。

<b data-count="evidence">1115</b> のような要素の中身だけを書き換える。数字が変わらなければファイルに触らない。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "p"
TOPS = [ROOT / "index.html", ROOT / "ja" / "index.html"]


def set_count(key, n):
    for top in TOPS:
        s = top.read_text()
        new = re.sub(rf'(<b data-count="{key}">)\d+(</b>)', rf"\g<1>{n}\g<2>", s)
        if new != s:
            top.write_text(new)
