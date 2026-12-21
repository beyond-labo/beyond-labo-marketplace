# kiro-review

実装差分を承認済みの Lean 契約と照らし、欠陥や判定基準の弱体化を指摘する。

## いつ使うか

実装を受け入れる前に、期待値が実装に合わせて変更されていないかも含めて差分を確認します。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象の差分、対応する Lean 宣言、テストの実行記録を確認します。完了の証拠に使った観測値が対象実装から得られたかも確認します。レビューと工程の承認は別に扱います。

## プロンプト例

```text
$kiro-review notifications 今回の差分で判定条件が弱くなっていないか、要件と実装の両方から読み取り専用でレビューしてください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-review/SKILL.md)
