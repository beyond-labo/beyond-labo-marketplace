---
name: kiro-validate-gap
description: 実装前に Spec.lean と既存コードの差を調べ、再利用範囲と不足する検証を特定する。
---

# 実装前の差分調査

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読み、[kiro-spec-sync](../kiro-spec-sync/SKILL.md) の `--check` で対象の Lean 宣言と依存を確認する。MDX は説明用。読み取り専用の点検では `render`、`snapshot`、`index` や承認・状態の変更を行わない。

1. `Spec.lean` の要件 ID と入出力・不変条件を確認する。未承認なら暫定評価とし、要件がなければ比較できない範囲を伝える。
2. [調査の観点](rules/gap-analysis.md) に沿って既存コード、構成、外部契約、テストへの対応を調べる。`Design.lean` があれば判定に必要な入力の取得方法も確認する。
3. 既存の機能が満たす条件、不足する実装、検証不足、未決の製品判断を分ける。要件 ID と具体的なファイル・観測結果を付け、設計へ渡す選択肢を示す。
4. 変更が許可された場合だけ、調査日、出典、置き換えた判断の理由を対象 Lean ファイルの説明コメントに記録して同期する。実装の都合で要件を変更しない。
