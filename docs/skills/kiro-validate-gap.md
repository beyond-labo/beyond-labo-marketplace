# kiro-validate-gap

実装前に Spec.lean と既存コードの差を調べ、再利用範囲と不足する検証を特定する。

## いつ使うか

既存機能を変更するときに、今のコードで対応できる部分と新たに必要な実装を洗い出します。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象の `Spec.lean` と該当するコード、既存テストを対応付けます。

## プロンプト例

```text
$kiro-validate-gap notifications Spec.lean の許可例と拒否例を現行 API と比較し、不足するテストと変更候補を整理してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-validate-gap/SKILL.md)
