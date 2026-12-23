# Lean SDD の共通手順

[利用環境](setup.md)で実パスを確認する。本文の `$1` は対象機能、`$ARGUMENTS` は依頼内容を表す。仕様の意味を決めるのは Lean の宣言だけ。説明文、生成物、実装の現状、テスト結果は仕様を書き換える根拠として自動採用しない。

## ファイルと検査

`.kiro/specs/<feature>/` ごとに独立した Lean モジュール群を置く。feature は小文字英数字をハイフンで区切る。Lean は標準配布のライブラリだけで構成し、上流モジュールを import する。検査中はキャッシュ済みのプロジェクト成果物を使わず、一時ディレクトリで先頭からコンパイルする。

| 工程 | 機械検査対象 | モデル化するときの注意 |
| --- | --- | --- |
| 要件 | [Spec.lean](../assets/settings/templates/specs/Spec.lean) の Input と Output（Lean.FromJson）、requirements（重複のない要件ID）、任意の externalRequirements（Lean で証明しない要件）、Spec と Invariant、spec_iff_requirements、spec_safe、spec_total、requirements_nontrivial、invariant_nontrivial | 有効な入力の例、許可例・拒否例を確認する。失敗も出力に表せる。禁止事項・保存条件を個別の定理にし、要件IDに対応付ける。 |
| 設計 | [Design.lean](../assets/settings/templates/specs/Design.lean) の checkSpec と checkSpec_iff | 許される結果をすべて、かつそれだけ受理する。実装と独立した判定、外部変換の前提、検証対象外、失敗時の証拠を決める。 |
| タスク | [Tasks.lean](../assets/settings/templates/specs/Tasks.lean) の tasks | タスクID・要件ID群・先行ID群・作業と検証方法の順。IDの重複、未定義参照、要件漏れ、先行順序、完了済みタスクの前提を検査する。要件ID群には requirements と externalRequirements の ID を使える。準備や移行のタスクは要件ID群を空にでき、後続タスクの先行IDに含まれる必要がある。 |

[実例](../assets/examples/coverage/Spec.lean)と[判定関数](../assets/examples/coverage/Design.lean)、[計画](../assets/examples/coverage/Tasks.lean)を参照する。ID ごとの命題を `Requirement id i o` として定義し、その全件の成立と `Spec i o` の同値性を `spec_iff_requirements` で証明する。未定義 ID に True を返す実装は避ける。`spec_safe` は全入力・出力について Spec から Invariant が導けること、`spec_total` は各入力に結果が存在することを示す。`requirements_nontrivial` は各 ID の命題に、`invariant_nontrivial` は不変条件に、それぞれ違反する入出力が少なくとも一つあることを具体例で示す。これで何も禁止しない仕様は不合格になるが、禁止すべき範囲をすべて表しているかはレビューで確かめる。常に真の条件、空の入力型、仮定の過剰追加、答えを仕様として埋め込む変更はレビューで退ける。

設計の監査と観測例の判定では `Spec` と `Design` の両方を読み込む。CLI は必要な定理の型を別モジュールで検査し、コンパイル済みモジュールの全宣言が使う公理を Lean の標準公理 propext、Classical.choice、Quot.sound に制限する。警告をエラーとし、sorry、admit、独自公理、native_decide などの省略・追加信頼を許容しない。証明した関数と異なる処理を実行させる implemented_by と extern も拒否する。この検査は悪意のあるメタプログラムへの防御ではない。追加の補題の意味、IDと主張の意味の対応、入力変換や外部実装全体の正しさまでは保証しない。実装担当が検査を弱めたり、検査プログラムを差し替えたりして合格にしないよう、判定基準の変更を別途審査する。

## 説明と方針

- 行頭の `--!` コメントに意図、具体例、変更理由、出典、外部前提を書く。説明の言語は `spec.json.language` に従う。CLI は説明コメントと判別できた行だけを MDX の段落に抽出し、Lean 原文をコードとして収録する。未完成の雛形でも同じ判定を使う。生文字列、ブロックコメントなど字句の終わりを確定できない構文が現れた行からファイル末尾までは、空行や `--!` も承認対象に含め、説明段落には抽出しない。説明はその構文より前に置く。説明欄に JSX や実行式を埋め込まない。
- 同名の `.mdx` と任意の `index.mdx` は再生成可能な表示用ファイル。手編集、逆変換、承認情報の複製は禁止。差異を見つけたら Lean を確認して再生成する。手書きの既存 MDX は自動置換しない。
- 探索だけなら任意の Brief.lean に候補型・未決事項を置き、spec.json は不要。方針は `.kiro/steering/` に [Policy.lean](../assets/settings/templates/steering/Policy.lean) など大文字で始まる独立したモジュールとして置く。型付き計画 Roadmap.lean も同じ。各方針は Lean の標準ライブラリだけを import し、単独でコンパイルする。共有する型や上限値は方針に一度だけ定義し、各仕様は下の「依存先の import」で参照する。値を書き写さない。方針と各仕様の同値性は自動証明しない。

