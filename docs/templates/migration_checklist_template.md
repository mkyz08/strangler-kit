# 移行完了チェックリスト: <ID> <名前>

- 更新エージェント: `migration-reviewer`（各ステップ実施者が都度更新）

| # | 項目 | 状態（未/済） | 実施者 | 完了日 | 備考 |
|---|---|---|---|---|---|
| 1 | 現状分析完了（`01_legacy_analysis.md`） | | | | |
| 2 | 設計書作成完了（画面: `02_screen_design.md` / バッチ: `02_batch_design.md` / 帳票: `02_report_design.md`。外部連携を含む場合は`02_interface_design.md`も） | | | | |
| 3 | API設計書作成完了（`03_api_design.md`。バッチ・帳票でAPIが不要な場合は「該当なし」と備考に書く） | | | | |
| 4 | DB設計確認完了（該当する場合 `04_db_design.md`、`docs/tables_inventory.md`の更新） | | | | |
| 5 | **設計レビュー承認（人間）** | | | | |
| 6 | バックエンド実装完了＋単体テスト | | | | |
| 7 | フロントエンド実装完了＋単体テスト（画面を伴わないバッチ・帳票は「該当なし」） | | | | |
| 8 | 結合テスト・E2Eテスト完了（画面はPlaywright、`frontend/e2e/`。バッチ・帳票は出力の比較テスト） | | | | |
| 9 | 現新比較検証完了（`05_test_spec.md`） | | | | |
| 10 | コードレビュー完了（`migration-reviewer`。DB移行ルール・日本語（`japanese`）の静的検出`scripts/rule-check/check.sh`、日本語のテストデータ（`docs/rules/japanese_text.md` §1）、設計書の読みやすさ（`docs/rules/writing_style.md`。要点の節、名前に意味が添えてあるか）を含む） | | | | |
| 11 | ドキュメント更新完了（設計書と実装の乖離なし。気づいた課題・改善候補を`docs/findings_register.md`に記録済み） | | | | |
| 12 | **リリース判定承認（人間）** | | | | |

## 未解消の指摘事項

| No | 指摘内容 | 対応状況 |
|---|---|---|
| | | |
