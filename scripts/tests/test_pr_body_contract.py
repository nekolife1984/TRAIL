import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class PrBodyContractTests(unittest.TestCase):
    def setUp(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/04-workflow.md').read_text(encoding='utf-8')
        self.section = text.split('## PR本文\n', 1)[1].split('## レビュー指摘\n', 1)[0]

    def test_pr_body_guidance(self):
        guidance = self.section.split('```', 2)[2].split('**薄い例', 1)[0]
        for phrase in (
            '「改善しました」「確認しました」だけで終わらせず、対象・結果・根拠を示す',
            'Issue本文を複製せず', 'PR単体', '最小限', 'Issue番号で参照',
            'ファイル一覧', 'コミットメッセージの転記で済ませない',
            '何がどう変わるか', 'なぜ', 'レビューできる粒度', '意味のまとまり',
            '実際の結果', 'CI状態', '完了条件との対応',
            '未実施・失敗', '成功扱いにせず', '理由と残作業',
            'Closes #',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guidance)
        risk_guidance = guidance.split('- リスク・残課題：', 1)[1].split('\n- ', 1)[0]
        for phrase in ('影響範囲', '未検証事項', '残作業', '「なし」'):
            with self.subTest(section='リスク・残課題', phrase=phrase):
                self.assertIn(phrase, risk_guidance)
        for phrase in (
            '完了条件全文は複製せず', '独立レビュー結果',
            'PR本文に代用・転記せず', 'Issueへ記録',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.section)

    def test_pr_body_template_and_examples(self):
        template, thin, good = (
            block.split('\n```', 1)[0]
            for block in self.section.split('```markdown\n')[1:]
        )
        excerpts = (
            (template, ('背景', '目的', '変更内容', '検証', 'リスク・残課題', '関連Issue')),
            (thin, ('変更内容', '検証', 'リスク・残課題')),
            (good, ('変更内容', '検証', 'リスク・残課題')),
        )
        for excerpt, headings in excerpts:
            lines = excerpt.splitlines()
            for heading in headings:
                with self.subTest(heading=heading):
                    self.assertIn(f'## {heading}', lines)
        for phrase in ('実行したコマンドまたは操作', '— <実際の結果>', 'CI：', 'Closes #<番号>'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, template)
        self.assertIn('薄い例', self.section)
        self.assertIn('良い例', self.section)
        for name, excerpt, phrases in (
            ('薄い例', thin, (
                'settings.py を変更。', '修正: 設定値の保存を改善。',
                '確認済み。', 'CI：未実行', '- なし',
            )),
            ('良い例', good, (
                '保存ボタンで設定値を既存の設定ファイルに書き込み、再表示時に読み込む。',
                '画面を開き直すと値が既定値に戻る問題を解消する。',
                '`設定値を変更して保存し、画面を開き直す` — 保存した値が表示された',
                'Issue #12の再表示の完了条件', 'CI：未実行（PR作成後に実行予定）',
                '影響範囲は設定画面の初期表示と保存操作。',
                '未検証事項は設定ファイルへの書き込み権限がない場合の動作。',
                '別途Issue #13で確認する。',
            )),
        ):
            for phrase in phrases:
                with self.subTest(example=name, phrase=phrase):
                    self.assertIn(phrase, excerpt)

    def test_workflow_requires_pr_body_guidance(self):
        text = (ROOT / '.agents/skills/trail-workflow/SKILL.md').read_text(encoding='utf-8')
        row = next(line for line in text.splitlines() if line.startswith('| PR作成・更新 |'))
        for phrase in (
            '背景・目的・変更内容・検証・リスク／残課題・関連Issueの6節',
            'ファイル一覧', 'コミットメッセージの転記で済ませず', '結果と根拠',
            'docs/04-workflow.md#pr本文', 'Issue参照', '検証結果',
            'レビュー記録', '取得可能な変更', 'status:in-review', 'ここで止め',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, row)
