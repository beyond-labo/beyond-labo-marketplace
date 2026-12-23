# Lean SDD

**`okf-sdd` v0.2.0** は、Lean で仕様を定義し、機械検査と実装テストを組み合わせるための18スキルを提供します。業務上の判断は Lean の型、関数、命題、定理に反映します。説明用の MDX はいつでも Lean から再生成できます。

## 導入

[マーケットプレイスを追加](../install.html)し、「個人用」から Lean SDD を選びます。CLI では次のコマンドを使えます。

```sh
codex plugin add okf-sdd@personal
```

新しいタスクで使用する前に、Python 3.10 以上と Lean 4.28.0 を準備し、対象プロジェクトから `python3 --version` と `lean --version` を確認してください。検査 CLI は Python 標準ライブラリを使います。外部サービスの認証や MCP の設定は不要です。

既存のプロジェクトでは、[移行手順](#移行手順)を先に確認してください。

## 初めての仕様を作る

一つの機能を要件からタスクまで進める例です。

```text
$kiro-spec-quick notifications 現在の設定と「有効にする」「無効にする」の操作を入力とし、保存後のメール通知設定を出力とします。操作後は指定した値になり、同じ操作を繰り返しても値が変わらない仕様を作ってください。要件を作成したら、Lean の定理と MDX を提示して承認を待ってください。
```

各工程で、意図した振る舞いが Lean の主張に含まれるかを確認してください。たとえば「同じ操作を繰り返しても値が変わらない」だけなら、設定変更を常に無視する実装も通ります。「有効化すれば有効になり、無効化すれば無効になる」という条件も検査対象にします。

| 工程 | `.kiro/specs/notifications/` に置く正本 | 確認する内容 |
| --- | --- | --- |
| 要件 | `Spec.lean` | 許される入出力を `Spec` で定義し、要件 ID ごとの命題の集合との同値性、不変条件を守ることと、各入力に許される出力が存在することを証明する。各要件と不変条件が禁止する入出力の例も示す |
| 設計 | `Design.lean` | `checkSpec` が合格を返す条件と `Spec` が同値であることを `checkSpec_iff` で証明する |
| タスク | `Tasks.lean` | 型付きの計画で要件 ID、実装タスク、依存関係を対応付ける |

`Tasks.lean` には各タスクの ID、対象の要件 ID、先行タスク ID、作業内容と検証条件を実行順に並べます。検査では、どのタスクからも参照されていない要件や、後ろのタスクに依存する計画を検出します。作業内容が本当に要件を満たすかはレビューと実装テストで確認してください。どの要件にも対応しない準備タスクは要件 ID を空にし、後続タスクの先行タスクに指定します。

各ファイルの `--!` コメントに意図や例を書き、Lean コードと合わせて `Spec.mdx`、`Design.mdx`、`Tasks.mdx` を生成します。説明を直すときも Lean 側のコメントを編集してください。MDX を手で変更しても正式な仕様には反映されません。共通方針は `.kiro/steering/` の Lean ファイルに置き、同じ方法で説明を生成します。

`spec.json` には承認、確認済みの入力、タスクの完了状況などの制御情報を記録します。検査が通っても承認は増えません。承認した工程は `approve --stage requirements` のように記録します。承認対象の Lean 入力が変わると検査は `STALE_APPROVAL` で失敗します。行頭の `--!` が説明コメントと確定できる場合、その説明だけを直しても承認は残ります。複数行文字列内など、判別できない箇所は承認対象です。`--auto` などの一括許可も指定された範囲にのみ適用し、実装や公開の許可とは区別します。

### 共有する定義と、Lean で証明しない要件

複数の機能で使う型や上限値は `.kiro/steering/` の方針に一度だけ定義します。`spec.json` の `depends_on` に登録すると、機能の Lean から import できます。上流機能の `Spec.lean` も同じです。

```lean
import Lean
import Steering.Policy
import Specs.OrderFlow.Spec

def Spec (i : Input) (o : Output) : Prop :=
  o = true ↔ i.items.length ≤ Steering.Policy.limit
```

機能名 `order-flow` は `Specs.OrderFlow` になります。依存先のファイルを書き換える必要はありません。方針の値を変えると、その値を使う証明が失敗し、承認も取り直しになります。

性能や運用条件のように入出力の関係で表せない要件は、`Spec.lean` に ID と検証方法（`"test"` か `"review"`）を付けて列挙します。

```lean
def externalRequirements : List (String × String × String) := [
  ("NFR-1", "test", "p95 の応答時間が 200ms 以下")
]
```

検査では、これらの ID もタスクが担当していることを確認します。内容が満たされたかは判定しないので、テスト結果やレビュー記録で確認してください。

複数の機能にまたがる変更は [kiro-discovery](../skills/kiro-discovery.md) で範囲を確認し、[kiro-spec-batch](../skills/kiro-spec-batch.md) で依存順に進めます。承認済みのタスクを実装する場合は [kiro-impl](../skills/kiro-impl.md) を使います。

## 検査と CI

次の例では、インストールされた `okf-sdd` のディレクトリを環境変数 `OKF_SDD` に設定し、仕様を置くプロジェクトのルートで実行します。Lean のコードを実行するため、検査対象と実行環境の信頼性を確認してください。

```sh
cli="${OKF_SDD}/skills/kiro-spec-sync/scripts/okf.py"
python3 "$cli" check --root . --feature notifications
```

- **編集時** は `render` で MDX を生成します。承認範囲や依存先への影響を確認した後に `snapshot --reviewed` で入力を記録します。利用者の承認を得た工程は、前工程から順に `approve --stage` で記録します。
- **CI** では `check` で Lean の証明と MDX の一致を読み取り専用で検査します。古い生成物を見つけられるよう、検査の直前に自動で上書きしません。
- **実装前** は `gate` で承認と実装準備状態を含めて確認します。工程の承認を受ける前の作業では、`check` が成功しても `gate` は通りません。

実装後は、固定の境界値やプロパティベーステスト（PBT）で入力を生成し、実際のシステムを動かします。各行に `{"input": ..., "output": ...}` の形で実際の入出力を記録した JSON Lines ファイルを用意し、`oracle` に渡します。値の形はその機能の Lean の入出力型に合わせます。

```sh
python3 "$cli" oracle --root . --feature notifications < tests/observed.jsonl
```

一件でも違反があれば終了コードはゼロ以外になります。証明で確認した判定関数の正しさと、実装に対して実行したテストの結果は分けて報告します。失敗した入力を保存し、同じ状態で再現できることも確認してください。

### 判定結果の読み方

[同梱例の coverage](https://github.com/beyond-labo/beyond-labo-marketplace/tree/main/plugins/okf-sdd/skills/kiro-spec-sync/assets/examples/coverage) では、参加に同意した時間枠を `accepted`、予定の候補を `requested` とします。次の2行は、同じ候補に対する異なる実装の応答です。

```jsonl
{"input":{"accepted":[1],"requested":[1,2]},"output":false}
{"input":{"accepted":[1],"requested":[1,2]},"output":true}
```

1行目は **合格** です。未承諾の枠 2 が含まれるので、参加を拒否する `false` が正しい結果です。2行目は未承諾の枠まで許可するため **不合格** になります。アプリの返した真偽値と `oracle` の合否を分けて読んでください。

### タスクの完了記録

`kiro-impl` は実装テストとレビューを終えた後、`complete` でタスクの完了を記録します。実装前の `gate` と同じ条件を満たし、先行タスクが完了していることが必要です。

```sh
python3 "$cli" complete --root . --feature notifications --task 1 --implementation src/notifications.py --cases tests/observed.jsonl
python3 "$cli" check --root . --feature notifications
```

- `externalRequirements` の要件を担当するタスクと準備タスクでは、`--cases` の代わりに、負荷試験のログなどのファイルを `--evidence` で渡します。両方の要件を担当するタスクには両方が必要です。
- 実装ファイルが複数あるときは `--implementation` を繰り返します。`--cases` には `oracle` と同じ形式で機密情報を含まない観測例を1件以上保存します。両方ともリポジトリ内の `.kiro` 外にある別々の通常ファイルを、ルートからの相対パスで指定します。
- 全件合格したときだけ、`spec.json` の `completed_tasks` と `completion_evidence` に完了 ID と証拠が加わります。証拠にはタスク ID と、承認対象の Lean 入力、実装ファイル、観測ファイルのハッシュが結び付きます。
- `check` と `gate` は記録を照合し、全ケースを再判定します。進捗には機能を指定して成功した `check`、`gate`、`complete` の `verified_tasks` だけを数えます。検査失敗時は未検証です。保存した入力と応答が実際の実装から得られたかは、テストの実行記録で別途確認します。

実装や観測ファイルを変更したら、対象タスクとそれに依存するすべてのタスクを再検証します。承認対象の Lean 入力を変更した場合は、その機能の全タスクが対象です。対象の ID と証拠を両方外し、必要な承認を取り直してからテストを実行し、依存順に完了を記録し直します。

## 移行手順

**Lean へ移行済みの場合**　証拠のない手入力の完了 ID は取り除き、[タスクの完了記録](#タスクの完了記録)に従って再検証します。

**旧 Markdown を使っている場合**

v0.1.0 の「OKF + SDD」とプラグイン ID、スキル名は同じです。プロジェクトのファイル形式が変わるため、プラグイン更新だけでは移行は完了しません。

1. 古い `.kiro` と制御ファイルを履歴に残し、同名のローカルスキルや `AGENTS.md` が旧手順を指していないか確認します。まず一つの機能を `$kiro-spec-sync notifications --check` で点検します。旧形式を示す `MIGRATION_REQUIRED` があれば、次の手順へ進みます。
2. 旧 Markdown の要件 ID、依存する方針、判断が必要な箇所を棚卸しします。旧記述は移行の資料として保ち、曖昧な業務判断を実装から推測しません。
3. 旧版と分けた作業場所に新形式を用意し、要件、設計、タスクの順に Lean 化します。旧版の承認や完了状態を自動で引き継がず、各段階で対応関係と証明を確認します。
4. MDX を生成し、テスト入力と実装の応答を照合します。新しい参照先と承認範囲の確認後に切り替えます。旧文書を自動で上書き・削除する処理はありません。

[設定と移行の詳細](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-sync/references/setup.md)と[検査の共通手順](https://github.com/beyond-labo/beyond-labo-marketplace/blob/main/plugins/okf-sdd/skills/kiro-spec-sync/references/okf-workflow.md)を参照してください。

## 含まれる SKILL

- [kiro-debug](../skills/kiro-debug.md)　Lean の証明や実装テストの失敗を再現し、原因と再検証手順を絞り込む。
- [kiro-discovery](../skills/kiro-discovery.md)　変更範囲を調べ、既存の Lean 仕様の更新、新規仕様、直接修正を振り分ける。
- [kiro-impl](../skills/kiro-impl.md)　承認済みの Tasks.lean に従い、対象タスクを実装して判定関数と実行テストで検証する。
- [kiro-review](../skills/kiro-review.md)　実装差分を承認済みの Lean 契約と照らし、欠陥や判定基準の弱体化を指摘する。
- [kiro-spec-batch](../skills/kiro-spec-batch.md)　複数機能の Lean 仕様を依存順に生成・更新し、仕様間の整合を確認する。
- [kiro-spec-design](../skills/kiro-spec-design.md)　承認済みの Spec.lean に基づき、Design.lean で判定関数を定義して仕様との同値性を証明する。
- [kiro-spec-init](../skills/kiro-spec-init.md)　新しい機能の Lean 仕様を置く場所と工程管理用の spec.json を初期化する。
- [kiro-spec-quick](../skills/kiro-spec-quick.md)　単一機能の Lean 要件・設計・タスクを許可された工程まで連続生成し、MDX を再生成する。
- [kiro-spec-requirements](../skills/kiro-spec-requirements.md)　業務要件を Spec.lean の入出力と命題に変換し、安全性と充足可能性を証明する。
- [kiro-spec-status](../skills/kiro-spec-status.md)　Lean 仕様の検査結果、MDX の同期、承認と実装進捗を読み取り専用で報告する。
- [kiro-spec-sync](../skills/kiro-spec-sync.md)　Lean の仕様・依存先と実装の差を点検し、MDX を再生成して承認・完了への影響を同期する。--check は読み取り専用。
- [kiro-spec-tasks](../skills/kiro-spec-tasks.md)　承認済みの Lean 要件・設計に対応する型付き実装計画を Tasks.lean に作る。
- [kiro-steering](../skills/kiro-steering.md)　複数機能に共通する製品・技術・構造の方針を Lean で定義し、影響先を確認する。
- [kiro-steering-custom](../skills/kiro-steering-custom.md)　API やテストなど特定領域に限ったプロジェクト方針を Lean で定義する。
- [kiro-validate-design](../skills/kiro-validate-design.md)　実装前に Design.lean の同値性、外部境界、検証計画の妥当性を独立に点検する。
- [kiro-validate-gap](../skills/kiro-validate-gap.md)　実装前に Spec.lean と既存コードの差を調べ、再利用範囲と不足する検証を特定する。
- [kiro-validate-impl](../skills/kiro-validate-impl.md)　実装後に Lean 要件ごとの適合性とタスク間の統合を実システムの検証結果から評価する。
- [kiro-verify-completion](../skills/kiro-verify-completion.md)　タスク完了やリリース可否の主張を Lean の検査結果と対象実装の証拠に照らして判定する。

[設計と旧版の検証記録](../research/okf-sdd.md)
