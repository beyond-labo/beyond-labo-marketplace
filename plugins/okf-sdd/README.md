# Lean SDD

`okf-sdd` v0.2.0 は、Lean 4 を仕様の正本として扱う18スキルのプラグインです。既存の `kiro-*` の呼び出し名を維持し、プロジェクトへ出力するファイル形式と検証手順を変更しました。

## 使い方

```sh
codex plugin add okf-sdd@personal
```

Python 3.10 以上と Lean 4.28.0 を使います。Python の依存追加、MCP、API キーは不要です。ツールチェーンの用意と旧版の扱いは [設定と移行](skills/kiro-spec-sync/references/setup.md) を参照してください。

```text
$kiro-discovery 参加者を決める条件のうち、本人の回答範囲だけを検証したい。既存契約と不足する前提を調べてください。
$kiro-spec-quick coverage 時間枠の集合を入力に、候補が空でなく全枠に承諾がある場合に限って時間条件を満たす仕様を作成してください。
$kiro-spec-sync coverage --check
```

単一仕様は quick、複数仕様は batch、承認済みタスクの実装は impl で扱います。一般的な設計相談、文章推敲、Git 操作は対象外です。実装や外部公開にはその範囲の依頼が必要です。

## 正本と説明の関係

| 順序 | 正本 | 検査 |
| --- | --- | --- |
| 1. 要件 | Spec.lean | 要件 ID ごとの命題のすべてが成立することと仕様が同値で、許容される結果が不変条件を満たし、各入力に少なくとも一つ結果がある。各要件と不変条件には禁止する入出力の例がある |
| 2. 設計 | Design.lean | 実行可能な checkSpec が合格を返す条件と仕様が同値である |
| 3. タスク | Tasks.lean | 型付きの計画に要件漏れ、重複 ID、未解決の先行タスクがない |
| 4. 実装 | 対象のアプリ・サービス | 観測した入出力を判定関数で検査し、モデル外の振る舞いを実装テストで確認する |

[検査と工程制御の共通手順](skills/kiro-spec-sync/references/okf-workflow.md) に沿って、`.kiro/specs/<feature>/` と `.kiro/steering/` の Lean から、説明コメントと原文を含む同名の MDX を生成します。説明を直すときは Lean の `--!` 行を編集します。MDX は仕様、承認、タスク状態の入力に使いません。

`spec.json` が扱うのは工程、依存ファイル、確認記録、承認、完了 ID です。承認は `approve --stage` で記録し、その後に Lean の内容が変わると `STALE_APPROVAL` になります。検査は人の意図と命題の一致や実装全体の正しさを保証しません。実装側の変更と判定基準の変更を区別し、後者は独立に確認してください。

## 実行例

インストールされた `kiro-spec-sync` ディレクトリを `SKILL_DIR` に設定します。以下は空の一時プロジェクトで [参加OKの例](skills/kiro-spec-sync/assets/examples/coverage/Spec.lean) を実際に検査する手順です。Lean コードは信頼できる環境で実行してください。

```sh
demo=$(mktemp -d)
cli="$SKILL_DIR/scripts/okf.py"
python3 "$cli" init --root "$demo" --feature coverage --example coverage
python3 "$cli" check --root "$demo" --feature coverage
python3 "$cli" oracle --root "$demo" --feature coverage < "$SKILL_DIR/assets/examples/coverage/cases.jsonl"
```

同梱の3例では `failed_lines` が空になります。次は未承諾の枠を許可しているため、1行目が違反となり非ゼロで終了します。

```sh
echo '{"input":{"accepted":[1],"requested":[1,2]},"output":true}' |
  python3 "$cli" oracle --root "$demo" --feature coverage
```

[生成される説明資料](skills/kiro-spec-sync/assets/examples/coverage/Spec.mdx) も同梱しています。通常の init では `--example` を省き、未完成の雛形から始めます。実装前の gate には全工程の承認と現在の入力の確認が必要です。同梱例は未承認であり、自動的に実装可能にはなりません。

## 旧版からの移行

旧版の Markdown と制御 JSON は資料として保存し、別の作業場所で要件 ID と Lean の命題、テストの対応を一つずつ確認します。既存 .md の一括改名・削除・承認の転記は行いません。移行後の仕様と参照先を確認して切り替えます。旧手順を参照する AGENTS.md やローカルスキルがあれば、利用プロジェクトで移行範囲を決めてください。配布物の SKILL.md と利用ガイドは Codex の規約に従います。

## 配布物のテスト

リポジトリルートで実行します。実際に Lean を呼ぶため、指定版がない場合は失敗します。

```sh
python3 -B -m unittest discover -s plugins/okf-sdd/skills/kiro-spec-sync/tests -v
```
