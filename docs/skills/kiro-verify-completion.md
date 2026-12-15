# kiro-verify-completion

タスク完了やリリース可否の主張を Lean の検査結果と対象実装の証拠に照らして判定する。

## いつ使うか

完了やリリース可否を伝える直前に、報告できる範囲を確定するときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象のバージョンや差分、証明の検査結果、テストの実行結果が同じ対象を示しているか確認します。

## プロンプト例

```text
$kiro-verify-completion notifications 最新差分に対する証明の検査結果、実行テスト、未実施の確認を整理し、完了と報告できる範囲を示してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-verify-completion/SKILL.md)
