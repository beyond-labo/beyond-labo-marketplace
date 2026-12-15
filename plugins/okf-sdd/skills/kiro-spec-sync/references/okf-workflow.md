# Lean SDD の共通手順

[利用環境](setup.md)で実パスを確認する。本文の `$1` は対象機能、`$ARGUMENTS` は依頼内容を表す。仕様の意味を決めるのは Lean の宣言だけ。説明文、生成物、実装の現状、テスト結果は仕様を書き換える根拠として自動採用しない。

## ファイルと検査

`.kiro/specs/<feature>/` ごとに独立した Lean モジュール群を置く。feature は小文字英数字をハイフンで区切る。Lean は標準配布のライブラリだけで構成し、上流モジュールを import する。検査中はキャッシュ済みのプロジェクト成果物を使わず、一時ディレクトリで先頭からコンパイルする。

| 工程 | 機械検査対象 | モデル化するときの注意 |
| --- | --- | --- |
| 要件 | [Spec.lean](../assets/settings/templates/specs/Spec.lean) の Input と Output（Lean.FromJson）、requirements（重複のない要件ID）、Spec と Invariant、spec_iff_requirements、spec_safe、spec_total、requirements_nontrivial、invariant_nontrivial | 有効な入力の例、許可例・拒否例を確認する。失敗も出力に表せる。禁止事項・保存条件を個別の定理にし、要件IDに対応付ける。 |
| 設計 | [Design.lean](../assets/settings/templates/specs/Design.lean) の checkSpec と checkSpec_iff | 許される結果をすべて、かつそれだけ受理する。実装と独立した判定、外部変換の前提、検証対象外、失敗時の証拠を決める。 |
| タスク | [Tasks.lean](../assets/settings/templates/specs/Tasks.lean) の tasks | タスクID・要件ID群・先行ID群・作業と検証方法の順。IDの重複、未定義参照、要件漏れ、先行順序、完了済みタスクの前提を検査する。 |

[実例](../assets/examples/coverage/Spec.lean)と[判定関数](../assets/examples/coverage/Design.lean)、[計画](../assets/examples/coverage/Tasks.lean)を参照する。ID ごとの命題を `Requirement id i o` として定義し、その全件の成立と `Spec i o` の同値性を `spec_iff_requirements` で証明する。未定義 ID に True を返す実装は避ける。`spec_safe` は全入力・出力について Spec から Invariant が導けること、`spec_total` は各入力に結果が存在することを示す。`requirements_nontrivial` は各 ID の命題に、`invariant_nontrivial` は不変条件に、それぞれ違反する入出力が少なくとも一つあることを具体例で示す。これで何も禁止しない仕様は不合格になるが、禁止すべき範囲をすべて表しているかはレビューで確かめる。常に真の条件、空の入力型、仮定の過剰追加、答えを仕様として埋め込む変更はレビューで退ける。

CLI は必要な定理の型を別モジュールで検査し、コンパイル済みモジュールの全宣言が使う公理を Lean の標準公理 propext、Classical.choice、Quot.sound に制限する。警告をエラーとし、sorry、admit、独自公理、native_decide などの省略・追加信頼を許容しない。証明した関数と異なる処理を実行させる implemented_by と extern も拒否する。この検査は悪意のあるメタプログラムへの防御ではない。追加の補題の意味、IDと主張の意味の対応、入力変換や外部実装全体の正しさまでは保証しない。実装担当が検査を弱めたり、検査プログラムを差し替えたりして合格にしないよう、判定基準の変更を別途審査する。

## 説明と方針

