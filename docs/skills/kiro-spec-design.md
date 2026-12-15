# kiro-spec-design

承認済みの Spec.lean に基づき、Design.lean で判定関数を定義して仕様との同値性を証明する。

## いつ使うか

仕様を満たす結果だけを受け入れる判定関数を作るときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

承認済みの `Spec.lean` と外部データの前提を確認します。仕様を満たす出力をすべて許可できるかも検討します。

## プロンプト例

```text
$kiro-spec-design notifications 承認済みの Spec に対する checkSpec を設計し、同値性を証明して、外部の応答を Lean 入力へ変換する条件を説明してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-design/SKILL.md)
