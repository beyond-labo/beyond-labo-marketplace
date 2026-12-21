# kiro-spec-batch

複数機能の Lean 仕様を依存順に生成・更新し、仕様間の整合を確認する。

## いつ使うか

複数の機能にまたがる変更を依存順に進め、共有する契約を見直すときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象機能と依存関係、工程ごとの許可範囲を確認します。仕様生成の許可だけでは実装を始めません。実装進捗を集計するときは機能ごとに検査し、成功した結果の `verified_tasks` だけを数えます。

## プロンプト例

```text
$kiro-spec-batch --auto 通知設定と通知配信の Lean 仕様を依存順に生成し、受け渡す設定値の整合を確認してください。実装はまだ行いません。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-batch/SKILL.md)
