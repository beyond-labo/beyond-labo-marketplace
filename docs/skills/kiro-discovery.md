# kiro-discovery

変更範囲を調べ、既存の Lean 仕様の更新、新規仕様、直接修正を振り分ける。

## いつ使うか

新しい依頼が、既存契約の変更か独立した機能かを調べたいときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

依頼の目的と既存の Lean 仕様、コードを確認します。未決事項は決定済みの規則と区別します。

## プロンプト例

```text
$kiro-discovery 通知の一時停止を追加したいです。通知設定の既存契約への影響と、新しい仕様を作る必要性を調べてください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-discovery/SKILL.md)
