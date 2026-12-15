# kiro-validate-design

実装前に Design.lean の同値性、外部境界、検証計画の妥当性を独立に点検する。

## いつ使うか

設計の判定関数を実装テストへ組み込む前に、前提や見逃す条件を確認するときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

要件と設計の Lean 宣言、データ変換の方法、想定するテスト入力を確認します。

## プロンプト例

```text
$kiro-validate-design notifications checkSpec_iff の前提と実際の API 入力の差を調べ、検証範囲の抜けを読み取り専用で報告してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-validate-design/SKILL.md)
