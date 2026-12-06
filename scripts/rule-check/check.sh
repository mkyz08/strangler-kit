#!/usr/bin/env bash
# 移行ルール（docs/rules/）に反する書き方が新システムのコードに残っていないかを検出する。
#
# 使い方: scripts/rule-check/check.sh <ルール集名[,ルール集名...]> <検査対象ディレクトリ...>
#   例:   scripts/rule-check/check.sh oracle,file backend
#   ルール集名: oracle（docs/rules/db/oracle.md）、file（docs/rules/file_output.md）等の
#   <名前>.patterns。common（docs/rules/db/common.md）は常に適用される。共通ルールのみなら common。
#
# 終了コード: 0=ヒットなし / 1=要確認箇所あり / 2=使い方の誤り
# ヒットは違反ではなく要確認箇所。migration-reviewerが1件ずつ判断し、06_checklist.mdに記録する。
# GNU grepを前提とする（Linux/WSL/Git Bash）。
set -u
dir="$(cd "$(dirname "$0")" && pwd)"

if [ $# -lt 2 ]; then
  echo "使い方: $0 <ルール集名> <検査対象ディレクトリ...>" >&2
  exit 2
fi
packs="$1"; shift

files=("$dir/common.patterns")
IFS=',' read -ra names <<< "$packs"
for pack in "${names[@]}"; do
  [ "$pack" = "common" ] && continue
  if [ ! -f "$dir/$pack.patterns" ]; then
    echo "ルール集が見つかりません: $dir/$pack.patterns" >&2
    exit 2
  fi
  files+=("$dir/$pack.patterns")
done

hits=0
while IFS=$'\t' read -r id flag regex desc; do
  case "$id" in ''|'#'*) continue ;; esac
  opts=(-rnE --include=*.java --include=*.kt --include=*.sql --include=*.xml
        --include=*.yml --include=*.yaml --include=*.properties --include=*.gradle --include=*.kts
        --exclude-dir=target --exclude-dir=build --exclude-dir=node_modules --exclude-dir=.git)
  [ "$flag" = "i" ] && opts+=(-i)
  out="$(grep "${opts[@]}" -e "$regex" "$@" 2>/dev/null)"
  if [ -n "$out" ]; then
    echo "[$id] $desc"
    echo "$out" | sed 's/^/    /'
    hits=$((hits + $(echo "$out" | wc -l)))
  fi
done < <(cat "${files[@]}")

if [ "$hits" -gt 0 ]; then
  echo "要確認箇所: ${hits}件（docs/rules/ の該当ルールIDを参照）"
  exit 1
fi
echo "要確認箇所: 0件"
exit 0
