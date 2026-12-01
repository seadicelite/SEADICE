#!/usr/bin/env python3
"""共通の動き design/flutter/seadice_motion.dart を各アプリの lib/ にコピーする。

  python3 scripts/apply_app_motion.py ~/Developer/学習系/active-recall [...]

使い方は docs/flutter-howto.md の「共通の動き」。正本を直したら同じコマンドで再コピー。
"""
import shutil, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "design/flutter/seadice_motion.dart"

if len(sys.argv) < 2:
    sys.exit(__doc__)
for a in sys.argv[1:]:
    app = Path(a).expanduser()
    if not (app / "pubspec.yaml").exists():
        print(f"skip（pubspec.yaml なし）: {app}")
        continue
    shutil.copy(SRC, app / "lib/seadice_motion.dart")
    print(f"ok: {app}/lib/seadice_motion.dart")
