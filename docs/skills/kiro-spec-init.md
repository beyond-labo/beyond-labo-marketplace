# kiro-spec-init

新しい機能の Lean 仕様を置く場所と工程管理用の spec.json を初期化する。

## いつ使うか

独立した機能の仕様に、初めて名前と置き場所を決めるときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

同じ責務を持つ仕様や既存の `spec.json` がないか確認します。旧形式の移行には同期スキルを使います。

## プロンプト例

```text
$kiro-spec-init notifications メール通知設定の仕様を初期化してください。要件の生成や承認はまだ行いません。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-init/SKILL.md)
