# kiro-spec-quick

単一機能の Lean 要件・設計・タスクを許可された工程まで連続生成し、MDX を再生成する。

## いつ使うか

依存関係が整理済みの単一機能を複数工程にわたって進めるときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

機能の範囲と承認の扱いを明示します。未決の製品判断を自動承認で埋めません。

## プロンプト例

```text
$kiro-spec-quick notifications --auto 決定済みの通知設定の範囲で Lean の要件・設計・タスクを生成し、MDX を更新してください。実装は行いません。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-quick/SKILL.md)
