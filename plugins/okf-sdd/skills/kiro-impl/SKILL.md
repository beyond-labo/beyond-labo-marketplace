---
name: kiro-impl
description: 承認済みの Tasks.lean に従い、対象タスクを実装して判定関数と実行テストで検証する。
---

# 承認済みタスクの実装

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

## 着手

1. `$kiro-impl <feature> [tasks]`。指定された機能の `Spec.lean`、`Design.lean`、`Tasks.lean`、`spec.json`、参照する方針を確認する。作業開始時点の HEAD、ステージ済み・未ステージ・未追跡の変更を区別し、他者の作業を保持する。
2. [同期](../kiro-spec-sync/SKILL.md) で依存と承認を確認し、共通 CLI の `gate --root . --feature NAME` を実行する。失敗時は承認不足、証明、入力差分、旧形式など原因を調べる。許可範囲で解決し、未承認の実装は進めない。検査成功だけで承認や実装許可を得たとみなさない。
3. 対象は指定タスク、未指定なら `tasks` から対象機能の `gate` 成功時の `verified_tasks` を除いたもの。先行 ID が検証済みか確認し、指定外の前提が未完ならその影響を示す。独立した作業は続ける。

## 実装と検証

- 要件 ID ごとに対象の Lean 宣言、期待する結果、実装・テストの境界を対応付ける。既存のテストランナーと CI 設定を確認する。バグ修正は可能なら先に最小の再現テストを実行し、困難な場合は理由と代替検証を示す。
- 実装の変更範囲から契約・証明・判定器を分離する。失敗を消すための仕様変更、テスト入力の除外、承認の書き換えを行わない。正式な契約変更が必要なら同期と再承認を経て再開する。
- 境界例と PBT の入力を実装へ渡し、機密を含まない観測結果を `{"input": …, "output": …}` の JSON Lines として保存し、共通 CLI の `oracle --root . --feature NAME` で検査する。実装・観測例の変更で既存の証拠が古くなる場合は、共通手順に従い該当タスクと下流の完了 ID と証拠を外して再検査する。入力変換、外部 I/O、UI などモデルの外にある条件は統合テスト等で個別に確認する。
- 失敗は [原因調査](../kiro-debug/SKILL.md) で切り分ける。反例は機密を除いて再現できる形で保持し、修正後に同じ例と関連する回帰を再検証する。
- 分担時は [実装](templates/implementer-prompt.md)、[レビュー](templates/reviewer-prompt.md)、[原因調査](templates/debugger-prompt.md) の各入力を使い、編集範囲と証拠の所有者を決める。

## 完了

1. [レビュー](../kiro-review/SKILL.md) で差分を評価する。契約、権限、移行、複雑な並行処理や統合は独立レビューを優先する。上流の問題は所有箇所で修正する。
2. 同期手順で変更した入力・依存先と必要な承認を再確認し、[記録前の証拠照合](../kiro-verify-completion/SKILL.md) を行う。主担当が [共通手順](../kiro-spec-sync/references/okf-workflow.md) の `complete` にタスク ID、対象の実装ファイルと観測例を渡す。`externalRequirements` の要件を担当するタスクと準備タスクでは、テスト結果やレビュー記録のファイルを `--evidence` で渡す。成功時の `verified_tasks` に対象 ID があることを確認し、失敗なら未検証として扱う。完了 ID と証拠を手で追加しない。
3. 全未完了タスクが対象なら [統合検証](../kiro-validate-impl/SKILL.md) を行う。報告範囲は実際に検証したタスクまでに限定する。完了、残件、検証結果と対象外、必要な再承認を報告する。明示された許可がある場合だけ commit や push を行う。
