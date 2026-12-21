---
name: kiro-spec-tasks
description: 承認済みの Lean 要件・設計に対応する型付き実装計画を Tasks.lean に作る。
---

# 型付きタスク計画

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. `Spec.lean`、`Design.lean`、`spec.json` と既存のタスクを読む。[同期](../kiro-spec-sync/SKILL.md) で要件と設計に必要な承認を確認する。`-y` は今回の範囲で、品質確認後の要件・設計と生成後のタスクを承認する指定。未解決の証明や製品判断を飛ばさない。
2. [生成規則](rules/tasks-generation.md) に従い `specs/Tasks.lean` テンプレートから `import Design` する `Tasks.lean` を作成・更新する。要件 ID、先行タスク、成果と検証条件を `tasks` の値として定める。
3. `--sequential` の指定があれば順に実行できる計画にする。それ以外は [並列実行の条件](rules/tasks-parallel-analysis.md) を確認する。複雑な計画は独立してレビューし、所有範囲の重複や検査漏れを解決する。
4. 承認対象の計画が変われば全件の完了 ID と証拠を外す。生成時は `approvals.tasks.generated` と生成段階を反映し、共通手順で `Tasks.mdx` と状態を同期して検査し、必要な承認を反映する。未承認なら計画を提示する。
5. 実装準備を確認するには `gate` を使う。タスクの承認と実装の許可は別に扱い、実装が依頼されているときだけ [実装](../kiro-impl/SKILL.md) へ進む。