## 依存先の import

`depends_on` に登録した方針と、上流機能の `Spec.lean` は、その機能の `Spec.lean`、`Design.lean`、`Tasks.lean` から import できる。

| 依存先 | import | 宣言の参照 |
| --- | --- | --- |
| `.kiro/steering/Policy.lean` | `import Steering.Policy` | `Steering.Policy.limit` |
| `.kiro/specs/order-flow/Spec.lean` | `import Specs.OrderFlow.Spec` | `Specs.OrderFlow.Spec`、`Specs.OrderFlow.Input` |

- CLI は検査用の一時ディレクトリへ依存先をコピーし、import 行より後ろを表の名前空間で囲んでからコンパイルする。依存先のファイルは書き換えない。各機能の `Input` や `Spec` は従来どおりトップレベルに定義する。
- 機能名はハイフンで区切った各部分の先頭を大文字にする。数字で始まる部分は `_` を前に付ける（`oauth-2` は `Oauth_2`）。import される機能の名前は英字で始める。
- import 行はファイルの先頭に置く。ブロックコメントより後ろにあると、名前空間で囲めずコンパイルに失敗する。
- 上流機能の `Design.lean` と `Tasks.lean`、`depends_on` にないファイルは import できない。上流が依存する方針と機能は推移的に使える。
- 承認と入力記録は import した依存先の内容を含む。方針の値を変えると、その値を使う証明は再コンパイルで失敗し、承認は STALE_APPROVAL になる。

## Lean で証明しない要件

性能、可用性、運用条件など、1回の入出力の関係で表せない要件は、`Spec.lean` の `externalRequirements` に ID、検証方法、内容を列挙する。説明コメントだけに書かない。

```lean
def externalRequirements : List (String × String × String) := [
  ("NFR-1", "test", "p95 の応答時間が 200ms 以下"),
  ("NFR-2", "review", "鍵の更新手順が運用手順書にある")
]
```

- 検証方法は `"test"`（実行結果で確かめる）か `"review"`（人が確かめる）。ID は `requirements` と重複させない。宣言を省くと空として扱う。
- これらは `spec_iff_requirements` と `oracle` の対象外。CLI が検査するのは、ID の形式と、どれかのタスクが担当していることだけ。内容が満たされたかは判定しない。
- 入出力の関係で表せる要件をここへ移して証明を避けない。移した場合は要件の意味変更として承認を取り直す。

## 操作

```sh
cli="$SKILL_DIR/scripts/okf.py"
python3 "$cli" init --root . --feature example
# 各工程でテンプレートの未確定箇所を具体化し、生成した工程だけ制御状態を更新する
python3 "$cli" render --root . --feature example
python3 "$cli" check --root . --feature example
# 意味の再確認が済んだ場合だけ入力記録を更新する
python3 "$cli" snapshot --root . --feature example --reviewed
# 利用者が承認した工程だけを、前工程から順に記録する
python3 "$cli" approve --root . --feature example --stage requirements
python3 "$cli" index --root . --feature example
python3 "$cli" check --root . --feature example
# 実装に着手する前
python3 "$cli" gate --root . --feature example
# 設計以降、実際の実装の入力と観測結果を1行1件で渡す
python3 "$cli" oracle --root . --feature example < tests/observed.jsonl
```

- init は初期状態と未完成の Spec.lean、Spec.mdx を作る。初期化だけでは検査に合格しない。render と index は説明の生成のみ。共有方針や全体索引の更新は担当を一人にし、対象全体を確認してから feature 指定を外す。check はプロジェクトを変更しない。対象なしと検証実施を混同しない。
- check は変更後の入力記録が古ければ NEEDS_REVIEW を返す。その場合は差分の意味を確認し、必要な同期後に snapshot を行う。snapshot 自体も検査し、成功時に checked_inputs のみを更新する。承認済みの内容が変わっていれば STALE_APPROVAL で失敗し、記録を更新しない。判定条件を弱めて記録を取り直さない。CI で render や snapshot を自動実行して差分を隠さない。
- approve は snapshot 済みの入力を検査し、`--stage` の approved を true にして、承認対象のハッシュを approved_inputs に記録する。対象は、その工程までの Lean と、依存する上流の Lean・方針。説明コメントと判別できた `--!` 行は除く。前工程が未承認なら失敗し、ready_for_implementation は変更しない。
- oracle は各行が `{"input": ..., "output": ...}` の JSON Lines を読み、違反した1始まりの行番号を failed_lines に返す。空入力、変換失敗、証明失敗、違反のいずれも非ゼロ終了。モデル化していない余分な JSON 項目、型変換時の丸めなどは別途テストする。固定例と PBT で実装を動かし、再現入力・操作順・時刻・実装版・検査結果を残す。秘密は含めない。未実行のケースに証明を拡張して報告しない。

## タスク完了の記録と再検査

