# CLAUDE.md

このファイルは、レガシーWebシステム → React/Redux移行プロジェクトにおける、AIエージェント（Claude Code）
への恒久指示です。**このファイルは「現新橋（strangler-kit）」を新しい移行プロジェクトに導入する際、
プロジェクトルートに `CLAUDE.md` としてコピーし、そのプロジェクト固有の内容（技術スタック・進捗・
更新履歴）を書き足しながら育てていくための雛形です。** プロジェクトの進行に合わせて随時更新してください
（`kickoff-migration`実行時点で「Phase 1」等、現在のフェーズをここに書き足していく想定）。

## 1. プロジェクト概要

- レガシーWebシステム（画面・バッチ・帳票・外部連携）を、React/Redux + Spring Boot構成へ、
  設計書ファースト・AIエージェント主体で移行するためのプロジェクトです。
- **導入したキットの版: <`VERSION`の値（例: 1.0.0）>**（<導入日>。キットの改善を取り込んだら版と日付を書き換え、§10 に記録する。
  変更の内容はキットの`CHANGELOG.md`）。
- **規模モード: <標準 / 大規模>**（`kickoff-migration`で現行の規模を計測し、ユーザーが決定する。
  `docs/rules/scale_mode.md`。目安は標準: 〜5万行・画面〜30程度、大規模: それを超える）。
- **並行作業: <する（方式A／方式B） / しない>**（複数の移行単位を同時に進めるか。`scaffold-foundation`でユーザーが決定する。
  「する」場合は`docs/rules/parallel_sessions.md`に従い、サブシステムごとにgit worktreeを分け、移行作業はworktreeで行う。
  方式A（既定）はClaude Codeのセッション（オーケストレーター）を1つにし、mainの作業ツリーで動かして各worktreeで
  サブエージェントに作業させる。方式B（例外）は複数のセッションを動かす。mainへの取り込みは`integrate-unit`で1つずつ行う）。
- **現行ソースのグラフ: <あり（`<graph.jsonの絶対パス>`。`source_file`は`<作成したディレクトリ>`からの相対パス） / なし>**
  （graphifyで現行ソースのクラス・呼び出し関係をグラフにしたか。「あり」の場合、現行ソースを探すときは
  `docs/rules/source_graph.md`に従い、まずグラフに問い合わせる。根拠は必ずソースの該当行から取る。「なし」の場合は
  従来どおり`Grep`・`Glob`・`Read`で調べる。グラフの利用は試行中）。
- **Modern Web Guidance: <利用する（対象ブラウザ: Baseline Widely available） / 利用しない>**
  （導入を推奨。`kickoff-migration`の最初に勧めて設定する。使い方は`docs/rules/modern_web_guidance.md`）。
- 実装・設計・検証の大部分をAIエージェントに担わせる前提でプロジェクトを構成しています。
- 全体計画は `docs/00_全体計画書.md`（`kickoff-migration`実行前に`docs/templates/migration_plan_template.md`から
  プロジェクト固有の内容で作成すること）
  を必ず参照してください。本ファイルとの内容の重複がある場合、詳細・背景は計画書側が正、
  「今この瞬間どう動くべきか」の実務指示は本ファイルが正とします。

## 2. 技術スタック

| レイヤー | 現行 | 移行後 |
|---|---|---|
| フロントエンド | （現状分析で確定・記入） | TypeScript（ES6+）+ React + Redux（Redux Toolkit） |
| バックエンド | （現状分析で確定・記入） | Spring Boot（REST API） |
| DB | （現状分析で確定・記入） | PostgreSQL |

`scaffold-foundation`実行時、`docs/02_共通基盤設計書.md`（`docs/templates/foundation_design_template.md`
に既定値を記載済み）で以下を確定してください。**既定値は無断で採用せず、着手前にユーザーへ選択肢として
一括提示し、確認を得てから確定します**（例:「ビルドツールはMavenを既定値としていますが、Gradleへの
変更も可能です」のように、既定値と代替案を並べて示す。1項目ずつ逐一質問するのではなく、主要な選定を
まとめて1回で確認する）。

**バックエンド既定値**

