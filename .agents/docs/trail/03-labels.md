# Issueの状態ラベル

## ラベル定義

| ラベル | 色（16進数） | 説明 |
|---|---|---|
| `status:backlog` | `BFDADC` | 起票済みで着手待ち |
| `status:ready` | `0E8A16` | 着手許可と依存解決を確認済み |
| `status:in-progress` | `1D76DB` | 実装・検証または修正中 |
| `status:in-review` | `FBCA04` | PRのレビュー・確認中 |

開いているIssueに付ける状態ラベルは同時に1つだけとする。
完了（Done）はIssueのクローズで表し、状態ラベルは付けない。
リポジトリに状態ラベルが不足している場合は[trail-initスキル](../../skills/trail-init/SKILL.md)で作成する。

## 付け替え

起票時は `status:backlog` を付ける。
着手許可と依存解決を確認したら `status:ready` にし、作業開始時は `status:in-progress` にする。
PR作成後は `status:in-review` にする。
修正に戻るときは `status:in-progress` にし、再確認時に `status:in-review` に戻す。

変更の直前に現在のラベルを読み戻し、同じ操作で旧ラベルを外して新しいラベルを付ける。
次の例は、着手時に `status:ready` から付け替える手順。
実際のIssue番号と現在のラベルに置き換える。

```sh
gh issue view "$issue" --repo "$repository" --json state,labels
gh issue edit "$issue" --repo "$repository" --remove-label status:ready --add-label status:in-progress
gh issue view "$issue" --repo "$repository" --json state,labels
```

読み戻しで目的の状態ラベル1つと、既存の他のラベルが保たれていることを確認する。
マージ後は残っている状態ラベルを外してIssueを閉じる。
状態ラベルは `gh issue edit --remove-label` で外し、開いていれば `gh issue close --reason completed` で閉じる。
PRのマージで既に閉じられた場合も、残っている状態ラベルを外す。
Issueが `CLOSED` で状態ラベルがないことを読み戻す。
完了の確認順序は[開発フロー](04-workflow.md#完了時の記録)を参照。

## 再オープン

Issueを再オープンしたら、Issue本文・最新コメント・関連PRを確認し、現在の段階に対応する状態ラベルを1つ付ける。着手待ちは `status:backlog`、着手許可と依存解決を確認済みであれば `status:ready`、実装・検証・修正中なら `status:in-progress`、PR確認中なら `status:in-review` にする。余分な状態ラベルが残っていれば同じ操作で外し、Issueが `OPEN` で目的の状態ラベルが1つ付いていることを読み戻す。

## 一覧

対象リポジトリの作業ツリーでは、ラベルを指定して開いているIssueを絞り込める。
別の場所から実行するときは `--repo HOST/OWNER/REPO` で対象を指定する。

```sh
gh issue list --label status:backlog
gh issue list --label status:ready
gh issue list --label status:in-progress
gh issue list --label status:in-review
```

クローズ済みのIssueは `gh issue list --state closed` で確認する。

## 付け忘れの確認

1. 状態別一覧でIssueが見つからないときは、Issue番号で `gh issue view "$issue" --repo "$repository" --json state,labels` を実行する。
2. 開いているIssueのラベルが欠けている、または複数付いている場合は、Issue本文・最新コメント・関連PRから実際の段階を確認する。
3. 段階が分かれば該当ラベルを付け、余分な状態ラベルを外す。閉じたIssueでは状態ラベルをすべて外す。
4. 読み戻しでIssueの状態とラベルを確認する。段階が曖昧なら変更を止め、担当者に確認する。
