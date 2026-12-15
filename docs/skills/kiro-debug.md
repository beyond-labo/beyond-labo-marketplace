# kiro-debug

Lean の証明や実装テストの失敗を再現し、原因と再検証手順を絞り込む。

## いつ使うか

Lean の証明が通らないときや、実際の API の応答を判定関数が拒否したときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

失敗した入力、基準時刻、観測結果、関連する定理を用意します。証明の失敗だけで仕様の矛盾を断定しません。

## プロンプト例

```text
$kiro-debug notifications 無効化操作の後に判定が失敗した入力を再現し、仕様、データ変換、実装のどこでずれたか切り分けてください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-debug/SKILL.md)