| 項目 | 既定値 |
|---|---|
| JDK | 実行時点の最新LTS（実行環境の制約があればそれに従う） |
| ビルドツール | Maven |
| フレームワーク | Spring Boot 実行時点の最新安定版（メジャーを固定しない。公開1か月未満の.0は1つ前のマイナーの最新修正版） |
| DBマイグレーション | Flyway |
| 認証 | Spring Security + JWT（レスポンスボディでトークン返却、`localStorage`等への永続化はしない） |
| バリデーション | Bean Validation（`jakarta.validation`） |
| エラーハンドリング | `@RestControllerAdvice`、統一形式 `{code, message, details}` |
| テスト | JUnit 5 + Mockito + AssertJ + `spring-boot-starter-test`（`@WebMvcTest`でController層をスライステスト）。テストDBはTestcontainersの実PostgreSQLに統一し、H2は使わない（H2では実際のテーブル定義も現行DBとの挙動の違いも検証できない） |
| PostgreSQL | 最新の安定版メジャーバージョン（`scaffold-foundation`実行時点で確認して番号を確定。本番・ローカル・テストで統一） |
| ローカルDB | Docker Compose（`postgres:<確定したメジャーバージョン>-alpine`） |

**フロントエンド既定値**

| 項目 | 既定値 |
|---|---|
| ビルドツール | Vite |
| フレームワーク | React 実行時点の最新安定版 |
| 状態管理 | Redux Toolkit + RTK Query |
| ルーティング | React Router v6（data router） |
| CSSフレームワーク | Tailwind CSS（代替案: 現行システムが使用しているCSSフレームワークをReact向けの形で踏襲することも可） |
| フォーム | 追加ライブラリなし。`useState`による手動バリデーション＋共通`FormErrorAlert`/`FlashMessageBanner`コンポーネント |
| テスト | Vitest + React Testing Library |
| E2E | **Playwright を標準採用する（任意ではない）** |
| Lint/Format | ESLint + typescript-eslint + Prettier、または`npm create vite`既定のoxlintでも可（どちらでもよい） |

**E2Eを標準採用する理由**: curlでの結合確認やVitestのモックテストはブラウザのCORS制約を受けないため、
CORS設定漏れのようなブラウザでしか顕在化しない不具合をすり抜ける（検証中に実例あり:
`SecurityConfig`にCORS設定が丸ごと欠落していたが、単体テスト61件・結合テストのcurl確認をすべて
通過した後、実際にブラウザからログインして初めて発覚した）。`scaffold-foundation`で
`frontend/playwright.config.ts`・`frontend/e2e/`を用意し、各画面の`test-engineer`が最低限
ハッピーパスのE2Eテストを追加する。

確定した内容は本セクションにも要約を追記してください。

## 3. ディレクトリ構成