- `--!` で始める行に意図、説明、具体例、変更理由、出典、外部前提を書く。説明の言語は spec.json.language に従う。CLI はこれらを説明段落として抽出し、Lean 原文をコードとして収録する。説明欄に JSX や実行式を埋め込まない。
- 同名の `.mdx` と任意の `index.mdx` は再生成可能な表示用ファイル。手編集、逆変換、承認情報の複製は禁止。差異を見つけたら Lean を確認して再生成する。手書きの既存 MDX は自動置換しない。
- 探索だけなら任意の Brief.lean に候補型・未決事項を置き、spec.json は不要。方針は `.kiro/steering/` に [Policy.lean](../assets/settings/templates/steering/Policy.lean) など大文字で始まる独立したモジュールとして置く。型付き計画 Roadmap.lean も同じ。各方針は単独でコンパイルする。関連仕様とは依存記録と意味の照合で結ぶ。方針と各仕様の同値性は自動証明しない。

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
python3 "$cli" oracle --root . --feature example < observed.jsonl
```

- init は初期状態と未完成の Spec.lean、Spec.mdx を作る。初期化だけでは検査に合格しない。render と index は説明の生成のみ。共有方針や全体索引の更新は担当を一人にし、対象全体を確認してから feature 指定を外す。check はプロジェクトを変更しない。対象なしと検証実施を混同しない。
- check は変更後の入力記録が古ければ NEEDS_REVIEW を返す。その場合は差分の意味を確認し、必要な同期後に snapshot を行う。snapshot 自体も検査し、成功時に checked_inputs のみを更新する。承認済みの内容が変わっていれば STALE_APPROVAL で失敗し、記録を更新しない。判定条件を弱めて記録を取り直さない。CI で render や snapshot を自動実行して差分を隠さない。
- approve は snapshot 済みの入力を検査し、`--stage` の approved を true にして、承認対象のハッシュを approved_inputs に記録する。対象は、その工程までの Lean と、依存する上流の Lean・方針。`--!` の説明行と空行は含めない。前工程が未承認なら失敗し、ready_for_implementation は変更しない。
- oracle は各行が `{"input": ..., "output": ...}` の JSON Lines を読み、違反した1始まりの行番号を failed_lines に返す。空入力、変換失敗、証明失敗、違反のいずれも非ゼロ終了。モデル化していない余分な JSON 項目、型変換時の丸めなどは別途テストする。固定例と PBT で実装を動かし、再現入力・操作順・時刻・実装版・検査結果を残す。秘密は含めない。未実行のケースに証明を拡張して報告しない。

## 工程制御

[init.json](../assets/settings/templates/specs/init.json) の形式を保つ。spec.json に業務ルールを書かない。

1. 要件・設計・タスクの順に approvals の requirements、design、tasks の generated を true にし、phase を requirements-generated、design-generated、tasks-generated と進める。更新時は生成済みの最終工程と updated_at を記録する。承認は前工程から順に、既存の許可範囲で approve を使って記録する。approved を手で true にしない。未承認のまま後続工程へ進めない。品質合格、snapshot、実装許可、外部公開はそれぞれ別の判断。
2. depends_on は関連する上流の .lean や検査対象コードのリポジトリ相対パス配列。上流の Spec.lean、Design.lean、Tasks.lean は参照した工程の承認を gate で確認する。Brief.lean は契約に使わない。上流 feature は推移的に検査し、古い入力記録、循環、欠落を許さない。.md / .mdx と制御状態は依存契約に使わない。外部出典はコメントに置き、必要なら別途確認する。
3. 意味変更時は最初の影響工程と下流の approved を false、ready_for_implementation を false にする。freshness.status は needs-sync、pending に path と reason を記録する。completed_tasks は検証済みの末端ID配列。影響したIDとその完了前提を失った下流IDを外す。承認後に Lean の内容が変わった工程は STALE_APPROVAL になる。approved_inputs を書き換えて解消せず、承認を取り直す。説明の修正だけで承認を失効させない。
4. 初期状態は unchecked。意味の照合と snapshot 後に未解決事項がなければ pending を空にして current とする。全成果物が生成・承認済みで current、保留なしの場合だけ ready_for_implementation を true にする。check を再実行し、実装開始には gate の成功とユーザーの実装許可を求める。判定フラグだけを信用しない。検査は承認者の本人性や実装完了まで認定しない。approve は承認した内容を固定するだけで、利用者の承認そのものの代わりにはならない。
