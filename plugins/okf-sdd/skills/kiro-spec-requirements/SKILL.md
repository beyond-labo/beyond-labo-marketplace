---
name: kiro-spec-requirements
description: 業務要件を Spec.lean の入出力と命題に変換し、安全性と充足可能性を証明する。
---

# 契約と不変条件を定義する

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. `.kiro/specs/<feature>/` の制御状態、既存の Lean 宣言、関連する方針・依存仕様、依頼の根拠を確認する。変更箇所を [同期](../kiro-spec-sync/SKILL.md) で特定する。移行元の記述と現在の挙動に差があれば、根拠を調べて意図と不具合を区別する。
2. [受け入れ条件の変換](rules/ears-format.md) を使い、`specs/Spec.lean` テンプレートから `Spec.lean` を作成・更新する。先頭で `import Lean` し、共有する型や値は [依存先の import](../kiro-spec-sync/references/okf-workflow.md) で方針や上流仕様から参照する。`Input` と `Output` は `Lean.FromJson` で読み込める型にする。必要なら構造体を定義し `deriving FromJson` を使う。
3. `requirements : List String` に安定した要件 ID を列挙し、各 ID と検証する宣言が対応するようにする。`Spec : Input → Output → Prop` は許される結果を表す。ID ごとの命題を `Requirement id i o` に定義し、全件の成立と `Spec i o` が同値であることを `spec_iff_requirements` で証明する。保護する性質を `Invariant` に別に定義する。性能や運用条件など入出力の関係で表せない要件は、共通手順に従い `externalRequirements` に ID と検証方法を付けて列挙する。説明は `spec.json.language` に従う。
4. 任意の入力と出力で `Spec i o → Invariant i o` を `spec_safe`、各入力で `∃ o, Spec i o` を `spec_total` として証明する。`requirements_nontrivial` と `invariant_nontrivial` には、各要件と不変条件が禁止する入出力の具体例を使う。唯一の結果を約束する場合は一意性も示す。拒否が仕様なら拒否も出力に含める。
5. [要件レビュー](rules/requirements-review-gate.md) と共通手順の検査を行う。反例があれば最小の入力・出力と矛盾する要件を示し、未決の製品判断を独断で補わない。
6. 未置換箇所を解消し、`approvals.requirements.generated` と生成段階を共通手順に従って反映する。`Spec.mdx` と制御状態を同期し、変更した宣言、検査結果、承認の有無、保証範囲を報告する。要件の承認を得た範囲で [設計](../kiro-spec-design/SKILL.md) に進む。
