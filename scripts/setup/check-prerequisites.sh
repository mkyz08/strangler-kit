#!/usr/bin/env bash
# 本ツールの前提ツールがそろっているかを確認する。確認だけで、何もインストール・変更しない。
# 使い方: scripts/setup/check-prerequisites.sh
# 終了コード: 0=必須はそろっている / 1=必須に不足がある
# バックエンド・ビルドツールは既定値（Java・Maven）で確認する。scaffold-foundationで変えた場合は読み替える。
set -u
ng=0

ok()   { printf '  [OK]   %-18s %s\n' "$1" "$2"; }
fail() { printf '  [不足] %-18s %s\n' "$1" "$2"; ng=1; }
warn() { printf '  [注意] %-18s %s\n' "$1" "$2"; }
none() { printf '  [なし] %-18s %s\n' "$1" "$2"; }

version_of() { "$@" 2>&1 | grep -m1 -E '[0-9]+\.[0-9]+'; }

required() { # $1: コマンド, $2以降: バージョン表示の引数
  local cmd="$1" out; shift
  if ! command -v "$cmd" >/dev/null 2>&1; then fail "$cmd" "見つかりません"; return; fi
  # PATHにあっても起動できないことがある（共有ライブラリの不足等）ため、終了コードも確かめる。
  if out=$("$cmd" "$@" 2>&1); then ok "$cmd" "$(grep -m1 -E '[0-9]+\.[0-9]+' <<<"$out")"
  else fail "$cmd" "起動できません: $(head -n1 <<<"$out")"; fi
}

optional() { # $1: コマンド, $2: 用途
  if command -v "$1" >/dev/null 2>&1; then ok "$1" "$2"; else none "$1" "$2"; fi
}

echo "== 必須"
required claude --version
required git --version
for cmd in grep find; do
  if "$cmd" --version 2>/dev/null | grep -q GNU; then ok "GNU $cmd" "$(version_of "$cmd" --version)"
  else fail "GNU $cmd" "GNU版が必要です（Linux・WSL・Git Bash）"; fi
done
required java -version
required mvn -v
required node --version
required npm --version
required docker --version
if command -v docker >/dev/null 2>&1; then
  if docker compose version >/dev/null 2>&1; then ok "docker compose" "$(version_of docker compose version)"
  else fail "docker compose" "使えません"; fi
  if docker info >/dev/null 2>&1; then ok "Dockerの起動" "接続できます"
  else fail "Dockerの起動" "デーモンに接続できません（起動と権限を確認）"; fi
fi

echo "== E2Eテスト"
browsers="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
if compgen -G "$browsers/chromium*" >/dev/null; then ok "Chromium" "$browsers"
else warn "Chromium" "未取得（scaffold-foundationで npx playwright install chromium）"; fi

echo "== 帳票・日本語（帳票・画面イメージを扱う場合）"
for cmd in pdftotext pdfinfo; do
  if command -v "$cmd" >/dev/null 2>&1; then ok "$cmd" "PDF帳票の比較（poppler-utils）"
  else warn "$cmd" "PDF帳票を比べるときに必要（poppler-utils）"; fi
done
if [ -d /usr/share/poppler/cMap ] || [ -d /usr/local/share/poppler/cMap ]; then ok "poppler-data" "日本語のPDFのテキスト抽出"
else warn "poppler-data" "日本語のPDF（CIDフォント）のテキスト抽出に必要（docs/rules/file_output.md FILE-43）"; fi
if command -v fc-list >/dev/null 2>&1 && fc-list :lang=ja 2>/dev/null | grep -q .; then ok "日本語フォント" "帳票の生成・スクリーンショット"
else warn "日本語フォント" "帳票の日本語・スクリーンショットが豆腐（□）になる（fonts-noto-cjk等）"; fi

echo "== 任意"
optional python3 "CRUD図の生成（scripts/spec/gen_crud.py）・名前に意味を添える（annotate_names.py）"
node_major=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)
if [ "$node_major" -ge 22 ]; then ok "Node.js 22以上" "Modern Web Guidance（推奨）"
else warn "Node.js 22以上" "Modern Web Guidance（推奨）に必要です"; fi
optional jq "Modern Web Guidanceの導入スクリプト"
optional graphify "現行ソースのグラフ（試行中。docs/rules/source_graph.md）"
optional graphify-mcp "同上（MCPサーバー）"

echo
if [ "$ng" = 0 ]; then echo "必須の前提はそろっています。"; else echo "必須の前提に不足があります。"; fi
exit "$ng"
