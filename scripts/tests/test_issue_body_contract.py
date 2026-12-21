import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class IssueBodyContractTests(unittest.TestCase):
    def test_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/02-issues.md').read_text(encoding='utf-8')
        for phrase in (
            '確認した現状の事実と困りごと', '推測と事実を分ける',
            '手段ではなく実現したい状態', '触る範囲と触らない範囲、影響範囲',
            '検証可能な条件に確認方法を添える',
            '非対象・依存／参考：該当する内容がなければ「なし」と明記する',
            '薄い例', '良い例', '関連コード・既存Issue・制約など対象の現状を確認',
            '依頼文の転記で済ませない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_issue_body_headings(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/02-issues.md').read_text(encoding='utf-8')
        lines = text.splitlines()
        for heading in ('背景', '目的', '対応', '完了条件'):
            with self.subTest(heading=heading):
                self.assertGreaterEqual(lines.count(f'## {heading}'), 3)
        for heading in ('非対象', '依存・参考'):
            with self.subTest(heading=heading):
                self.assertIn(f'## {heading}', lines)

    def test_workflow_requires_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/trail-workflow/SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '背景・目的・対応・完了条件・非対象・依存／参考の6節',
            '起票前に現状を確認する', '依頼文の転記で済ませない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
