---
name: kiro-spec-init
description: 新しい機能の Lean 仕様を置く場所と工程管理用の spec.json を初期化する。
---

# 単一機能の初期化

[利用環境](../kiro-spec-sync/references/setup.md) と [共通手順](../kiro-spec-sync/references/okf-workflow.md) を読む。仕様の正本は Lean の宣言で、`--!` コメントは説明に使う。MDX は `render` で生成し、手で変更しない。

1. 依頼と `.kiro/specs/` の既存契約、必要なら `Brief.lean` と関連方針を照合し、機能名を決める。同じ責務なら既存機能の [同期](../kiro-spec-sync/SKILL.md) に進む。衝突回避のためだけに別名を作らない。
2. 既存の制御 JSON、旧仕様、利用者の編集がある場合は保護する。旧形式の承認を引き継がず、`MIGRATION_REQUIRED` は移行手順に沿って扱う。
3. 新規のときだけ共通 CLI の `init --root . --feature NAME` を使う。生成物と既存ファイルの保持を確認する。説明言語は明示指定とプロジェクト設定に合わせ、不明なら日本語にする。
4. 初期化で作成する `Spec.lean` は未置換箇所を含む雛形。要件を生成して証明するまでは検査に合格しない。初期化で証明済み、承認済み、実装可能と記録しない。結果として作成・再利用したパスと未決事項を示し、許可があれば [要件生成](../kiro-spec-requirements/SKILL.md) へ進む。