```
<project-root>/
├── CLAUDE.md                    ← 本ファイル（プロジェクトごとにこの雛形からコピーして育てる）
├── docs/
│   ├── 00_全体計画書.md     ← 全体計画書（プロジェクト開始時に作成）
│   ├── 01_現行アーキテクチャ概要.md  ← 現行アーキテクチャ概要（kickoff-migrationが作成）
│   ├── 02_共通基盤設計書.md  ← 共通基盤設計書（scaffold-foundationが作成、Wave1着手前に必須）
│   ├── 03_引き継ぎ.md           ← 引き継ぎドキュメント（handover-migrationが作成、全移行単位の完了後に1回）
│   ├── units_inventory.md       ← 移行単位一覧・進捗管理表（画面・バッチ・帳票・外部連携）
│   ├── tables_inventory.md      ← テーブル一覧・移行管理表（現行DBの全テーブルの扱い）
│   ├── findings_register.md     ← 課題・改善候補台帳（バグ・脆弱性・改善候補。移行後の改造のための情報）
│   ├── components_catalog.md    ← 新システムの共通部品カタログ（設計前に確認する）
│   ├── schema_baseline.md       ← スキーマ一括変換の記録（大規模モード）
│   ├── common/                  ← 現行の共通部品の分析（<CMN-ID>_<名前>/。analyze-commonが作成）
│   ├── patterns/                ← パターンガイド（<パターン名>.md。参照実装の完了後に作成）
│   ├── templates/               ← 設計書テンプレート一式（本ツールの一部）
│   ├── rules/                   ← 移行ルール集（本ツールの一部）。db/: 現行DB→PostgreSQLの違い、
│   │                               file_output.md: ファイル入出力、inventory/: 技術別の棚卸しガイド、
│   │                               scale_mode.md: 規模モード、parallel_sessions.md: 並行作業、
│   │                               approval_gates.md: 承認ゲートのまとめ方、source_graph.md: 現行ソースのグラフ、
│   │                               japanese_text.md: 日本語の文字と日本の業務、writing_style.md: 人間が読める書き方、
│   │                               crud_matrix.md: CRUD図、test_execution.md: テストの実行範囲
│   ├── glossary.md              ← 用語集（業務用語・画面の表示・現行と新システムの名前の対応。analyze-commonが作成）
│   ├── crud/                    ← CRUD図（現行テーブル×移行単位。テーブル一覧から生成。手で編集しない）
│   ├── screens/                 ← 画面ごとの設計書実体（<SCR-ID>_<画面名>/ 配下）
│   ├── batches/                 ← バッチごとの設計書実体（<BAT-ID>_<バッチ名>/ 配下）
│   ├── reports/                 ← 帳票ごとの設計書実体（<RPT-ID>_<帳票名>/ 配下）
│   └── interfaces/              ← 外部連携ごとの設計書実体（<IF-ID>_<連携名>/ 配下）
├── legacy/                      ← 現行レガシーシステムのソース一式（配置待ち）
├── backend/                     ← 新Spring Bootバックエンド
├── frontend/                    ← 新React/Reduxフロントエンド
├── scripts/
│   ├── rule-check/              ← 移行ルール違反の静的検出（本ツールの一部。`japanese`は日本語の文字の扱い）
│   ├── spec/                    ← 一覧類の生成（CRUD図`gen_crud.py`・名前に意味を添える`annotate_names.py`。本ツールの一部）
│   ├── setup/                   ← 前提ツールの確認（`check-prerequisites.sh`）等（本ツールの一部）
│   └── inventory/               ← 技術別の棚卸しスクリプト（本ツールの一部）
└── .claude/
    ├── agents/                  ← 移行用サブエージェント定義（本ツールの一部）
    └── skills/                  ← 移行ワークフロー（SKILL、本ツールの一部）
```

## 4. 進め方の大原則

1. **設計書ファースト**: 実装前に必ず設計書（現状分析・画面設計・API設計）を作成し、人間の承認を得てから実装に着手する。
2. **画面単位のストラングラー移行**: 1画面を1移行単位とし、`docs/00_全体計画書.md` §5 の10ステップサイクルで進める。
3. **現新一致の原則**: 見た目（UI）は刷新してよいが、入力に対する業務結果（計算・登録内容・表示データ）は現行と一致させる。
   **例外**: 認可チェックの欠如、平文パスワード、ハードコードされたバックドア等のセキュリティ上の欠陥は対象外とする
   （現状分析書「11. セキュリティ上の懸念点」に記載し、修正すること自体を移行の目的とする。詳細は
   `docs/00_全体計画書.md` §3.3）。
   **現行のバグ（脆弱性以外）の扱い**: 現行の挙動が明らかに誤っている場合も、既定は現行どおり再現する
   （直すと業務結果が変わり、現新一致の検証が成り立たなくなるため）。修正するのは、`legacy-analyzer`が
   未確定事項として挙げ、ユーザーが設計レビューで修正を承認した場合のみとし、承認された修正は
   `02_screen_design.md` §10に「業務結果に影響する変更」として記載する。どちらの場合も原則8の台帳に記録する。
4. **不明点は推測しない**: レガシーコードの意図が読み取れない、仕様が曖昧、DB/API定義に矛盾がある等の場合は、
   設計書に「未確定事項」として明記し、実装を進めず人間に確認する。仕様を勝手に決めて実装しない。
