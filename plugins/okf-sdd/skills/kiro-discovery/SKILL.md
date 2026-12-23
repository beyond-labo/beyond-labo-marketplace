---
name: kiro-discovery
description: 変更範囲を調べ、既存の Lean 仕様の更新、新規仕様、直接修正を振り分ける。
---

# 作業範囲の探索

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. 依頼、既存の `.kiro/specs/*/Spec.lean` と `spec.json`、関係する `.kiro/steering/*.lean`、実装・テストから現在の責務と境界を調べる。旧 Markdown のみの仕様は [移行手順](../kiro-spec-sync/references/setup.md) に沿って移行候補とする。
2. 同じ責務の変更は既存仕様の該当工程へ、独立した責務は新規仕様へ振り分ける。契約を変えない局所修正は直接対応できる。成果の数だけで仕様を分けない。
3. 誰に何が起こるか、許される出力、拒否すべき入力、上流と下流、未決の条件を挙げる。解釈が分かれる場面は具体的な入力と異なる出力を示し、既存の根拠で決まらない製品判断だけ質問する。
4. 書き込みを伴う探索では、必要な新規機能の `.kiro/specs/<feature>/Brief.lean` に確認できた型や候補を置く。目的、出典、制約、仮説と未決事項は説明コメントに分ける。候補を承認済みの要件と扱わない。
5. 複数仕様なら `.kiro/steering/Roadmap.lean` に機能名、種別（新規、既存更新、直接修正）、依存先を持つ型付きリストを定義する。対象の重複、存在しない前提、循環を点検する。完了状態を計画に複製しない。
6. 変更分を [同期](../kiro-spec-sync/SKILL.md) し、探索だけの依頼では判断と根拠を報告する。生成まで許可されていれば単一仕様は [quick](../kiro-spec-quick/SKILL.md)、複数は [batch](../kiro-spec-batch/SKILL.md) へ渡す。
