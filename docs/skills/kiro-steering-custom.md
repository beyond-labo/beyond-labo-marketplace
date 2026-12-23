# kiro-steering-custom

API やテストなど特定領域に限ったプロジェクト方針を Lean で定義する。

## いつ使うか

共通方針から独立した、特定の領域だけに適用する規則を整えるときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象領域と既存方針の関係を確認します。各機能に同じ規則を重複して記述しません。

## プロンプト例

```text
$kiro-steering-custom API の入力エラーに関する採用済みの規則を Lean で定義し、影響する機能の一覧と MDX を更新してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-steering-custom/SKILL.md)