5. **人間承認ゲート**: 設計レビュー完了時、リリース判定時の2箇所は必ず人間の承認を経る。AIエージェントはここを自己判断で通過しない。
6. **テンプレート厳守**: 設計書は `docs/templates/` のテンプレートに従って作成する。独自フォーマットで作らない。
7. **ドキュメントの一貫性維持**: 後続工程で前工程の記載が誤り・古いと判明した場合（画面名の誤認識、
   サンプルコードのフィールド名が確定仕様と食い違う、既にリリース済みの他画面に手を入れたが設計書側の
   更新が漏れている等）、気づいたエージェントが上流ドキュメントの該当箇所（見出しを含む）を修正する。
   全文修正が難しい場合は、その場に訂正の注記を残す。「後で誰かが直すだろう」で放置しない。
   なお `docs/03_引き継ぎ.md`（`handover-migration`が作成する引き継ぎドキュメント）は各種設計書・
   チェックリストの要約であり正本ではない。参照元（`docs/02_共通基盤設計書.md`、`06_checklist.md`等）
   が更新された場合、全文を再生成するのではなく該当箇所（特に§4主要設計判断、§6既知の制約、
   §7移行後の改造に向けた情報）のみを差分更新する。
8. **移行後の改造のための情報を残す**: 移行後の改造は本プロジェクトの対象外だが、改造する人が判断に使える
   情報は残す。現行のバグ・脆弱性、現新一致のために残した不自然な仕様、新システムの改善候補（重複した
   コード、暫定的な実装、性能面の懸念、テストが薄い箇所等）に気づいたエージェントは、完了報告に
   「台帳候補」として記載し、オーケストレーター（メインエージェント）が`docs/findings_register.md`
   （課題・改善候補台帳）に追記する（サブエージェントが並列実行されるとIDが重複するため、台帳への書き込みは
   オーケストレーターに一本化する）。**記録することと直すことは別**であり、
   新システムの改善候補は移行中には対応しない（設計書にないリファクタリングをしない）。「後で誰かが
   記録するだろう」で放置しない。
9. **人間が読める書き方**: 設計書は現行システムを知らない人が読み、移行後も使い続ける正本。テーブルの物理名には論理名
   （例: `t_order`（受注））、コード値・設定値・権限には意味、台帳IDには件名、単位IDには名前を添え、設計書の冒頭に要点を置き、
   本文は業務の言葉で書く（`docs/rules/writing_style.md`。用語は`docs/glossary.md`）。
10. **日本語を中心に**: 本キットは日本のシステムの移行に使う。表示言語の既定は日本語、テストデータには日本語を入れ、
   日本語の文字（前後の空白・全角/半角・桁数・検索の正規化・文字コード）と日本の業務（消費税の端数・インボイス・和暦・
   締め日と休日）を、現行と同じ結果になるように設計・実装・テストする（`docs/rules/japanese_text.md`・`docs/rules/file_output.md`）。

## 5. サブエージェント一覧（`.claude/agents/`）

| エージェント名 | 役割 | 入力 | 出力 |
|---|---|---|---|
| `legacy-analyzer` | 移行単位（画面・バッチ・帳票）のソースを読み解き現状分析書を作成 | `legacy/` 配下の該当ソース | `01_legacy_analysis.md` |
| `screen-designer` | 現状分析を基に新画面（React/Redux）を設計 | `01_legacy_analysis.md` | `02_screen_design.md` |
| `batch-designer` | 現状分析を基にバッチ（Spring Batch）と、それが使う外部連携を設計 | バッチの`01_legacy_analysis.md` | `02_batch_design.md`、外部連携の`02_interface_design.md`（必要に応じ `04_db_design.md`） |
| `report-designer` | 現状分析を基に帳票（PDF・Excel・CSV）を設計 | 帳票の`01_legacy_analysis.md` | `02_report_design.md` |
| `api-designer` | 新API・DB差分を設計（帳票のダウンロードAPIを含む） | `01_legacy_analysis.md`, `02_screen_design.md` | `03_api_design.md`（必要に応じ `04_db_design.md`） |
| `backend-coder` | Spring Boot側の実装 | `03_api_design.md`, `04_db_design.md`（`01_legacy_analysis.md`と現行コードも参照。正は設計書） | `backend/` 配下のコード＋単体テスト |
| `frontend-coder` | React/Redux側の実装 | `02_screen_design.md`, `03_api_design.md`（`01_legacy_analysis.md`と現行コードも参照。正は設計書） | `frontend/` 配下のコード＋単体テスト |
| `test-engineer` | テスト仕様作成・現新比較検証 | 上記設計書一式＋実装 | `05_test_spec.md`、結合/E2Eテスト |
| `migration-reviewer` | 実装と設計書の整合性・コード品質レビュー | 実装一式・設計書一式 | レビュー結果、`06_checklist.md` 更新 |

