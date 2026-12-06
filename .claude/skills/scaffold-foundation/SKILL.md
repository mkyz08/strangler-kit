---
name: scaffold-foundation
description: Phase 1.5（共通基盤構築）を実行する。認証方式・状態管理方針・共通APIクライアント等を共通基盤設計書として確定し、backend/frontendのプロジェクト雛形と共通実装を作成する。kickoff-migration完了後、Wave1のmigrate-screen着手前に1回だけ実行する。
---

# scaffold-foundation

`kickoff-migration` で判明した内容と `docs/00_migration_plan.md` §11 の未確定事項をもとに、全画面共通の
技術方針（認証方式・状態管理方針・共通APIクライアント等）を先に確定し、`backend/` `frontend/` の
プロジェクト雛形を作成する。**これをWave1の1画面目に場当たり的に決めさせない**ことが目的。

## 実行手順

1. `docs/00_migration_plan.md` §11、`docs/01_legacy_architecture_overview.md` を確認する。`analyze-common`を
   実行済みの場合は、`docs/common/`の各分析で「新システムで必要」とされた共通部品の挙動（基底クラスが自動で
   行っていた権限チェック・ログ・更新日時の設定等）も確認し、共通基盤で再現する方法を決める。
   `docs/templates/foundation_design_template.md` には各項目の既定値（Maven、Java最新LTS、Spring Boot最新安定版、
   Flyway、PostgreSQL最新安定版、Vite、React最新安定版、Redux Toolkit + RTK Query、Tailwind CSS等）が記載済み。
   「最新安定版」とした項目は、記憶で番号を決めず実行時点の最新版を公式サイト等で確認し、具体的な
   バージョン番号を添えてユーザーに提示する。

