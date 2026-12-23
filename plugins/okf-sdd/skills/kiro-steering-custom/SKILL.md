---
name: kiro-steering-custom
description: API やテストなど特定領域に限ったプロジェクト方針を Lean で定義する。
---

# 領域固有の方針

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. [方針の原則](../kiro-steering/rules/steering-principles.md) に沿って API、認証、テストなど対象領域を特定する。共通方針に重なる場合は責務を重複させず、領域固有の条件を抽出する。
2. 既存の `.kiro/steering/<Name>.lean` を確認する。新規なら `steering/Policy.lean` テンプレートを使い、許可された判断と根拠に沿って適用範囲、例外、判定可能な性質を定義する。
3. 対象領域だけの規則が他領域の前提を変更していないか点検し、[同期](../kiro-spec-sync/SKILL.md) で依存先を再検査する。変更点と残る判断を返す。調査だけの依頼では書き込まない。
