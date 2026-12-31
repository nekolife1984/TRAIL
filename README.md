# TRAIL

TRAIL（Tracking, Review, And Issue Labels）は、AIコーディングエージェントと開発するリポジトリ向けのGitHubワークフローテンプレートです。
[AIDE](https://github.com/nekolife1984/AIDE)から派生しました。
GitHub Projectは不要で、4つのIssueラベルで進捗を管理します。
初期設定は trail スキルの初期化手順が案内します。
`AGENTS.md`からIssue運用・品質・セキュリティの資料と、初期化・開発フローの入口スキルを参照できます。

## 既存リポジトリへ導入する

導入先リポジトリのルートで、スキルを追加します。インストール先を聞かれたらプロジェクトを選びます。

```sh
npx skills add nekolife1984/TRAIL --skill trail
```

エージェントの選択では、プロジェクトの `.agents/skills/` に配置する Codex や Cursor を少なくとも一つ選びます。Claude Code を使う場合は併せて選びます。Claude Code だけを選ぶと、`.claude/skills/` にのみコピーされることがあります。

追加後、リポジトリのルートで `SKILL.md` があることを確認します。確認コマンドが失敗した場合は、エージェントとインストール先を選び直してください。

```sh
test -f .agents/skills/trail/SKILL.md
```

配置を確認したら、AIエージェントに次のように依頼します。

```text
このリポジトリの .agents/skills/trail/SKILL.md を読み、trail の初期化手順を実行してください。
```

[trailスキル](.agents/skills/trail/SKILL.md)は、同梱の初期化手順とテンプレートから未作成の `AGENTS.md` を生成します。既存の案内に不足があれば追記案を示して確認を待ちます。共有 `.gitignore` の環境ファイル除外ルールも確認し、GitHubで不足している状態ラベルを初期化します。ラベルの初期化には[GitHub認証](#github認証とラベルの初期化)が必要です。

### 旧スキルから入れ替える

`trail-workflow` と `trail-init` を導入済みのリポジトリに `trail` を追加すると、新旧のスキルが並存します。
削除前に `AGENTS.md` などが旧スキルのパスを参照していないか確認し、必要に応じて参照先を更新してください。
旧フォルダ `.agents/skills/trail-workflow/` と `.agents/skills/trail-init/` の内容を確認してから、手動で削除してください。

## GitHub認証とラベルの初期化

GitとGitHub CLI（`gh`）、対象リポジトリのIssueやラベルを操作できるGitHubアカウントを用意します。
GitHub.comでは `github.com` を、GitHub Enterpriseでは組織のホスト名を使います。
Enterpriseの場合は以下の例を参考に `GH_HOST` を設定し、すべての `gh` コマンドで維持してください。
`origin` と認証先のホストが一致することを確認します。

```sh
export GH_HOST=github.example.com
gh auth login --web --hostname "$GH_HOST"
gh auth status --hostname "$GH_HOST"
```

既存ラベルの色や説明を保持し、不足している状態ラベルを作成します。
開始後の運用は[Issueの状態ラベル](.agents/skills/trail/docs/03-labels.md)を参照してください。

## 代替手段として trail-install を使う

Node.js 18以降とPython 3.11以降が必要です。
コピー対象は[導入マニフェスト](scripts/trail_install_manifest.json)に限定します。
`AGENTS.md` 本体の代わりに案内テンプレートを配布します。
まずdry-runで、追加・同一・移動・競合と旧配置の削除対象を確認します。
dry-runでは書き込みを行いません。
旧配置の `.agents/docs/trail/`、`.agents/templates/trail/`、およびそれ以前の `.agents/docs/` 直下の運用文書を移行できます。旧配置と新配置に同じ文書やテンプレートがある場合、旧ファイルは改行コードを正規化した内容が既知の旧配布版と一致するときだけ削除対象になります。編集済みのファイルや照合できる配布版がないファイルは保持し、dry-runでも統合先とともに競合として表示します。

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

競合があれば、全件を表示して書き込みを停止します。競合ファイルを手動で統合してから再実行してください。
旧配置の競合は、必要な記載を新配置に手動で統合し、旧ファイルを退避してください。統合後の新配置が配布内容と異なる場合、再実行時には新配置のファイルが競合として表示されることがあります。
導入・移行後は上記の手順で trail の初期化手順を実行します。旧配置を参照する `AGENTS.md` があれば、既存記載を保つリンクの更新案を確認します。

既存の `.gitignore` がある場合は、リポジトリルートの `.gitignore` で `.env`、`.env.local`、`.env.production`、`.env.development`、`.env.test.local` が無視され、`.env.example` が無視されていないことをGitで確認します。`!*.staging` などの否定パターンからも候補を生成し、後続ルールを含めて `.env.*` が再び追跡可能になるか確認します。
不足時は `.env`、`.env.*`、`!.env.example` の追記案を表示します。
`--apply` を対話端末（TTY）で実行し、`y` または `yes` と回答すると追記します。
既存内容と権限を保持します。
拒否・入力終了・非対話実行では書き込まず停止します。
追記後の確認が失敗した場合は、追記と作成した導入ファイルをロールバックします。
必要なルールが既に効いている場合、確認や追記は不要です。

`.gitignore` がなければ、`--apply` で配布内容から新規作成します。
同一ファイルはそのまま保持されるため、導入コマンドは再実行できます。

## GitHubテンプレートから新規作成する

GitHubで **Use this template** を選んでリポジトリを作成し、対象ホストからcloneします。

```sh
git clone https://<HOST>/<OWNER>/<REPOSITORY>.git
cd <REPOSITORY>
```

clone後は上記の認証を確認し、AIエージェントに trail の初期化手順の実行を依頼します。

## 詳細

- [開発ルール目次](.agents/skills/trail/docs/00_index.md)
- [Issueの状態ラベル](.agents/skills/trail/docs/03-labels.md)
- [開発フローの実行順序と参照先](.agents/skills/trail/SKILL.md)
- [初期化の手順](.agents/skills/trail/references/init.md)
- [既存リポジトリ向け導入スクリプト](scripts/trail_install.py)
- [MITライセンス](LICENSE)
