#!/bin/zsh
# 毎朝 launchd（~/Library/LaunchAgents/win.seadice.kobo-bambu.plist）が実行する。
# 専用の作業場所（~/Developer/.seadice-kobo-bot、SEADICE の worktree）で origin/main に合わせ、
# Bambu の印刷履歴に新しい工房の印刷があれば、工房を作り直して main に push する（push で Actions が本番に出す）。
# 手元の SEADICE（作業中の変更がある）には触らない。
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
BOT="$HOME/Developer/.seadice-kobo-bot"
LOG="$HOME/Library/Logs/seadice-kobo-bambu.log"
exec >>"$LOG" 2>&1
echo "=== $(date '+%Y-%m-%d %H:%M')"
notify() { osascript -e "display notification \"$1\" with title \"SEADICE 工房\"" >/dev/null 2>&1; }

cd "$BOT" || { notify "自動記録の作業場所がありません"; exit 1; }
git fetch -q origin && git checkout -q -B kobo-bot origin/main || { notify "git の取得に失敗しました"; exit 1; }

python3 scripts/kobo_bambu.py sync
rc=$?
if [ $rc -eq 3 ]; then exit 0; fi                     # 新しい印刷なし
if [ $rc -eq 2 ]; then notify "Bambu の鍵が切れました。ターミナルで python3 scripts/kobo_bambu.py login"; exit 0; fi
if [ $rc -ne 0 ]; then notify "印刷履歴を取れませんでした（ログを見てください）"; exit 1; fi

python3 scripts/build_kobo.py || { notify "工房の作り直しに失敗しました"; exit 1; }
git add kobo/prints_auto.json p/kobo
git commit -q -m "工房: Bambu の印刷履歴から実測を自動で追加" || exit 0
for i in 1 2 3; do
  git pull -q --rebase origin main && git push -q origin HEAD:main && { notify "印刷の記録を工房に足しました"; exit 0; }
  sleep 20
done
notify "工房の push に失敗しました"; exit 1
