#!/usr/bin/env bash
# Modern Web Guidance（Chromeチーム公開のコーディングエージェント向けスキル）を移行先プロジェクトに入れる。
# 使い方（移行先プロジェクトのルートで）: scripts/setup/modern-web-guidance.sh [--keep-telemetry]
# ルール: docs/rules/modern_web_guidance.md
set -euo pipefail

keep_telemetry=0
case "${1:-}" in
  "") ;;
  --keep-telemetry) keep_telemetry=1 ;;
  *) echo "使い方: $0 [--keep-telemetry]" >&2; exit 2 ;;
esac

for cmd in node npx claude jq git; do
  command -v "$cmd" >/dev/null || { echo "エラー: $cmd が見つかりません" >&2; exit 1; }
done
node_major=$(node -p 'process.versions.node.split(".")[0]')
[ "$node_major" -ge 22 ] || { echo "エラー: Node.js 22以上が必要です（現在 $(node -v)）" >&2; exit 1; }
[ -f CLAUDE.md ] || { echo "エラー: プロジェクトのルート（CLAUDE.mdがある場所）で実行してください" >&2; exit 1; }

[ "$keep_telemetry" = 1 ] || export DISABLE_TELEMETRY=1

claude plugin marketplace add GoogleChrome/modern-web-guidance --scope project
claude plugin install modern-web-guidance@googlechrome --scope project

settings=.claude/settings.json
if [ "$keep_telemetry" = 0 ]; then
  tmp=$(mktemp)
  jq '.env.DISABLE_TELEMETRY = "1"' "$settings" >"$tmp"
  cat "$tmp" >"$settings"
  rm -f "$tmp"
fi

echo "--- 動作確認（検索）"
npx -y modern-web-guidance@latest search "accessible form validation" | head -c 400
echo
echo "--- 完了。$settings をコミットし、CLAUDE.md §1に利用の有無と対象ブラウザを記録してください。"
echo "    スキルは次に開始するClaude Codeのセッション（または /reload-plugins）から使えます。"
