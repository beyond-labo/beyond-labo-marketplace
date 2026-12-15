---
name: kiro-spec-design
description: 承認済みの Spec.lean に基づき、Design.lean で判定関数を定義して仕様との同値性を証明する。
---

# 仕様に一致する判定関数を設計する

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. `Spec.lean`、`spec.json`、関連する方針と依存仕様を調べ、[同期](../kiro-spec-sync/SKILL.md) で要件の有効性と承認を確認する。`-y` は許可範囲の品質確認済み要件を承認して進める指定。未決の振る舞いを追加する許可は含まない。
2. 既存機能の拡張は [差分調査](rules/design-discovery-light.md)、新規境界や複雑な統合は [詳細調査](rules/design-discovery-full.md) に沿って必要な点を調べる。[判断の整理](rules/design-synthesis.md) と [設計原則](rules/design-principles.md) に従い、根拠と採用理由を記録する。
3. `specs/Design.lean` テンプレートを使い、`Design.lean` に `import Spec` と `checkSpec : Input → Output → Bool` を定義する。すべての入力・出力について `checkSpec i o = true ↔ Spec i o` を `checkSpec_iff` として証明する。判定しやすい結果だけに許容範囲を狭めない。
4. 実システムから入力と観測結果を取り出す方法、型への変換、信頼する外部値、再検証する境界を明らかにする。実装の検証には境界例とプロパティベーステスト（PBT）を設計し、判定への接続を具体化する。
5. [レビュー](rules/design-review-gate.md) と共通手順の検査を行う。欠陥が上流にあれば所有する宣言へ戻す。生成時には `approvals.design.generated` と生成段階を共通手順に従って反映する。`Design.mdx` と制御状態を同期し、証明、未確認の前提、承認状況を報告する。設計承認後に [タスク](../kiro-spec-tasks/SKILL.md) へ進む。
