---
name: kiro-validate-design
description: 実装前に Design.lean の同値性、外部境界、検証計画の妥当性を独立に点検する。
---

# 設計の独立評価

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読み、[kiro-spec-sync](../kiro-spec-sync/SKILL.md) の `--check` で対象の Lean 宣言と依存を確認する。MDX は説明用。読み取り専用の点検では `render`、`snapshot`、`index` や承認・状態の変更を行わない。

1. `Spec.lean` と `Design.lean` を照合する。[設計レビューの観点](rules/design-review.md) を使い、設計者の要約とは独立に検査する。
2. 要件 ID ごとに型・前提・同値性と、実装で観測できる入力・出力の対応を確認する。重要な反例や外部の仮定が検証計画に含まれるかを調べる。
3. 未生成、証明失敗、未同期、矛盾、実装境界の重大な不明点があれば `NO-GO` とし、該当宣言・影響・必要な修正を報告する。それ以外は品質判定として `GO` を示す。工程承認や実装成功とは別に報告する。
4. 修正の依頼もある場合だけ、所有箇所を変更し、同期と影響範囲の再検査を行う。
