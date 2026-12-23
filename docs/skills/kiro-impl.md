# kiro-impl

承認済みの Tasks.lean に従い、対象タスクを実装して判定関数と実行テストで検証する。

## いつ使うか

承認された計画の一部または全部を実装するときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

実装の許可と対象のタスク ID を確認し、実装前に `gate` を通します。実装を通すために定理や判定条件を弱めません。

## プロンプト例

```text
$kiro-impl notifications 承認済みの未完了タスクを実装し、境界値と生成入力で実際の応答を checkSpec に照合してください。テストとレビューを経たタスクを、実装ファイルと観測例を指定して complete で記録してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-impl/SKILL.md)
