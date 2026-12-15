# kiro-steering

複数機能に共通する製品・技術・構造の方針を Lean で定義し、影響先を確認する。

## いつ使うか

機能間で共通に守る方針を定義し、個別仕様への影響を判断するときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

採用された判断と関連する実装を確認します。共通方針の Lean ファイルは `.kiro/steering/` に置きます。

## プロンプト例

```text
$kiro-steering 通知設定を本人だけが変更できるという共通方針を Lean で表し、依存する仕様と説明用の MDX を確認してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-steering/SKILL.md)
