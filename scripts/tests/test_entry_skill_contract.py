import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENTRY = ROOT / '.agents/skills/trail/SKILL.md'


class EntrySkillContractTests(unittest.TestCase):
    def setUp(self):
        self.text = ENTRY.read_text(encoding='utf-8')
        startup = self.text.split('## 開始時の確認', 1)[1].split('## 工程と参照先', 1)[0]
        self.startup = startup.split('\n4. ', 1)[1]

    def test_description_covers_init_and_daily_work(self):
        self.assertIn('name: trail', self.text)
        description = next(
            line for line in self.text.splitlines() if line.startswith('description:')
        )
        for phrase in ('初期化・照合', 'Issueの起票・対応', 'PRレビュー'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, description)

    def test_init_read_conditions_are_consistent_across_entry_sections(self):
        role = self.text.split('## 役割・使用条件', 1)[1].split('## 開始時の確認', 1)[0]
        row = next(line for line in self.text.splitlines() if line.startswith('| 初期化 |'))
        for section in (role, self.startup, row):
            with self.subTest(section=section.splitlines()[0]):
                self.assertIn('初期化・照合を明示的に依頼された場合', section)
                self.assertIn('承諾を得', section)
                self.assertIn('初期化手順を読まない', section)
        for section in (role, row):
            self.assertIn('未設定や途中停止による不足', section)
            self.assertIn('設定済みの日常作業では初期化手順を読まない', section)
        for section in (self.startup, row):
            self.assertIn('[初期化手順](references/init.md)', section)

    def test_startup_checks_four_requirements_before_reading_init(self):
        checks = [line.strip() for line in self.startup.splitlines() if line.startswith('   - ')]
        expected = (
            ('状態ラベル', 'docs/03-labels.md#ラベル定義', '4つの名前'),
            ('配置', '.agents/skills/trail/', 'SKILL.md', 'references/init.md',
             'docs/00_index.md', 'AGENTS.md.template'),
            ('ルートの `AGENTS.md` があり', '.agents/skills/trail/docs/00_index.md',
             '.agents/skills/trail/SKILL.md', 'リンクが両方ある'),
            ('git check-ignore', '共有 `.gitignore`', '`.env`', '`.env.local`',
             '`.env.*` を除外', '`.env.example` は追跡可能'),
        )
        self.assertEqual(len(checks), len(expected))
        for check, phrases in zip(checks, expected):
            for phrase in phrases:
                with self.subTest(phrase=phrase):
                    self.assertIn(phrase, check)

    def test_daily_work_requires_consent_for_new_gaps_only(self):
        for phrase in (
            '不足がなければ設定済みの日常作業として、初期化手順を読まない',
            '`.trail/init-declined.md` に記録された不足項目は再提案しない',
            '記録が読めない、または形式を判別できない場合は、不足の提示時にその旨を伝え、推測で上書きしない',
            '日常作業の依頼そのものは初期化の承諾として扱わない',
            '断った旨と記録先 `.trail/init-declined.md` を示し、確認を得てから日付と不足項目を記録する',
            '不足を残したまま日常作業へ進む',
            '依頼された作業自体が成立しない場合は、その作業を止めて理由を伝える',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.startup)
        prompt = '記録にない新しい不足項目がある場合は、その項目だけを提示し、初期化手順へ進むか確認する'
        consent = '承諾を得た場合だけ初期化手順を読んで不足分から再開する'
        self.assertLess(self.startup.index(prompt), self.startup.index(consent))
        self.assertIn('references/init.md#初期化を断った場合の記録', self.startup)

    def test_init_resumes_only_gaps_and_updates_declined_record(self):
        text = (ENTRY.parent / 'references/init.md').read_text(encoding='utf-8')
        self.assertIn('既存のラベルと記載を保持して不足分だけを対象にする', text)
        record = text.split('## 初期化を断った場合の記録', 1)[1]
        for phrase in (
            '.trail/init-declined.md',
            '# 初期化を断った項目',
            '## YYYY-MM-DD',
            '不足項目を1件ずつ箇条書き',
            '日付にかかわらず同じ不足項目を照合する',
            '確認を得られなければ記録しない',
            '新しい不足項目だけを追記する',
            '解消した不足項目と空になった日付見出しを取り除き、残る不足項目は保持する',
            'すべて解消済み',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, record)

    def test_init_only_request_skips_boundary_confirmation(self):
        self.assertIn(
            '初期化のみの依頼では、終了境界は初期化の完了に定まるため、この確認は不要',
            self.text,
        )
