# 現新橋（strangler-kit）

レガシーWebシステムを **React + Redux（TypeScript）/ Spring Boot / PostgreSQL** 構成へ、
[Claude Code](https://claude.com/claude-code) のエージェント・SKILLを使ってAI主体で移行するための
ツールキットです。

名前の由来: プロジェクトを通じて核に据えている「**現新一致**」（現行システムと新システムの業務結果を
一致させる、というこのツールの検証原則）から。現行（現）と新（新）の間を橋渡しする、という意味を込めています。

## 特徴

- **設計書ファースト**: 現状分析 → 画面設計 → API設計 → （人間レビュー）→ 実装 → 検証 → レビュー →
  （人間承認）という10ステップサイクルを、画面（Strangler Fig パターンでの移行単位）ごとに回します。
- **人間承認ゲート**: 設計レビューとリリース判定の2箇所は必ず人間が承認します。AIが自己判断で先に進むことはありません。
- **現新一致の検証**: 業務結果（表示データ・登録内容・計算結果）が現行システムと一致するかを毎回検証します。
  ただし認可チェックの欠如や平文パスワードのようなセキュリティ上の欠陥は、忠実に再現すべき仕様ではなく
  修正対象として明示的に除外します。
- **不明点は推測しない**: レガシーコードから意図が読み取れない場合、AIは仕様を勝手に決めず「未確定事項」として
  記録し、人間に確認を求めます。
- **DB移行ルール集**: 現行DB（Oracle等）とPostgreSQLの挙動の違い（空文字とNULL、`DATE`の時刻部分、
  並び順、文字列長の単位等）による移行間違いを、ID付きのルール集（`docs/rules/db/`）、共通基盤での
  一括決定、静的検出スクリプト（`scripts/rule-check/`）、実PostgreSQLでのテストの組み合わせで防ぎます。
  データ移行はシステム停止中に一括で行う前提で、変換要件を引き継ぎドキュメントに集約します。
- **移行後の改造のための情報を残す**: 移行中に見つけた現行のバグ・脆弱性、現新一致のために残した不自然な
  仕様、新システムの改善候補（重複したコード等）を課題・改善候補台帳に記録し、引き継ぎドキュメントに
  まとめます。移行中は記録に留め、対応範囲を広げません。
- **実機ブラウザでの検証を標準採用**: 単体テスト・curlでの結合確認だけでは、CORS設定漏れのようなブラウザの
  同一オリジンポリシーに起因する不具合を検出できません（検証中に実例あり）。Playwright E2Eテストを
  「任意」ではなく標準の検証手段として組み込んでいます。

## 構成

```
.
├── README.md
├── VERSION                 ← キットの版
├── CHANGELOG.md            ← 変更履歴（版ごとの変更）
├── docs/
│   ├── templates/          ← 設計書テンプレート一式（本ツールの中核）
│   │   ├── CLAUDE.template.md              新しいプロジェクトの CLAUDE.md の雛形
│   │   ├── migration_plan_template.md      全体移行計画書（docs/00_全体計画書.md）テンプレート
│   │   ├── foundation_design_template.md   共通基盤設計書テンプレート
│   │   ├── legacy_analysis_template.md     現状分析レポートテンプレート（画面）
│   │   ├── legacy_analysis_batch_template.md  現状分析レポートテンプレート（バッチ）
│   │   ├── legacy_analysis_report_template.md 現状分析レポートテンプレート（帳票）
│   │   ├── batch_design_template.md        バッチ設計書テンプレート
│   │   ├── report_design_template.md       帳票設計書テンプレート
│   │   ├── interface_design_template.md    外部連携設計書テンプレート
│   │   ├── units_inventory_template.md     移行単位一覧・進捗管理表テンプレート
│   │   ├── legacy_common_analysis_template.md 現行の共通部品の分析テンプレート
│   │   ├── pattern_guide_template.md       パターンガイドテンプレート
│   │   ├── components_catalog_template.md  共通部品カタログ（新システム）テンプレート
│   │   ├── schema_baseline_template.md     スキーマ一括変換テンプレート
│   │   ├── screen_design_template.md       画面設計書テンプレート
│   │   ├── api_design_template.md          API設計書テンプレート
│   │   ├── db_design_template.md           DB設計書（差分）テンプレート
│   │   ├── tables_inventory_template.md    テーブル一覧・移行管理表テンプレート
│   │   ├── findings_register_template.md   課題・改善候補台帳テンプレート
│   │   ├── glossary_template.md            用語集テンプレート
│   │   ├── test_spec_template.md           テスト仕様書テンプレート
│   │   ├── migration_checklist_template.md 移行完了チェックリストテンプレート
│   │   └── handover_template.md            引き継ぎドキュメントテンプレート
│   └── rules/              ← 移行ルール集
│       ├── db/             DB移行ルール（common.md: 共通 / oracle.md: Oracle固有 / sqlserver.md: SQL Server固有）
│       ├── lang/           現行の言語・フレームワーク固有の挙動（vbnet.md / aspnet_webforms.md。叩き台）
│       ├── file_output.md  ファイル入出力（CSV・固定長・Excel・PDF・メール）のルール
│       ├── japanese_text.md 日本語の文字と日本の業務（全角・桁数・検索の正規化・消費税の端数・和暦等）
│       ├── writing_style.md 人間が読める書き方（名前に意味を添える・要点を先に）
│       ├── crud_matrix.md  CRUD図（現行テーブル×移行単位。テーブル一覧から生成）
│       ├── inventory/      技術別の棚卸しガイド（dotnet_framework.md）
│       ├── modern_web_guidance.md Modern Web Guidance（推奨）の導入と使い方
│       ├── test_execution.md テストの実行範囲（全件は取り込みの1回に集約）
│       ├── scale_mode.md   規模モード（標準 / 大規模）の定義
│       ├── parallel_sessions.md 並行作業（サブシステムごとのworktree）の運用ルール
│       └── approval_gates.md 承認ゲートのまとめ方（リスクに応じた個別／まとめての承認）
├── scripts/
│   ├── rule-check/         ← 移行ルール違反の静的検出（check.sh と *.patterns。japanese.patternsは日本語の文字の扱い）
│   ├── spec/               ← 一覧類の生成（gen_crud.py: CRUD図、annotate_names.py: 名前に意味を添える）
│   ├── inventory/          ← 技術別の棚卸しスクリプト（dotnet.sh）
│   ├── e2e/                ← 全件E2Eの一括実行（run-full.sh: jarのビルド・api＋バッチ常駐の起動・E2E・停止）
│   ├── ledger/             ← 台帳の定型の追記・更新（ledger.py: 課題の採番、単位のステータス、カタログ、テーブル一覧、検証記録、チェックリスト、表の崩れ等の点検）
│   └── setup/              ← 前提の確認（check-prerequisites.sh）と導入（modern-web-guidance.sh）
└── .claude/
    ├── agents/             ← 移行用サブエージェント（legacy-analyzer, screen-designer, batch-designer,
    │                           report-designer, api-designer, backend-coder, frontend-coder,
    │                           test-engineer, migration-reviewer）
    └── skills/             ← 移行ワークフロー（kickoff-migration, analyze-common, scaffold-foundation, migrate-screen,
                                migrate-batch, migrate-report, integrate-unit, verify-migration,
                                handover-migration）
```

エージェント・SKILLの役割の詳細は `docs/templates/CLAUDE.template.md` を参照してください。

## 前提ツール

外部のSKILL・プラグインで必須のものはありません。次の開発ツールが必要です。そろっているかは
`scripts/setup/check-prerequisites.sh`で確認できます（確認だけで、インストールはしません）。

| 区分 | ツール | 用途 |
|---|---|---|
| 必須 | [Claude Code](https://claude.com/claude-code) | SKILLとサブエージェントの実行 |
| 必須 | Git | 案件リポジトリの管理、並行作業のworktree |
| 必須 | bashとGNUの`grep`・`find`（Linux・WSL・Git Bash） | ルール違反の静的検出、棚卸しスクリプト |
| 必須（既定値） | JDKとMaven | バックエンド（版は`scaffold-foundation`で確定） |
| 必須（既定値） | Node.jsとnpm | フロントエンド |
| 必須 | DockerとDocker Compose | ローカルのPostgreSQL、Testcontainersのテスト |
| 必須 | PlaywrightのChromium | E2Eテスト（`npx playwright install chromium`。環境によりOSのライブラリも必要） |
| 推奨 | [Modern Web Guidance](docs/rules/modern_web_guidance.md) | フロントエンドの実装・レビューの参考。Node.js 22以上、`jq`、ネットワーク |
| 任意（試行中） | [graphify](docs/rules/source_graph.md)（CLIと`graphify-mcp`） | 現行ソースを探す入口（大規模モード） |
| 条件による | 現行システムの実行環境 | 実機での現新比較（無ければ期待値との比較） |
| 条件による | 日本語フォント、`poppler-utils`と`poppler-data` | 帳票（PDF）の移行。`poppler-data`は日本語のPDFの文字の抽出（現新比較）に必要 |
| 任意 | Python 3 | CRUD図の生成・名前に意味を添えるスクリプト（`scripts/spec/`） |

## 使い方

1. このリポジトリの内容（`.claude/`, `docs/templates/`, `docs/rules/`, `scripts/`）を移行対象プロジェクトのルートにコピーする。
   写した版（`VERSION`）は、次の `CLAUDE.md` の「導入したキットの版」に書く。
2. `docs/templates/CLAUDE.template.md` をプロジェクトルートに `CLAUDE.md` として、
   `docs/templates/migration_plan_template.md` を `docs/00_全体計画書.md` としてコピーし、
   プロジェクト概要・技術スタックを埋める。
3. 移行対象のレガシーソース一式を `legacy/` に配置する。
4. （推奨）[Modern Web Guidance](docs/rules/modern_web_guidance.md)を入れます。`/kickoff-migration`の最初に
   導入を勧め、同意すれば設定まで実施します（手動なら`scripts/setup/modern-web-guidance.sh`。Node.js 22以上）。
5. Claude Codeで `/kickoff-migration` を実行し、画面棚卸し・現行アーキテクチャ概要を作成する（Phase 1）。
   大規模モードの場合は、続けて `/analyze-common` で現行の共通部品を分析する（Phase 1.2）。
6. `/scaffold-foundation` を実行し、認証方式・状態管理方針等の共通基盤を確定・実装する（Phase 1.5）。
7. 移行単位ごとに `/migrate-screen <SCR-ID>`・`/migrate-batch <BAT-ID>`・`/migrate-report <RPT-ID>` を実行し、
   標準10ステップサイクルで移行する（Phase 2）。
   複数の移行単位を並行して進める場合は、`docs/rules/parallel_sessions.md`に従い、サブシステムごとにgit worktreeを分けます。
   Claude Codeのセッション（オーケストレーター）は1つで、mainの作業ツリーで動かし、各worktreeでサブエージェントに作業させます
   （方式A。複数のセッションを動かす方式Bは例外）。リリース判定の承認後に`/integrate-unit <ID>`でmainに取り込みます。
8. 全Wave（全移行単位）のリリース判定が完了したら、`/handover-migration` を実行し、開発・保守担当者向けの
   引き継ぎドキュメント（`docs/03_引き継ぎ.md`）を作成する。

途中で作成される計画書・設計書・進捗管理表（`docs/00_全体計画書.md` 等）や、移行対象プロジェクト自体の
ソースコード（`legacy/` `backend/` `frontend/`）は、このツールキット自体のリポジトリには含めていません。
プロジェクトごとに別リポジトリで管理してください。

## キットの改善を取り込むとき

案件での検証で得た知見や、姉妹版（strangler-kit-ro）の改善をキット本体（ルール集・テンプレート・SKILL・エージェント定義・スクリプト）に入れるときは、次を守ります。

- **出典は名前と言葉で書く**: 「SmartStoreNETの検証（メール送信バッチのE2E）で」のように、検証した対象と画面・処理を言葉で書きます。案件の中の番号
  （単位ID・課題台帳のID・検証記録の番号）は、キットを読む人には意味が分からないので書きません（案件側の`docs/verification_log.md`が対応を持ちます）。
- **案件の固有の作りを一般の挙動として書かない**: 現行のアプリが自分で作った部品・表示・関数の名前を、言語・フレームワーク・DB製品の
  挙動のように書きません。例として出すときは「例: <対象>の<名前>」と明記し、ルールの本文は一般の言葉で書きます。
- **案件の値を入れない**: 接続先・パス・ポート・利用者名・テストデータの値・案件で決めた方針（言語・規模モード等）は入れません。
  方針は「〜の場合は」という条件付きの一般のルールにします。
- **READMEも直す**: ファイル・節・スクリプトの機能を足したら、このREADMEの構成の図と手順も同じコミットで直します
  （直さないと、READMEだけが古いまま残ります）。
- **変更履歴に足す**: 同じコミットで `CHANGELOG.md` の「未リリース」の節に1行足します（追加・変更・修正・削除のどれかに分けて）。

## 版とリリース

キットの版は `VERSION` に書き、リリースのときに Git のタグ（`v1.0.0` の形）と GitHub Release を作ります。変更は `CHANGELOG.md` に記録します。
案件に導入するときは、写した版を案件の `CLAUDE.md` の「導入したキットの版」に書いてください（後でキットの改善を取り込むとき、差分を追えるように）。

| 版 | 上げるとき |
|---|---|
| MAJOR | 案件の成果物の形が変わり、既にある案件で作り直し・移し替えが要る（テンプレートの章立て・ファイル名・テストの規約の変更等） |
| MINOR | 既にある案件がそのまま使える追加（ルール・スクリプトの機能・SKILLの手順・対応する技術） |
| PATCH | 誤記・スクリプトのバグの修正 |

リリースの手順: `CHANGELOG.md` の「未リリース」を版の番号と日付に改め、`VERSION` を書き換えてコミットし、タグを付けて push し、
その版の節を本文にして GitHub Release を作ります。

## 想定対象システム

レガシーWebシステム（画面に加えて、バッチ・帳票（PDF・Excel・CSV）・外部連携を含む）。規模に応じて
「標準モード」（目安: 〜5万行・画面〜30程度）と「大規模モード」を切り替えます（`docs/rules/scale_mode.md`）。
大規模モードでは、技術別の棚卸しスクリプト（`scripts/inventory/`。現在はC#/ASP.NET（.NET Framework）に対応）で
移行単位を機械的に洗い出し、サブシステム単位で分担して棚卸しします。さらに、現行の共通部品の先行分析、
スキーマの一括変換、パターンごとの参照実装とパターンガイド、共通部品カタログ、リスクに応じた承認の
まとめ方で、数百の移行単位を一貫した作りで進めます。特定の言語・フレームワークには
依存しません。サーバーサイドレンダリング型のWebシステムであれば、Controller/View/Service（または
Model）といった層構造を`legacy-analyzer`が読み解いて移行します。これまでJSP/Servlet、
Spring MVC + Thymeleaf構成（Java）での動作を確認しており、PHP等の他言語での検証も進めています。
