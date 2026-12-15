---
name: kiro-spec-status
description: Lean 仕様の検査結果、MDX の同期、承認と実装進捗を読み取り専用で報告する。
---

# 仕様の状態確認

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読み、[kiro-spec-sync](../kiro-spec-sync/SKILL.md) の `--check` で対象の Lean 宣言と依存を確認する。MDX は説明用。読み取り専用の点検では `render`、`snapshot`、`index` や承認・状態の変更を行わない。

`$kiro-spec-status [feature]`。未指定なら `.kiro/specs/` の各機能を一覧にし、何もなければその旨を返す。初期化は行わない。

1. `spec.json` の記録と、`Spec.lean`、`Design.lean`、`Tasks.lean` の生成状況、参照する方針や依存仕様を比較する。
2. 共通 CLI の `check` の結果、意味上の差、生成 MDX の同期、各工程の承認を分ける。`MIGRATION_REQUIRED` や未実施の検査を成功扱いにしない。実装の準備状況を問われたら `gate` を実行し、保存済みの ready 値だけで判断しない。
3. タスク進捗は `Tasks.lean` の実行 ID と `completed_tasks` の対応から集計する。未生成なら割合を出さない。無効 ID、未充足の依存、未検証の完了記録を指摘する。
4. 残件は影響する宣言とパス、承認や検証を再確認する理由を示す。進捗の記録と実際の受け入れ条件の充足を区別する。