2. **既定値を最初にまとめてユーザーに選択させる（重要）。** 既定値を無断で採用しない。かといって
   1項目ずつ逐一質問するのでもなく、**主要な技術選定を1つの表にまとめて一括提示**し、
   「すべて既定値でよいか、変更したい項目があるか」を確認する（例: 「ビルドツールはMavenを既定値と
   していますが、Gradleへの変更も可能です」のように、既定値と代替案を並べて示す）。特にCSS
   フレームワークは、既定値のTailwind CSSに加えて**「現行システムが使用しているCSSフレームワークを
   踏襲する」という選択肢も必ず提示する**（`docs/01_legacy_architecture_overview.md`に現行の
   CSSフレームワークの記載があれば参照する。無ければ`legacy/`を確認する）。
   `docs/00_migration_plan.md` §11の未確定事項（DB種別、実行環境の制約等、既定値では判断できないもの）も
   同じタイミングでまとめて確認する。

   **表示言語も必ずこの一括確認に含める。** 「多言語対応を維持するか」だけでなく、**維持しない場合の
   単一表示言語（日本語 or 英語）そのものを具体的に確定させる**こと（実例:
   PetClinic検証で「多言語対応は維持しない、日本語（または英語）」という曖昧な決定のまま
   Wave1に進んだ結果、画面ごとに`screen-designer`/`frontend-coder`が異なる言語を選び、
   ナビゲーション・見出し・ボタンが英語と日本語で混在する状態でWave1が実装完了してしまい、
   リリース判定時に人間の指摘で判明・事後修正する事態になった）。「どちらでもよい」を選択肢として
   残さず、必ずどちらか一方に確定させる。
   既定値は日本語。あわせて言語・地域の一覧（`foundation_design_template.md` §0の表。通貨・税の端数処理・タイムゾーン（業務で扱う
   タイムゾーンも含む。既定は**JSTのみ**で、単位ごとには確認しない。姉妹版でのユーザー指示 2026-12-07）・
   入力値の加工・桁数の数え方・検索の正規化・文字コード・帳票の日本語フォント）も同じ一括確認に含める（`docs/rules/japanese_text.md`）。

   **DB移行方針（`docs/templates/foundation_design_template.md` §5）も同じ一括確認に含める。** 型対応表
   （ルール集の「型対応表の既定値」を叩き台にする）、空文字とNULLの扱い、照合順序、タイムゾーン、
   文字列長の単位、真偽値の表現、採番方式、DB内ロジックの移し先、文字コード変換を、既定値と理由を添えて
   提示する。これらを画面ごとに判断させると、同じ論点に画面ごとに異なる答えが出て、切替時の一括データ移行で
   初めて不整合が見つかる。現行DBがPostgreSQLの場合は該当しない項目を「該当なし」として示せばよい。

   **バッチ・帳票・外部連携の基盤（テンプレート§6）**: `docs/units_inventory.md`にバッチ・帳票・外部連携が
   あれば、§6の項目（プロジェクト構成（マルチモジュール）、バッチの実装方式・起動方式・終了コード、ファイルの
   文字コード・改行コード、PDF/Excel/CSVの生成方式と日本語フォント、共有フォルダの扱い、現行システムの
   実行環境）も同じ一括確認に含める。特に文字コードは、現行の実装（.NETの`shift_jis`等）を確認したうえで
   Java側の文字コード名を確定させる（`docs/rules/file_output.md` FILE-01）。現行のジョブスケジューラの
   定義・外部連携の取り決めなど、`kickoff-migration`で未確定のまま残った事項もここで改めて確認する。

   **対象ブラウザも同じ一括確認に含める**（テンプレート§3。既定値: Baseline Widely available）。
   Modern Web Guidanceを導入していない場合は、ここでも1回だけ勧める（`docs/rules/modern_web_guidance.md`。
   `kickoff-migration`でユーザーが断っていれば勧めない）。

   **並行作業をするかも同じ一括確認に含める**（テンプレート§4）。する場合は
   `docs/rules/parallel_sessions.md`の運用（サブシステムごとのworktree、方式A（オーケストレーター1つ。既定）と
   方式B（複数セッション。例外）、着手の宣言、`integrate-unit`での取り込み）を説明し、方式、worktreeの分け方
   （既定: サブシステム単位）とポート番号の割り当てを決める。決定を`CLAUDE.md` §1に「並行作業: する（方式A／B） / しない」
   として記録する。

   **スキーマの一括変換をするか**（既定値: 大規模モードでは行う。標準モードでは行わない）も同じ一括確認に
   含める。行う場合は`docs/templates/schema_baseline_template.md`の方針（対象テーブル、変換方法）を確認する。

3. ユーザーの回答をもとに `docs/templates/foundation_design_template.md` に従い
   `docs/02_foundation_design.md` を作成する。既定値をそのまま採用した項目・変更した項目の両方について、
   理由（既定値を踏襲した／ユーザーが選択した、等）を簡潔に添える。

4. **共通基盤設計レビュー（人間承認ゲート）**: 作成した設計書をユーザーに提示し、承認を得るまで次に
   進まない。ステップ2で確認済みの内容も含め全体としての最終確認であり、ステップ2を省略してよい理由には
   ならない（ステップ2は「選ぶ」機会、ここは「選んだ結果が正しく文書化されているか」の確認）。
   以降のすべての画面設計・実装がここでの決定に従うため、他の承認ゲート以上に慎重に確認を求める。

5. 承認後、`backend-coder` を「共通基盤構築タスク」として呼び出し、`docs/02_foundation_design.md` に基づく
   バックエンドのプロジェクト雛形・認証実装・共通例外ハンドリング・DBマイグレーション基盤に加えて、
   §5のDB移行方針の共通実装（照合順序・タイムゾーン設定、空文字の正規化、採番方式、Testcontainersの
   テスト土台）を作成させる。§6が該当する場合は、マルチモジュール構成（`common`・`api`・`batch`）、
   Spring Batchの基盤（メタデータテーブルのFlywayマイグレーション、起動方式・終了コードの共通処理）、
   ファイル入出力の共通ユーティリティ（文字コード・改行コードの定数、CSV・固定長の書き出し）、帳票生成の
   共通部品（日本語フォントの組み込みを含む）も作成させる。動作確認として、空のサンプルジョブを1つ
   `java -jar`で起動し、終了コードが返ることを確認する。並行作業をする場合は、ポート番号・コンテナ名を
   `.env`の変数から読む設定（`application.yml`・`docker-compose.yml`・`vite.config.ts`・
   `playwright.config.ts`。バックエンドの`application.yml`は`spring.config.import`に`optional:file:.env[.properties]`を加え、
   環境変数をexportしなくても`.env`の値で起動するようにする。`docs/rules/parallel_sessions.md` §3）、`.env`のGit管理外設定と`.env.example`、`.gitattributes`の
   `docs/findings_register.md merge=union`（`docs/rules/parallel_sessions.md` §3）、機能ごとに分けられる例外ハンドラ・認可設定の
   構成も作成させる（フロントエンド側のルート・メニューの自動収集は`frontend-coder`に作成させる）。

