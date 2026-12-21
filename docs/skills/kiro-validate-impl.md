# kiro-validate-impl

実装後に Lean 要件ごとの適合性とタスク間の統合を実システムの検証結果から評価する。

## いつ使うか

実装後に、タスクを組み合わせても意図した振る舞いが保たれるかを確認します。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

機能ごとの完了記録を再検査し、実行環境と実際の応答をテスト記録に照らして確認します。実際のシステムで試していない入力まで合格とみなしません。

## プロンプト例

```text
$kiro-validate-impl notifications 実際の設定変更 API に境界値と生成入力を渡し、応答を oracle に照合して、未検証の要件 ID も報告してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-validate-impl/SKILL.md)
