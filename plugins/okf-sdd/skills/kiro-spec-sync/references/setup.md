# 利用環境と旧形式からの移行

インストール済みの `kiro-spec-sync/SKILL.md` がある実ディレクトリを `SKILL_DIR` に設定する。バージョン名やプロジェクト内の同名スキルを推測しない。相対リンクは記載元のファイルから解決する。以下は対象プロジェクトのルートで実行する。

## 依存と配布物

Python 3.10 以上の標準ライブラリと [Lean 4](https://lean-lang.org/) を使う。検査バージョンは [lean-toolchain](../assets/settings/lean-toolchain) で固定する。Elan なら事前に以下を実行し、ネットワークを必要としない検査環境を用意できる。CLI は作業用の一時ディレクトリでこの版を選択する。Elan 以外の場合は同じ版の `lean` を PATH に置く。

```sh
elan toolchain install "$(cat "$SKILL_DIR/assets/settings/lean-toolchain")"
python3 --version
```

Lean はコード実行を伴う。信頼できるソースを検査し、外部投稿の変更には書き込み権限や秘密を持たない隔離環境を使う。一時ディレクトリはセキュリティ境界ではない。MCP や外部サービスの認証は不要。

[同梱テンプレート](../assets/settings/templates) を直接利用できる。任意でプロジェクト設定にコピーする場合は次の順に行う。

```sh
python3 "$SKILL_DIR/scripts/setup_project.py" --root .
python3 "$SKILL_DIR/scripts/setup_project.py" --root . --apply
```

計画は読み取り専用。`--apply` は新規ファイルと前回配布から未変更の資産だけを更新する。ローカル変更は preserve-local として残す。管理記録は `.kiro/settings/okf-sdd-install.json`。旧テンプレートを削除せず、仕様、承認、AGENTS.md、エージェント設定も変更しない。独自テンプレートは同じ契約に合わせて使う。init は常に同梱版を使う。

## v0.1.0 → v0.2.0

1. [共通手順](okf-workflow.md)の check で一機能ずつ点検する。旧 .md や旧制御 JSON は MIGRATION_REQUIRED。旧プロファイル、手順、承認を暗黙に引き継がない。
2. 旧ファイルをそのまま保存し、別の作業ディレクトリで同名の機能を初期化する。既存の要件IDから型・命題・定理・テストへの対応と、未決事項を記録する。資料から確定できない制約を発明しない。履歴は Git 等に保つ。
3. 要件、設計、タスクの順に形式化する。旧チェックリストの完了、承認、依存、実装証拠を個別に再評価する。旧版と判断が分かれる入力例を照合し、関連する方針や参照元も移す。
4. 移行対象と承認が確定してから切り替える。旧資料は対象 bundle の外に保ち、同じ feature に旧正本と新正本を混在させない。プロジェクトで許可されたときだけローカルスキルや AGENTS.md の旧参照を改める。別機能の移行中は `--feature` で範囲を絞る。

## 完了 ID だけを記録していた場合

既に Lean へ移行した機能でも、手書きの `completed_tasks` は完了の証拠にならない。更新時は旧記録を履歴に残し、[制御 JSON の雛形](../assets/settings/templates/specs/init.json) に合わせて証拠のない ID とその下流の完了記録を外す。承認と同期を確認し、実装テストから観測例を取り直す。[共通手順](okf-workflow.md) に沿って実装担当が `complete` で先行順に記録する。読み取り専用なら必要な移行だけを報告する。

独立レビューには必要に応じて [spec-reviewer.toml](../assets/spec-reviewer.toml) を使える。登録は任意。モデルや他プラグインに依存しない。
