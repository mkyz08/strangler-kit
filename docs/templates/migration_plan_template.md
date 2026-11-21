# 全体移行計画書

- 作成日:
- 対象プロジェクト: <システム名>の React/Redux + Spring Boot 移行

本書はプロジェクト開始時（`kickoff-migration`の前）に作成し、各SKILLの結果に応じて更新する。各SKILLは
本書の章番号（§3.3、§4、§5、§11）を参照するため、章立てを変えない。「今この瞬間どう動くべきか」の実務指示は
`CLAUDE.md`が正、詳細・背景は本書が正とする。

## 1. 目的

<対象システム>を、設計書ファーストかつAIエージェント主体で、React/Redux（TypeScript）+ Spring Boot（REST API）
+ PostgreSQL構成へ移行する。実装・設計・検証の大部分をAIエージェントに担わせ、人間は設計レビューとリリース判定の
承認ゲートに集中する。

## 2. 対象システム概要

- リポジトリ・入手元（`legacy/<...>`に配置。版・コミット等、どの時点のソースかを記録する）:
- 言語・フレームワーク（暫定。`kickoff-migration`で確定し`docs/01_legacy_architecture_overview.md`に記載）:
- DB製品:
- 移行単位の概要（画面・バッチ・帳票・外部連携の有無と概数。暫定）:
- 開発状況（保守中・開発終了等。仕様の安定度の判断材料）:
- 認証の有無:

## 3. 移行方針

### 3.1 プロジェクト固有の懸念事項

-

### 3.2 現新一致の原則（詳細）

見た目（UI）は刷新してよいが、入力に対する業務結果（計算・登録内容・表示データ・出力ファイル）は現行と一致させる。

### 3.3 セキュリティ上の例外規定

認可チェックの欠如、パスワードの平文比較・平文保存、ハードコードされた認証情報・バックドア等の
セキュリティ上の欠陥は、現新一致の対象外とする。現状分析書「11. セキュリティ上の懸念点」に記載し、
修正すること自体を移行の目的とする。

### 3.4 現行のバグの扱い

脆弱性以外の現行のバグは、既定では現行どおり再現する。修正するのは、ユーザーが設計レビューで承認した場合のみ
（`CLAUDE.md`原則3）。どちらの場合も`docs/findings_register.md`に記録する。

### 3.5 データ移行

システムを停止して切り替え、停止中に全データを一括移行する前提とする。移行作業そのものは本プロジェクトの
対象外とし、変換要件を`docs/03_handover.md` §6.3に集約して切替作業に引き継ぐ（`docs/rules/db/README.md`）。

## 4. Wave定義

`kickoff-migration`での棚卸し結果を踏まえて確定する（`docs/units_inventory.md`参照）。依存される移行単位
（共通部品を作る単位、帳票、外部連携）を先のWaveにする。

| Wave | 対象方針 |
|---|---|
| Wave 1 | |

### 4.1 規模モードと進め方

- 規模モード（`docs/rules/scale_mode.md`。`kickoff-migration`で決定）:
- 並行作業（`docs/rules/parallel_sessions.md`。`scaffold-foundation`で決定）:
- フェーズ:

| フェーズ | 内容 | SKILL |
|---|---|---|
| Phase 1 | 棚卸し、規模モードの決定、移行単位一覧・テーブル一覧・現行アーキテクチャ概要の作成 | `kickoff-migration` |
| Phase 1.2 | 現行の共通部品の分析（大規模モードでは必須） | `analyze-common` |
| Phase 1.5 | 共通基盤の構築（大規模モードではスキーマ一括変換・共通部品カタログを含む） | `scaffold-foundation` |
| Phase 2 | 移行単位ごとの移行（大規模モードでは参照実装→パターン準拠の順） | `migrate-screen`・`migrate-batch`・`migrate-report` |
| Phase 3 | 引き継ぎドキュメントの作成 | `handover-migration` |

## 5. 移行単位の10ステップサイクル

各移行SKILLが1単位ごとに以下を一気通貫で実行する（画面の場合。バッチ・帳票は設計担当が`batch-designer`・
`report-designer`になる）。

1. `legacy-analyzer`による現状分析（`01_legacy_analysis.md`）
2. `screen-designer`による画面設計（`02_screen_design.md`）
3. `api-designer`によるAPI・DB設計（`03_api_design.md`、必要に応じ`04_db_design.md`）
4. **設計レビュー（人間承認ゲート）**
5. `backend-coder`によるバックエンド実装
6. `frontend-coder`によるフロントエンド実装（5と並列可）
7. `test-engineer`による結合・E2Eテスト、現新比較検証（`05_test_spec.md`）
8. `migration-reviewer`による実装レビュー（`06_checklist.md`）
9. **リリース判定（人間承認ゲート）**
10. `docs/units_inventory.md`のステータス更新（並行作業の場合は`integrate-unit`での取り込み）

## 6. 技術スタック

`CLAUDE.md` §2参照。移行後は React/Redux + Spring Boot + PostgreSQL に固定。

## 7. ディレクトリ構成

`CLAUDE.md` §3参照。

## 8. リスク

| リスク | 影響 | 対応方針 |
|---|---|---|
| | | |

## 9. 人間承認ゲート

設計レビュー完了時、リリース判定時の2箇所は必ず人間の承認を経る（まとめ方は`docs/rules/approval_gates.md`）。

## 10. 知見の記録

複数の移行単位をまとめて進めた後など、後続に活かすべき知見をここに記録する（`migrate-screen`
「複数画面をバッチで進める場合」）。

## 11. 未確定事項

`kickoff-migration`・`scaffold-foundation`が判明した項目にチェックを入れ、内容を追記する。

- [ ] 移行範囲（全体か、一部か）
- [ ] DB製品・バージョン・文字コード
- [ ] 認証方式の移行方針
- [ ] 規模モード（標準 / 大規模）
- [ ] 並行作業の有無
- [ ] バッチの起動方式（現行のジョブスケジューラ）、外部連携の相手と取り決め
- [ ] インフラ・デプロイ先、CI/CDツール
- [ ] 表示言語（多言語対応を維持するか）

## 12. 次のアクション

1. SKILL `kickoff-migration` を実行する（Phase 1）。
