# TRAIL

TRAIL（Tracking, Review, And Issue Labels）は、AIコーディングエージェントと開発するリポジトリ向けのGitHubワークフローテンプレートです。
[AIDE](https://github.com/nekolife1984/AIDE)から派生しました。
GitHub Projectは不要で、4つのIssueラベルで進捗を管理します。
初期設定は対象リポジトリの確認と不足ラベルの作成で済みます。
`AGENTS.md`からIssue運用・品質・セキュリティの資料と、初期化・開発フローのスキルを参照できます。

## 初めて使う

GitとGitHub CLI（`gh`）、対象リポジトリのIssueやラベルを操作できるGitHubアカウントを用意します。
GitHubで **Use this template** を選んでリポジトリを作成し、対象ホストからcloneします。

```sh
git clone https://<HOST>/<OWNER>/<REPOSITORY>.git
cd <REPOSITORY>
```

### GitHub認証とラベルの初期化

GitHub.comでは `github.com` を、GitHub Enterpriseでは組織のホスト名を使います。
Enterpriseの場合は以下の例を参考に `GH_HOST` を設定し、すべての `gh` コマンドで維持してください。
`origin` と認証先のホストが一致することを確認します。

```sh
export GH_HOST=github.example.com
gh auth login --web --hostname "$GH_HOST"
gh auth status --hostname "$GH_HOST"
```

認証後、AIエージェントに[trail-init](.agents/skills/trail-init/SKILL.md)の実行を依頼します。
既存ラベルの色や説明を保持し、不足している状態ラベルを作成します。
開始後の運用は[Issueの状態ラベル](.agents/docs/trail/03-labels.md)を参照してください。

## 既存リポジトリへ導入する

Node.js 18以降とPython 3.11以降が必要です。
コピー対象は[導入マニフェスト](scripts/trail_install_manifest.json)に限定します。
`AGENTS.md` 本体の代わりに案内テンプレートを配布します。
まずdry-runで、追加・同一・移動・競合と旧配置の削除対象を確認します。
dry-runでは書き込みを行いません。
既知の制約として、旧配置と新配置の文書が共存する場合、適用時に内容を比較せず旧配置の文書を削除します。旧配置だけにある記載は失われるため、dry-runに表示される削除対象を適用前に確認してください。

```sh
npx --yes --package=github:nekolife1984/TRAIL trail-install /path/to/existing-repository --dry-run
```

計画を確認したら `--apply` を指定します。

```sh
npx --yes --package=github:nekolife1984/TRAIL trail-install /path/to/existing-repository --apply
```

`npx`でGitHubからCLIを取得するにはネットワーク接続が必要です。
TRAILをclone済みなら、同梱のPythonスクリプトも直接実行できます。

```sh
python3 /path/to/TRAIL/scripts/trail_install.py /path/to/existing-repository --dry-run
python3 /path/to/TRAIL/scripts/trail_install.py /path/to/existing-repository --apply
```

通常のコピー対象に競合があれば、全件を表示して書き込みを停止します。
競合ファイルを手動で統合してから再実行してください。
導入後は[trail-init](.agents/skills/trail-init/SKILL.md)で開発ルールの配置を確認します。
`AGENTS.md` の案内が不足していれば、テンプレートを元に既存の記載を保つ変更案を提示します。

既存の `.gitignore` がある場合は、リポジトリルートの `.gitignore` で `.env`、`.env.local`、`.env.production`、`.env.test.local` が無視され、`.env.example` が無視されていないことをGitで確認します。
不足時は `.env`、`.env.*`、`!.env.example` の追記案を表示します。
`--apply` を対話端末（TTY）で実行し、`y` または `yes` と回答すると追記します。
既存内容と権限を保持します。
拒否・入力終了・非対話実行では書き込まず停止します。
追記後の確認が失敗した場合は、追記と作成した導入ファイルをロールバックします。
必要なルールが既に効いている場合、確認や追記は不要です。

`.gitignore` がなければ、`--apply` で配布内容から新規作成します。
同一ファイルはそのまま保持されるため、導入コマンドは再実行できます。

## 詳細

- [開発ルール目次](.agents/docs/trail/00_index.md)
- [Issueの状態ラベル](.agents/docs/trail/03-labels.md)
- [開発フローの実行順序と参照先](.agents/skills/trail-workflow/SKILL.md)
- [初期化の手順](.agents/skills/trail-init/SKILL.md)
- [既存リポジトリ向け導入スクリプト](scripts/trail_install.py)
- [MITライセンス](LICENSE)