[実装担当](../../kiro-impl/SKILL.md) が実装テストとレビューを終え、[証拠を照合](../../kiro-verify-completion/SKILL.md)した後、タスクごとに次を実行する。読み取り専用の点検では実行しない。

```sh
python3 "$cli" complete --root . --feature example --task 1 --implementation src/foo.py --cases tests/observed.jsonl
# externalRequirements の要件を担当するタスク、要件ID群が空の準備タスク
python3 "$cli" complete --root . --feature example --task 3 --implementation src/foo.py --evidence tests/load-test.log
```

- `--implementation` は対象の実装ファイルごとに繰り返せる。`--cases` はその版の実装から取得した、機密情報を含まない非空の JSON Lines を指定する。形式は `oracle` と同じ。`--evidence` には負荷試験のログやレビュー記録など、Lean の外で確かめた結果のファイルを指定する。`requirements` の ID を担当するタスクは `--cases`、`externalRequirements` の ID を担当するタスクと要件ID群が空のタスクは `--evidence` が必要で、両方を担当するなら両方を渡す。不要な方を渡すと失敗する。`.md` と `.mdx` は使えない。これらはリポジトリ内で `.kiro` の外にある別々の通常ファイルとし、ルートからの相対パスで指定する。
- `complete` は `gate` の条件、先行タスクの完了、観測例の合格を確認する。成功したときだけ `spec.json` の `completed_tasks` に ID を加え、`completion_evidence` にその ID、承認対象の Lean 入力、先行タスクの証拠、実装と観測例・証拠ファイルの内容のハッシュを結び付けた合格記録を保存する。CLI は `--evidence` の中身を判定しない。内容が要件を満たすかは [証拠の照合](../../kiro-verify-completion/SKILL.md) で確かめる。ID や証拠を手で追加しない。
- `check`、`gate`、`complete` は保存済みの証拠を現在の入力と照合し、記録した全ケースを再判定する。進捗には `--feature` 指定で成功したこれらのコマンドの `verified_tasks` だけを使う。失敗時は未検証とし、保存された ID や過去の出力で補わない。
- 再判定は実装を再実行しない。ハッシュと判定結果からは、証拠が手書きか、実装から採取したかまでは分からない。テストコマンド、対象の差分、生成条件、実出力を別途照合し、実装や環境が変わったら該当するテストを再実行する。

### 証拠が古くなった場合

更新時には次の範囲で `completed_tasks` の ID と `completion_evidence` の対応する記録を必ず一緒に外す。読み取り専用の場合は対象と理由だけを報告する。

- 実装、観測例または証拠ファイルの変更時はそのファイルに依存する全タスクと、それらを前提とする下流タスクを対象にする。
- 承認対象の Lean 入力が変わった場合は、該当機能の全件を外す。依存先の変更も同様に確認する。

必要な同期と再承認を済ませ、`gate` を再実行する。実装を再検証して観測例を取り直し、先行順に `complete` を実行する。古いハッシュの上書きや `snapshot` だけで完了を復元しない。

## 工程制御

[init.json](../assets/settings/templates/specs/init.json) の形式を保つ。spec.json に業務ルールを書かない。

1. 要件・設計・タスクの順に approvals の requirements、design、tasks の generated を true にし、phase を requirements-generated、design-generated、tasks-generated と進める。更新時は生成済みの最終工程と updated_at を記録する。承認は前工程から順に、既存の許可範囲で approve を使って記録する。approved を手で true にしない。未承認のまま後続工程へ進めない。品質合格、snapshot、実装許可、外部公開はそれぞれ別の判断。
2. depends_on は関連する上流の .lean や検査対象コードのリポジトリ相対パス配列。上流の Spec.lean、Design.lean、Tasks.lean は参照した工程の承認を gate で確認する。Brief.lean は契約に使わない。方針と上流の Spec.lean は「依存先の import」の形で import できる。上流 feature は推移的に検査し、古い入力記録、循環、欠落を許さない。.md / .mdx と制御状態は依存契約に使わない。外部出典はコメントに置き、必要なら別途確認する。
3. 意味変更時は最初の影響工程と下流の approved を false、ready_for_implementation を false にする。freshness.status は needs-sync、pending に path と reason を記録する。完了記録は上記の「証拠が古くなった場合」に従う。承認後に Lean の内容が変わった工程は STALE_APPROVAL になる。approved_inputs を書き換えて解消せず、承認を取り直す。承認対象の変わらない説明の修正だけで承認を失効させない。
4. 初期状態は unchecked。意味の照合と snapshot 後に未解決事項がなければ pending を空にして current とする。全成果物が生成・承認済みで current、保留なしの場合だけ ready_for_implementation を true にする。check を再実行し、実装開始には gate の成功とユーザーの実装許可を求める。判定フラグだけを信用しない。検査は承認者の本人性や実装完了まで認定しない。approve は承認した内容を固定するだけで、利用者の承認そのものの代わりにはならない。
