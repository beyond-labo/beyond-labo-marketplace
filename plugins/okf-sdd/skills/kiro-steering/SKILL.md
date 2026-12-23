---
name: kiro-steering
description: 複数機能に共通する製品・技術・構造の方針を Lean で定義し、影響先を確認する。
---

# 共通方針の定義

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. [方針の原則](rules/steering-principles.md) に従い、製品・技術・構造に関する既存の判断、設定、実装、テストを調べる。棚卸しの依頼以外では関係する領域に絞る。
2. `.kiro/steering/` の既存 Lean 方針を再利用する。新規の場合は `steering/Policy.lean` テンプレートを参考に、必要な領域だけを作る。旧ファイルを上書きしない。
3. 禁止する状態、許される遷移、例外の適用条件を型・述語・定理で表す。テンプレートの `policy_witness` では制約を満たす値の存在を証明する。複数の機能が使う型や上限値は方針に定義し、各機能は [依存先の import](../kiro-spec-sync/references/okf-workflow.md) で参照する。実装や各機能に適用できるかは別に検証する。採用理由や確認できていない仮説は説明に分ける。製品判断を実装から推測で確定しない。
4. [同期](../kiro-spec-sync/SKILL.md) で方針の変更と影響先を確認する。方針が変わった場合は依存仕様の検査と承認も再評価する。読取専用なら提案だけ返す。