5.5 **スキーマの一括変換**（行う場合）: `backend-coder`を呼び出し、`docs/02_foundation_design.md` §5の型対応表を
   移行対象の全テーブルに適用したFlywayのベースラインを作成させ、`docs/templates/schema_baseline_template.md`に
   従い`docs/schema_baseline.md`（例外・要確認の列・変換要件）を作成させる。`docs/tables_inventory.md`の
   「新テーブル」と「作成した単位」（「ベースライン」）を記入する。機械的に決められない列は安全側の型で作り
   「要確認」として残す（各移行単位が確定する）。起動確認テスト（`ddl-auto: validate`）は、エンティティが
   まだ無いテーブルについては対象外になる点に注意する。

5.6 **共通部品カタログの初版**: `docs/templates/components_catalog_template.md`に従い、`docs/components_catalog.md`を
   作成し、共通基盤で作った部品（共通APIクライアント、レイアウト、認可ガード、例外ハンドリング、ファイル入出力の
   ユーティリティ等）を登録する。並行作業をする場合は`.gitattributes`に`docs/components_catalog.md merge=union`を
   加える。

6. 同様に `frontend-coder` を「共通基盤構築タスク」として呼び出し、フロントエンドのプロジェクト雛形・
   ルーティング（機能ごとのルート定義・メニュー定義を自動的に集める構成。§3）・Redux store初期構成・
   共通APIクライアント・共通レイアウトに加えて、**Playwright E2E基盤**
   （`@playwright/test`導入、`playwright.config.ts`、`e2e/`ディレクトリ、`npm run test:e2e`スクリプト。
   `docs/02_foundation_design.md`のE2E既定値を参照）も作成させる（backend-coderと並列実行可）。

7. **実機ブラウザでの疎通確認（重要）**: バックエンド・フロントエンド双方を起動し、Playwright
   （`npx playwright install chromium` — システム全体へのインストール権限が無い環境でもダウンロード可能）で
   実際にログインできることを確認する。curl/単体テストだけでは検出できない不具合（CORS設定漏れ等、
   ブラウザの同一オリジンポリシーに起因するもの）がここで初めて顕在化することがある。問題があれば
   `backend-coder`/`frontend-coder`に差し戻して修正し、再度この手順で確認する。

8. 完了後、作成された雛形の概要（実機ブラウザ確認の結果を含む）をユーザーに報告し、Wave1の
   `migrate-screen` に進んでよいか確認する。大規模モードでは、まずパターンごとの参照実装（`docs/units_inventory.md`の
   「参照実装」欄が◎の単位）から始める。

## 注意事項

- ここで決めた認証方式・状態管理方針（RTK Query採用可否等）は、以降 `screen-designer` `api-designer` が
  個別画面設計時に踏襲する前提になる。後から方針変更する場合は影響範囲（既に移行済みの画面）を洗い出すこと。
- 個別画面の業務ロジックはここでは一切扱わない。
- ステップ2（既定値の選択確認）を省略しない。「既定値がある＝確認不要」ではない。
- ステップ7を省略しない。curl・単体テストが全件成功していても、ブラウザからは接続できないという
  ケースが実際に発生している（CORS設定の丸ごと欠落）。
