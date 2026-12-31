import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENTRY = ROOT / '.agents/skills/trail/SKILL.md'


class EntrySkillContractTests(unittest.TestCase):
    def setUp(self):
        self.text = ENTRY.read_text(encoding='utf-8')
        self.init = (ENTRY.parent / 'references/init.md').read_text(encoding='utf-8')
        startup_section = self.text.split('## 開始時の確認', 1)[1].split('## 工程と参照先', 1)[0]
        parts = re.split(r'(?m)^[ \t]*([0-9]+)\.[ \t]+', startup_section)
        self.startup_items = dict(zip(parts[1::2], parts[2::2]))
        self.startup = self.startup_items['4']

    def test_description_covers_init_and_daily_work(self):
        frontmatter = self.text.split('---', 2)[1].splitlines()
        self.assertIn('name: trail', frontmatter)
        description = next(
            line for line in frontmatter if line.startswith('description:')
        )
        for phrase in ('初期化・照合', 'Issueの起票・対応', '実装', 'PRレビュー', '作業の再開・中断'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, description)

    def test_init_read_conditions_are_consistent_across_entry_sections(self):
        role = self.text.split('## 役割・使用条件', 1)[1].split('## 開始時の確認', 1)[0]
        for condition in (
            '初期化・照合を明示的に依頼された場合は初期化手順を読む。',
            '未設定や途中停止による不足を検出した場合は、開始時の確認で承諾を得てから初期化手順を読む。',
            '設定済みの日常作業では初期化手順を読まない。',
        ):
            with self.subTest(condition=condition):
                self.assertIn(condition, role.splitlines())

        startup_lines = [line.strip() for line in self.startup.splitlines()]
        for condition in (
            '初期化・照合を明示的に依頼された場合は、対象リポジトリを確認して[初期化手順](references/init.md)を読んで進む。',
            '不足がなければ設定済みの日常作業として、初期化手順を読まない。',
            '承諾を得た場合だけ初期化手順を読んで不足分から再開する。',
        ):
            with self.subTest(condition=condition):
                self.assertIn(condition, startup_lines)

        workflow = self.text.split('## 工程と参照先', 1)[1].split('## 停止条件・注意点', 1)[0]
        row = next(line for line in workflow.splitlines() if line.startswith('| 初期化 |'))
        _, _, reference, condition, _ = row.split('|')
        self.assertIn('[初期化手順](references/init.md)', reference)
        self.assertEqual(
            condition.strip(),
            '初期化・照合を明示的に依頼された場合、または未設定や途中停止による不足を検出して承諾を得た場合だけ読み、'
            '設定済みの日常作業では初期化手順を読まない。',
        )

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
        consent = '承諾を得た場合だけ初期化手順を読んで不足分から再開する。'
        self.assertLess(self.startup.index(prompt), self.startup.index(consent))
        self.assertIn('references/init.md#初期化を断った場合の記録', self.startup)

    def test_daily_resume_limits_proposals_and_changes_to_approved_gaps(self):
        scope = self.init.split('## 処理対象の確認', 1)[1].split('## 実行前の配置確認', 1)[0]
        for section in (self.startup, scope):
            with self.subTest(section=section):
                self.assertIn('日常作業からの再開時は、承諾を得た不足項目だけを処理対象とし、', section)
                self.assertIn('辞退済みの項目を提案・変更から除外する', section)
                self.assertIn('明示依頼の範囲に含まれることを確認できた場合だけ変更を提案・実施する', section)
        self.assertIn('承諾を得たラベル名、パス、リンク先、除外条件を初期化手順へ引き継ぐ', self.startup)
        self.assertIn('入口から引き継いだラベル名、パス、リンク先、除外条件を確認する', scope)
        self.assertIn('対象外の項目だけを扱う手順は省略する', scope)
        self.assertIn('処理対象の除外条件に不足があれば', self.init)

    def test_env_check_reports_tracked_paths_even_after_decline(self):
        env_check = self.startup.split('   - `git check-ignore', 1)[1].split('不足がなければ', 1)[0]
        env_init = self.init.split('## 共有 .gitignore の確認', 1)[1].split('## AGENTS.md案内', 1)[0]
        for section in (env_check, env_init):
            with self.subTest(section=section):
                self.assertIn("git ls-files -- ':(glob)**/.env' ':(glob)**/.env.*' ':(exclude,glob)**/.env.example'", section)
                self.assertIn('追跡されていないことを確認する', section)
                self.assertIn('追跡中の環境ファイルはパスごとに不足項目として報告する', section)
        for section in (self.startup, env_init):
            self.assertIn('辞退済みでも追跡中のパスは報告し、同じ項目の初期化は再提案しない', section)

    def test_init_resumes_only_gaps_and_updates_declined_record(self):
        self.assertIn('既存のラベルと記載を保持して不足分だけを対象にする', self.init)
        record = self.init.split('## 初期化を断った場合の記録', 1)[1]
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
            '初期化のみの依頼では、終了境界は初期化の完了に定まるため、この確認は不要。',
            self.startup_items['1'],
        )
