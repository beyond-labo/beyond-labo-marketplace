# kiro-spec-tasks

承認済みの Lean 要件・設計に対応する型付き実装計画を Tasks.lean に作る。

## いつ使うか

設計と実装の間に、検証できる単位と着手順を定めたいときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

承認済みの `Spec.lean` と `Design.lean` を確認します。各タスクに検査対象の実装と観測方法を明記します。完了は実装後に [kiro-impl](kiro-impl.md) が記録します。

## プロンプト例

```text
$kiro-spec-tasks notifications 要件 ID をカバーする Tasks.lean を作り、設定の保存と API 応答の検査の依存関係を示してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-tasks/SKILL.md)