エージェントは移行単位の種類に応じたフォルダ（`docs/screens/`・`docs/batches/`・`docs/reports/`・
`docs/interfaces/`の`<ID>_<名前>/`）に成果物を作成・更新することを前提に動く。

大規模モードの流れ（パターンと参照実装、スキーマ一括変換、承認のまとめ方）は`docs/rules/scale_mode.md`を参照。

`kickoff-migration`・`scaffold-foundation`・`handover-migration`は、個別画面ではなくプロジェクト全体を
横断する1回限りのタスクのため、専用のサブエージェントを介さずオーケストレーター（メインエージェント）が
直接調査・作成する。

## 6. SKILL一覧（`.claude/skills/`）

| SKILL | 用途 | 実行タイミング |
|---|---|---|
| `kickoff-migration` | 規模を計測して規模モードを決め、レガシー全体を棚卸して移行単位一覧・テーブル一覧・優先順位・現行アーキテクチャ概要を作成 | Phase 1の開始時（`legacy/` にソース配置後）に1回 |
| `analyze-common` | 現行の共通部品（社内フレームワーク・基底クラス・共通ライブラリ）を1回だけ分析し`docs/common/`に記録 | Phase 1.2（`kickoff-migration`の後、`scaffold-foundation`の前）。大規模モードでは必須 |
| `scaffold-foundation` | 認証方式・状態管理方針等を共通基盤設計書として確定し、backend/frontendの雛形を作成 | Phase 1.5（`kickoff-migration`完了後、Wave1着手前）に1回 |
| `migrate-screen` | 1画面分の移行を10ステップサイクルで一気通貫に実行 | 画面ごとにPhase 2で実行（`scaffold-foundation`完了後） |
| `migrate-batch` | バッチ1本（と、それが使う外部連携）の移行を同じサイクルで実行 | バッチごとにPhase 2で実行 |
| `migrate-report` | 帳票1件の移行を同じサイクルで実行 | 帳票ごとにPhase 2で実行 |
| `integrate-unit` | 並行作業時に、リリース判定が承認された作業用ブランチ（サブシステムのworktree）をmainに取り込む（追従・衝突解消・全テスト・他のworktreeの追従） | 並行作業をする場合、各移行単位のリリース判定承認後（1つずつ） |
| `verify-migration` | 特定の移行単位の現新比較検証を単独で再実行 | 実装修正後の再検証、リリース判定前の最終確認など |
| `handover-migration` | 開発・保守担当者向けの引き継ぎドキュメント（`docs/03_引き継ぎ.md`）を作成 | 全Wave（全移行単位）のリリース判定承認後に1回 |

`migrate-screen` は `docs/02_共通基盤設計書.md` が存在しない場合、`scaffold-foundation` が未実施と判断して
先にそちらの実行を確認する（認証方式・状態管理方針を画面ごとに個別判断させないため）。
`handover-migration`は`docs/units_inventory.md`の全移行単位のステータスが「完了」または「スコープ外」
（ユーザーが明示的に移行しないと決めた単位）であることを前提とする。それ以外の未完了画面があれば実行前に
ユーザーへ確認する。「スコープ外」はAIエージェントが自己判断で付与してはならない。

## 7. 設計書格納規約

各画面は `docs/screens/<SCR-ID>_<画面名>/` にフォルダを作成し、以下のファイル名で統一する。

```
docs/screens/SCR-001_ログイン/
├── 01_legacy_analysis.md
├── 02_screen_design.md
├── 03_api_design.md
├── 04_db_design.md      (差分がある場合のみ)
├── 05_test_spec.md
└── 06_checklist.md
```

バッチ・帳票・外部連携も同じ考え方で、以下のファイル名に統一する（`03_api_design.md`はAPIが必要な場合のみ）。

```
docs/batches/BAT-001_<バッチ名>/      01_legacy_analysis.md, 02_batch_design.md, (03_api_design.md), (04_db_design.md), 05_test_spec.md, 06_checklist.md
docs/reports/RPT-001_<帳票名>/        01_legacy_analysis.md, 02_report_design.md, (03_api_design.md), (04_db_design.md), 05_test_spec.md, 06_checklist.md
docs/interfaces/IF-001_<連携名>/      02_interface_design.md（その連携を最初に移行する単位の中で作成）
```

