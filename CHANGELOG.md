# 変更履歴

現新橋（strangler-kit）の版ごとの変更を記録します。形式は [Keep a Changelog](https://keepachangelog.com/ja/1.1.0/) に倣い、
版は [セマンティック バージョニング](https://semver.org/lang/ja/) で付けます（上げ方は README の「版とリリース」）。

キットの改善を取り込むときは、同じコミットで「未リリース」の節に1行足します。リリースのときに節を版の番号と日付に改めます。

## [未リリース]

### 変更

- `legacy_analysis_batch_template.md` §1: コマンドラインのスクリプトの共通の挙動（引数の検査・使い方・終了コード・標準出力・試行モード等）。`pattern_guide_template.md` §3: 後に続く単位ごとに確かめること（任意）。姉妹版 strangler-kit-ro の Dolibarr の検証（BAT-008）から。
- `writing_style.md` §2: 残る未確定事項の数は未チェックの数と合わせ、一部だけ未確認が残る項目は分ける（姉妹版 strangler-kit-ro の Dolibarr の検証から）。

## [1.0.0] - 2026-12-17

最初の版です。それまでの変更（2026-07 からの開発と、PetClinic・Kanboard・SmartStoreNET・Dolibarr・Kartris での検証の知見、
姉妹版 strangler-kit-ro の改善の反映）は `git log` で追えます。

### この版の内容

- **工程（SKILL）**: `kickoff-migration`（棚卸し・規模モード・Wave分け）、`analyze-common`（現行の共通部品の分析）、
  `scaffold-foundation`（共通基盤）、`migrate-screen`・`migrate-batch`・`migrate-report`（単位ごとの10ステップのサイクル）、
  `verify-migration`（現新比較の再実行）、`integrate-unit`（並行作業の取り込み）、`handover-migration`（引き継ぎ）。
- **サブエージェント**: `legacy-analyzer`、`screen-designer`・`api-designer`・`batch-designer`・`report-designer`、
  `backend-coder`・`frontend-coder`、`test-engineer`、`migration-reviewer`。
- **テンプレート**: 全体計画書・共通基盤設計書・移行単位一覧・テーブル一覧・課題台帳・共通部品カタログ・用語集・パターンガイド・
  現状分析（画面・バッチ・帳票・共通部品）・画面設計・API設計・DB設計・スキーマのベースライン・バッチ設計・帳票設計・外部連携設計・
  テスト仕様・完了チェックリスト・引き継ぎ。
- **ルール集**: 現行DB → PostgreSQL の移行（共通・Oracle・SQL Server）、言語・フレームワーク固有の挙動（VB.NET・ASP.NET WebForms。叩き台）、
  ファイル入出力、日本語の文字と日本の業務、技術別の棚卸し（.NET Framework）、規模モード、承認ゲート、並行作業、CRUD図、
  人間が読める書き方、テストの実行範囲、Modern Web Guidance、現行ソースのグラフ（graphify。試行中）。
- **スクリプト**: 前提ツールの確認、ルール違反の静的検出（`rule-check`）、棚卸し（.NET）、E2Eの全件実行、CRUD図の生成・名前に意味を添える、
  台帳・一覧類の定型の更新と点検（`ledger.py`。チェックリストの `--section` と文字列の番号、セルの中の `\|`、
  `\|` が `\ |` に崩れた行・見出しの無い表の点検は、姉妹版から取り込んだもの）。

[未リリース]: https://github.com/mkyz08/strangler-kit/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/mkyz08/strangler-kit/releases/tag/v1.0.0
