# DB移行ルール集（現行DB → PostgreSQL）

移行後のDBはPostgreSQLに固定している（`docs/templates/CLAUDE.template.md` §2）。このディレクトリには、
現行DBとPostgreSQLの**挙動の違いに起因する移行間違い**を防ぐためのルールを置く。

AIエージェントはDB製品ごとの違いを知識としては持っているが、画面ごと・クエリごとに漏れなく適用される
保証はない。そこで本ルール集は、次の3つを組み合わせて間違いを防ぐことを目的とする。

1. **プロジェクトで1回だけ決める**: 型対応表・空文字・照合順序・タイムゾーン等は`scaffold-foundation`で
   確定し、`docs/02_foundation_design.md` §5に記録する。画面ごとにAIが判断しない。
2. **ルールIDで参照する**: 各ルールにIDを振り、現状分析（`01`）・DB設計（`04`）・テスト仕様（`05`）・
   レビュー（`06`）がIDで同じルールを指す。
3. **機械的に検出する**: `scripts/rule-check/check.sh`による静的検出と、実PostgreSQL（Testcontainers）での
   テストで、ルール違反を人手やAIの注意力に頼らず検出する。

## 対象範囲

- **対象**: 新システムのスキーマ設計（型・制約・照合順序等）、新システムのコード（SQL・JPA・Java側の計算）、
  現行DBの内部に埋め込まれたロジック（トリガー・ストアドプロシージャ等）の現状分析。
- **対象外**: データ移行作業そのもの（移行ツールの実行、リハーサル、切替手順）。本ツールキットは
  「システム停止中に全データを一括移行して切り替える」前提とし、データ移行作業は切替作業側で行う。
  ただし、単純コピーでは済まない列の変換要件（例: `'Y'/'N'`→`boolean`）とシーケンス値の調整は、
  切替作業への引き継ぎ事項として`04_db_design.md`に記録し、`handover-migration`が
  `docs/03_handover.md` §6.3に集約する。

## ファイル構成

| ファイル | 内容 | 適用条件 |
|---|---|---|
| `common.md` | 現行DB製品によらず共通のルール（`DB-xx`） | 常に適用 |
| `oracle.md` | Oracle固有のルール（`ORA-xx`） | 現行DBがOracleの場合 |
| `sqlserver.md` | SQL Server固有のルール（`MSS-xx`。叩き台、実案件で未確認） | 現行DBがSQL Serverの場合 |
| `../../../scripts/rule-check/common.patterns` | 共通の静的検出パターン | 常に適用 |
| `../../../scripts/rule-check/oracle.patterns` | Oracle固有の静的検出パターン | 現行DBがOracleの場合 |
| `../../../scripts/rule-check/sqlserver.patterns` | SQL Server固有の静的検出パターン | 現行DBがSQL Serverの場合 |

現行DBがPostgreSQLの場合は`common.md`のうち該当するもの（主にDB内ロジックの扱い、バージョン差）のみ
適用する。

## ルール集が無いDB製品の場合

現行DBがMySQL・SQLite等で、対応するルール集（`<db>.md`・`<db>.patterns`）がまだ無い場合、
`kickoff-migration`はその旨をユーザーに報告し、次のいずれかを確認する。

- 共通ルール（`common.md`）のみで進める。
- 先にルール集を作成する（AIが`oracle.md`と同じ形式で叩き台を作り、ユーザーがレビューして確定する）。

勝手にルール集無しで進めない。作成したルール集はツールキットに還元する。

## ルールの書式

各ルールは次の項目を持つ（`oracle.md`参照）。

- **ID**: `<接頭辞>-<2桁番号>`。番号は分類ごとに10刻みで区切る。廃止したIDは欠番にし、再利用しない。
- **違い**: 現行DBとPostgreSQLで何が違うか。
- **移行ルール**: 新システムでどう扱うか。`docs/02_foundation_design.md` §5で決める項目は「§5で決定」と書く。
- **検出**: 静的検出パターンのID（`.patterns`と同じID）、または「レビュー」「テスト」。
- **テスト観点**: `test-engineer`が`05_test_spec.md`に加えるべき具体的なケース。
