# kiro-spec-sync

Lean の仕様・依存先と実装の差を点検し、MDX を再生成して承認・完了への影響を同期する。--check は読み取り専用。

## いつ使うか

契約や依存先を変更したとき、あるいは旧 Markdown からの移行範囲を調べるときに使います。

## 前提条件

[Lean SDD の導入と移行](../plugins/okf-sdd.md)に従って `okf-sdd` v0.2.0 を追加してください。検査には Python 3.10 以上と Lean 4.28.0 を使います。

変更根拠と影響する機能を確認します。`--check` は差分の報告だけを行い、Lean、生成物、制御情報を書き換えません。

## プロンプト例

```text
$kiro-spec-sync notifications --check 通知設定の Lean 仕様、生成された MDX と実装の差を調べ、再承認が必要な工程と、完了記録を外して再検証するタスクを示してください。
```

[スキルの定義](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-sync/SKILL.md)
