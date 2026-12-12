#!/usr/bin/env bash
# 全件E2E（またはその一部）を、バックエンドとバッチ常駐を起動して実行し、終わったら自分が起動したプロセスだけ止める。
#
# 使い方:
#   scripts/e2e/run-full.sh [--worktree DIR] [--no-build] [--no-batch] [--log-dir DIR] [-- <playwrightの引数>]
#   例: scripts/e2e/run-full.sh                       # カレントのworktreeで全件
#       scripts/e2e/run-full.sh --no-build -- store-register   # jarを作り直さず、一部だけ
#
# 前提（`scaffold-foundation`で作る構成に合わせてある。違う場合は環境変数で上書きする）:
#   - worktreeのルートに`.env`（BACKEND_PORT・FRONTEND_PORT・DB_PORT）。DBは起動済み（docker compose up -d）
#   - バックエンド: backend/api/target/api.jar（API_JARで変更）。バッチ常駐: backend/batch/target/batch.jar（BATCH_JARで変更）
#   - フロントエンド: frontend/（Playwrightの`webServer`がviteを起動する）
#   - jarはworktreeのルートで起動する（`.env`を読ませるため。`docs/rules/parallel_sessions.md` §3）
#
# 注意（過去の失敗から）:
#   - バッチ常駐を起動しないと、定期タスクを待つE2E（バッチ系）が待ち切れて失敗する。既定で起動する（--no-batchで止める）
#   - `/actuator/health`は認証が要り401を返す。待ち合わせはヘルスチェックではなく、起動ログの「Started ...Application」で行う
#   - 設定のキャッシュ（既定60秒）が長いと、設定を切り替えるE2Eが反映を待ち切れない。SMARTSTORE_SETTINGS_CACHE_TTL=0sで起動する
#   - 止めるのは自分が起動したPIDだけ（`pkill -f`はworktreeをまたいで他のプロセスを止める）
set -u

WORKTREE="$(pwd)"
BUILD=1
BATCH=1
LOG_DIR=""
PW_ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --worktree) WORKTREE="$2"; shift 2 ;;
    --no-build) BUILD=0; shift ;;
    --no-batch) BATCH=0; shift ;;
    --log-dir) LOG_DIR="$2"; shift 2 ;;
    --) shift; PW_ARGS=("$@"); break ;;
    -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
    *) echo "不明な引数: $1（-hで使い方）" >&2; exit 2 ;;
  esac
done

cd "$WORKTREE" || { echo "worktreeに入れません: $WORKTREE" >&2; exit 2; }
[ -f .env ] || { echo ".envがありません（$WORKTREE）。.env.exampleをコピーしてください" >&2; exit 2; }
# .envの値を読む（コメント・空行は無視）
set -a; . ./.env; set +a
: "${BACKEND_PORT:?.envにBACKEND_PORTがありません}"
: "${DB_PORT:?.envにDB_PORTがありません}"
API_JAR="${API_JAR:-backend/api/target/api.jar}"
BATCH_JAR="${BATCH_JAR:-backend/batch/target/batch.jar}"
LOG_DIR="${LOG_DIR:-$(mktemp -d -t e2e-run.XXXXXX)}"
mkdir -p "$LOG_DIR"

listening() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

listening "$DB_PORT" || { echo "DB（ポート$DB_PORT）が起動していません。docker compose up -d を実行してください" >&2; exit 2; }
if listening "$BACKEND_PORT"; then
  echo "ポート$BACKEND_PORTは既に使われています。別のプロセス（他のworktreeではなく、このworktreeの起動済みのバックエンドか）を確認してください" >&2
  exit 2
fi

PIDS=()
cleanup() {
  for p in ${PIDS[@]+"${PIDS[@]}"}; do
    [ -n "$p" ] && kill "$p" 2>/dev/null
  done
}
trap cleanup EXIT INT TERM

if [ "$BUILD" = 1 ]; then
  echo "== jarのビルド（-DskipTests）"
  mvn -q -f backend/pom.xml package -DskipTests > "$LOG_DIR/build.log" 2>&1 || {
    echo "ビルドに失敗しました。$LOG_DIR/build.log を確認してください" >&2; tail -20 "$LOG_DIR/build.log" >&2; exit 2; }
fi

# --no-buildのとき、jarがソースより古いと、ジョブが登録されていない等で静かに失敗する（SmartStoreNET検証で、メール送信バッチのE2Eが2回、古いjarで静かに失敗した）
stale_check() { # jar
  local jar="$1"
  [ -f "$jar" ] || return 0
  local newer
  newer=$(find backend -path '*/src/*' -type f -newer "$jar" 2>/dev/null | head -1)
  if [ -n "$newer" ]; then
    echo "$jarがソース（$newer）より古いです。--no-buildを外してjarを作り直してください" >&2
    return 1
  fi
}
if [ "$BUILD" = 0 ]; then
  stale_check "$API_JAR" || exit 2
  [ "$BATCH" = 1 ] && { stale_check "$BATCH_JAR" || exit 2; }
fi

start() { # name jar logfile readyPattern
  local name="$1" jar="$2" log="$3" pattern="$4"
  [ -f "$jar" ] || { echo "$jarがありません（--no-buildにしていませんか）" >&2; return 1; }
  SPRING_PROFILES_ACTIVE="${SPRING_PROFILES_ACTIVE:-dev}" SMARTSTORE_SETTINGS_CACHE_TTL="${SMARTSTORE_SETTINGS_CACHE_TTL:-0s}" \
    nohup java -jar "$jar" > "$log" 2>&1 &
  local pid=$!
  PIDS+=("$pid")
  local i=0
  until grep -aq "$pattern" "$log"; do
    kill -0 "$pid" 2>/dev/null || { echo "$nameが起動中に終了しました。$log を確認してください" >&2; tail -20 "$log" >&2; return 1; }
    i=$((i + 1)); [ "$i" -gt 90 ] && { echo "$nameの起動が3分を超えました。$log を確認してください" >&2; return 1; }
    sleep 2
  done
  echo "== $name 起動（PID $pid）"
}

start "api" "$API_JAR" "$LOG_DIR/api.log" 'Started [A-Za-z]*Application' || exit 2
if [ "$BATCH" = 1 ]; then
  start "batch" "$BATCH_JAR" "$LOG_DIR/batch.log" 'Started [A-Za-z]*Application' || exit 2
else
  echo "== バッチ常駐は起動しません（--no-batch）。バッチ系のE2Eは失敗します"
fi

echo "== E2E開始（ログ: $LOG_DIR）"
( cd frontend && npx playwright test ${PW_ARGS[@]+"${PW_ARGS[@]}"} ) 2>&1 | tee "$LOG_DIR/e2e.log"
RC=${PIPESTATUS[0]}
echo "== E2E終了（終了コード $RC。ログ: $LOG_DIR）"
exit "$RC"
