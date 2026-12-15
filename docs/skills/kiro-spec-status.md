# kiro-spec-status

Lean 仕様の検査結果、MDX の同期、承認と実装進捗を読み取り専用で報告する。

## いつ使うか

実装に進めるか、どの工程や確認が残っているかを調べたいときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

対象の機能名を指定します。判定結果を報告し、古い MDX や承認の記録を自動で更新しません。

## プロンプト例

```text
$kiro-spec-status notifications Lean の検査、MDX との差分、工程承認、未完了タスクを分けて報告してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-status/SKILL.md)
