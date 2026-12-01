#!/usr/bin/env python3
"""ページに3タイプ（read=読ませる / show=魅せる / use=使う）のデザインを当てる。

design/base.css + design/{type}.css を minify して <head> 末尾に
<style id="sd-design"> として差し込み（既にあれば差し替え）、<body> に class="t-{type}" を付ける。
design/motion.css も同じ <style> に入れ、design/motion.js を </body> の前に <script id="sd-motion"> で差し込む。
CSSを直したら同じコマンドを再実行すれば全ページに反映される。

  python3 scripts/apply_page_type.py read p/blog/xxx/index.html ...
  python3 scripts/apply_page_type.py --refresh   # design/ を直した後、適用済みの全ページを各タイプで再適用
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPES = ("read", "show", "use")


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


def design_css(kind):
    return minify("".join((ROOT / f"design/{n}.css").read_text() for n in ("base", kind, "motion")))


def motion_js():
    js = (ROOT / "design/motion.js").read_text()
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    return "".join(l.strip() for l in js.splitlines())


def apply(path, kind, css=None, js=None):
    css = css or design_css(kind)
    js = js or motion_js()
    html = path.read_text(encoding="utf-8")
    stag = f'<script id="sd-motion">{js}</script>'
    if 'id="sd-motion"' in html:
        html = re.sub(r'<script id="sd-motion">.*?</script>', lambda _: stag, html, flags=re.S)
    else:
        i = html.rfind("</body>")
        html = html[:i] + stag + html[i:] if i >= 0 else html + stag
    tag = f'<style id="sd-design">{css}</style>'
    if 'id="sd-design"' in html:
        html = re.sub(r'<style id="sd-design">.*?</style>', lambda _: tag, html, flags=re.S)
    else:
        html = html.replace("</head>", tag + "</head>", 1)
    m = re.search(r"<body([^>]*)>", html)
    attrs = m.group(1)
    cm = re.search(r'class="([^"]*)"', attrs)
    if cm:
        classes = [c for c in cm.group(1).split() if c not in ("t-read", "t-show", "t-use")]
        new_attrs = attrs.replace(cm.group(0), f'class="{" ".join(classes + ["t-" + kind])}"')
    else:
        new_attrs = f' class="t-{kind}"' + attrs
    html = html[:m.start()] + f"<body{new_attrs}>" + html[m.end():]
    path.write_text(html, encoding="utf-8")


def refresh():
    css = {k: design_css(k) for k in TYPES}
    js = motion_js()
    count = dict.fromkeys(TYPES, 0)
    for f in (ROOT / "p").rglob("index.html"):
        m = re.search(r'<body[^>]*class="[^"]*\bt-(read|show|use)\b', f.read_text(encoding="utf-8"))
        if m:
            apply(f, m.group(1), css[m.group(1)], js)
            count[m.group(1)] += 1
    print(count)


def main():
    if sys.argv[1:] == ["--refresh"]:
        return refresh()
    if len(sys.argv) < 3 or sys.argv[1] not in TYPES:
        sys.exit(__doc__)
    kind = sys.argv[1]
    css, js = design_css(kind), motion_js()
    for f in sys.argv[2:]:
        apply(Path(f), kind, css, js)
    print(f"{kind}: {len(sys.argv) - 2} pages, {len(css)} bytes")


if __name__ == "__main__":
    main()
