import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENTRY = ROOT / '.agents/skills/trail/SKILL.md'


class EntrySkillContractTests(unittest.TestCase):
    def test_description_covers_init_and_daily_work(self):
        text = ENTRY.read_text(encoding='utf-8')
        self.assertIn('name: trail', text)
        description = next(
            line for line in text.splitlines() if line.startswith('description:')
        )
        for phrase in ('初期化・照合', 'Issueの起票・対応', 'PRレビュー'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, description)

    def test_init_procedure_read_only_when_unconfigured_or_requested(self):
        text = ENTRY.read_text(encoding='utf-8')
        for phrase in (
            '状態ラベルが不足している未設定のとき、または初期化・照合を明示的に依頼されたときだけ',
            '[初期化手順](references/init.md)',
            '設定済みの日常作業では読まない',
            '設定済みの日常作業では初期化手順を読まない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_init_only_request_skips_boundary_confirmation(self):
        text = ENTRY.read_text(encoding='utf-8')
        self.assertIn(
            '初期化のみの依頼では、終了境界は初期化の完了に定まるため、この確認は不要',
            text,
        )
