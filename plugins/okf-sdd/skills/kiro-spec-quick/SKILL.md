---
name: kiro-spec-quick
description: 単一機能の Lean 要件・設計・タスクを許可された工程まで連続生成し、MDX を再生成する。
---

# 単一機能の連続生成

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

`$kiro-spec-quick <feature> [--auto]`。明示の一括許可や `--auto` は依頼範囲の品質確認済み工程に限り、承認を反映して続行する指定。実装や外部公開は含まない。

1. [同期](../kiro-spec-sync/SKILL.md) で既存成果物、依存、承認、直近の変更を確認する。新規なら [初期化](../kiro-spec-init/SKILL.md) を使う。旧形式を検出した場合は移行を先に扱う。
2. 影響を受けた最上流の工程から、[要件](../kiro-spec-requirements/SKILL.md) の `Spec.lean` → [設計](../kiro-spec-design/SKILL.md) の `Design.lean` → [タスク](../kiro-spec-tasks/SKILL.md) の `Tasks.lean` の順に進める。現行で有効な成果物と検査結果を再利用する。
3. 各工程で Lean の検査と意味の照合を終え、生成した MDX と対応する定理名、保証範囲、残件を提示する。明示承認のある範囲でのみ後続工程に `-y` を渡す。未承認なら該当工程で承認を待つ。全工程の承認を最後に一括で書き換えない。
4. 未決の製品判断、反例、証明の未完了は `--auto` でも保留する。前提の追加や判定条件の緩和で通さない。原因と再開条件を示す。
5. 生成・検査・承認・同期・実装状況を別々に報告する。実装可能と報告するには共通 CLI の `gate` も成功すること。
