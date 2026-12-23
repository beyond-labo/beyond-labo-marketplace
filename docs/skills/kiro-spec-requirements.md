# kiro-spec-requirements

業務要件を Spec.lean の入出力と命題に変換し、安全性と充足可能性を証明する。

## いつ使うか

許可する結果と禁止する結果を切り分け、人が確認できる性質を定理にするときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象の機能、既存の条件、入力と出力の具体例を確認します。実装方法は設計工程で扱います。

## プロンプト例

```text
$kiro-spec-requirements notifications 設定変更後に指定した値が保存されることと、同じ操作を繰り返しても値が変わらないことを Spec.lean に表してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-requirements/SKILL.md)