IDは `docs/units_inventory.md` で採番・管理する（`SCR-`・`BAT-`・`RPT-`・`IF-`＋3桁連番）。

現行DBの全テーブルの扱い（移行する/移行しない/未定）と、新スキーマに作成・変更した単位は
`docs/tables_inventory.md`で管理する。`04_db_design.md`はその画面の差分のみを扱うため、テーブル全体を
見渡すときは同ファイルを起点にする。「移行しない」はユーザーの明示的な指示でのみ付与する。

## 8. コーディング規約

- フロントエンド: TypeScript strict mode、Redux Toolkit + RTK Queryを標準採用（§2参照）。クラスコンポーネントは
  使わず関数コンポーネント＋Hooksに統一。スタイリングはTailwind CSSのユーティリティクラスに統一し、
  antd/MUI等のコンポーネントライブラリは導入しない。フォームは新規ライブラリを導入せず`useState`による
  手動バリデーション＋共通`FormErrorAlert`/`FlashMessageBanner`（Wave2着手時に確立、詳細は`docs/02_共通基盤設計書.md`）。
- バックエンド: Spring Bootの標準レイヤードアーキテクチャ（Controller / Service / Repository / Entity・DTO）を
  機能単位パッケージング（`<basePackage>.<screen機能ドメイン>.*`）で踏襲。共通例外は`@RestControllerAdvice`に
  集約し、統一エラー形式`{code, message, details}`に従う。
- DB: `docs/02_共通基盤設計書.md` §5（DB移行方針）と`docs/rules/db/`のルール集に従う。型対応・空文字・
  照合順序・タイムゾーン等を画面ごとに判断しない。原則JPAで書き、現行のSQLをそのまま移植しない。
  `scripts/rule-check/check.sh`の要確認箇所は`migration-reviewer`が1件ずつ判断する。
- 命名・Lint/Formatterルールの詳細、および§2の既定値からの変更点はPhase 1（`kickoff-migration`/
  `scaffold-foundation`）確定後に追記する。
- **テスト層の使い分け**: 単体テスト（Vitest/JUnit）とcurlでの結合確認は「ロジックが正しいか」を検証する。
  「実際のブラウザから疎通できるか」（CORS、Cookie、実際のフォーム操作等）はPlaywright E2Eでしか
  検証できないため、両方を実施して初めて検証完了とする。E2Eを省略した場合、`05_test_spec.md`に
  省略理由を明記すること（「環境上ブラウザが使えない」等の具体的な理由が必要。「面倒だから」は不可）。

- **サブエージェントの運用の知見**（姉妹版（strangler-kit-ro）の検証で分かったもの）:
  - 日本語のフォルダ名（`docs/screens/SCR-001_受注一覧/`）は、サブエージェントがパスを打ち間違えやすい。指示ではIDだけを渡し、
    `Glob`（`docs/screens/SCR-001_*/`）で探させる。
  - 途中で止まったサブエージェント（セッションの終了・上限）は、新しく起動せず`SendMessage`で続きを指示する（調べた文脈を失わないため）。
  - 一覧類（CRUD図、名前に意味を添える作業、メッセージ一覧の抽出等）は、エージェントに手で書かせずスクリプトで生成する
    （`scripts/spec/`）。件数が多い一覧を手で書くと、漏れ・表記の揺れが出る。
  - サブエージェントの報告（「現行は〜している」）は、台帳・設計書に載せる前にオーケストレーターが現行ソースの該当行で確かめる。

## 9. AIエージェントが守るべき禁止事項

- 設計書のレビュー・承認前に実装を進めないこと。
- 現状分析で読み取れない業務ロジックを推測で実装しないこと（必ず未確定事項として明記）。
- テンプレートにない独自形式で設計書を作らないこと。
- 人間承認ゲート（設計レビュー・リリース判定）を自己判断でスキップしないこと。
- レガシーコードを直接改変しないこと（`legacy/` は参照専用）。
- 点検のスクリプト（`ledger.py check`等）を作った・直したときに、「問題なし」の出力だけで済ませないこと。問題のある入力を1件与え、
  それを拾えることを確かめる（Kartrisの検証で、正規表現のエスケープが二重のまま「台帳に無いID: なし」と出ていた）。

## 10. 更新履歴

- YYYY-MM-DD: 初版作成。
