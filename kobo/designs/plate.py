#!/usr/bin/env python3
"""何個かの物を1枚の台に並べ、色を割り当てた 3MF を作る（Bambu Studio でそのまま開ける）。
  ~/.venv-kobo/bin/python kobo/designs/plate.py out/plate-badge-bookmark.3mf bookmark:60:90 badge:115:90
- name:x:y の name は out/ の STL の名前（name-base / -lines / -dots の3部品）。x, y は台の上の中心（台は 0〜180mm）
- 色はフィラメントの 1=白・2=黒・3=青。AMS lite の並びが違えば Bambu Studio で入れ替える
"""
import os, sys, zipfile, trimesh
out, specs = os.path.abspath(sys.argv[1]), sys.argv[2:]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
SLOT = {"base": 1, "lines": 2, "dots": 3}
objs, items, cfg, oid = [], [], [], 1
for spec in specs:
    name, x, y = spec.split(":")
    comps, parts = [], []
    for part, ext in SLOT.items():
        f = f"{name}-{part}.stl" if os.path.exists(f"{name}-{part}.stl") else (f"{name}.stl" if part == "base" else None)
        if f is None or not os.path.exists(f):   # 1色・2色の物は無い部品を飛ばす（1部品だけの物は name.stl を白に）
            continue
        m = trimesh.load(f)
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{oid}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        comps.append(f'<component objectid="{oid}"/>')
        parts.append(f'<part id="{oid}" subtype="normal_part"><metadata key="name" value="{name}-{part}"/><metadata key="extruder" value="{ext}"/></part>')
        oid += 1
    objs.append(f'<object id="{oid}" type="model"><components>{"".join(comps)}</components></object>')
    items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>')
    cfg.append(f'<object id="{oid}"><metadata key="name" value="{name}"/><metadata key="extruder" value="1"/>{"".join(parts)}</object>')
    oid += 1
model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="text/xml"/></Types>')
    z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr("3D/3dmodel.model", model)
    z.writestr("Metadata/model_settings.config", f'<?xml version="1.0" encoding="UTF-8"?><config>{"".join(cfg)}</config>')
print(out)
