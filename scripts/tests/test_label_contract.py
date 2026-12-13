import re
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check_markdown_links import validate_repository, validate_text


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / ".agents/skills/trail-workflow/docs"
LABELS = ("status:backlog", "status:ready", "status:in-progress", "status:in-review")


class LabelContractTests(unittest.TestCase):
    def test_four_status_labels_have_colors_descriptions_and_list_commands(self):
        text = (DOCS / "03-labels.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| `(status:[\w-]+)` \| `([0-9A-F]{6})` \| (.+) \|$", text, re.M)
        self.assertEqual(tuple(label for label, _, _ in rows), LABELS)
        for label in LABELS:
            self.assertIn(f"gh issue list --label {label}", text)
        self.assertIn("状態ラベルは同時に1つだけ", text)
        self.assertIn("旧ラベルを外して新しいラベルを付ける", text)
        self.assertIn("完了（Done）はIssueのクローズで表し、状態ラベルは付けない", text)
        self.assertIn("既に閉じられた場合も、残っている状態ラベルを外す", text)

    def test_init_pins_the_host_and_only_creates_missing_labels(self):
        text = (ROOT / ".agents/skills/trail-init/SKILL.md").read_text(encoding="utf-8")
        for phrase in (
            'gh auth status --hostname "$GH_HOST"',
            'gh repo view "$repository"',
            "指定ホストの認証に失敗しても別ホストへフォールバックしない",
            "一覧は最終ページまで取得する",
            "不足分のみ",
            "色や説明も含めて保持する",
            "`--force` は使わない",
        ):
            self.assertIn(phrase, text)

    def test_root_and_installed_agents_link_to_label_guidance(self):
        for path in ("AGENTS.md", ".agents/skills/trail-init/AGENTS.md.template"):
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertIn(".agents/skills/trail-workflow/docs/03-labels.md", text)
                self.assertIn(".agents/skills/trail-init/SKILL.md", text)

    def test_copying_only_the_two_skills_keeps_the_guidance_reachable(self):
        skills_dir = Path(".agents/skills")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp)
            for name in ("trail-init", "trail-workflow"):
                shutil.copytree(ROOT / skills_dir / name, target / skills_dir / name)

            docs = target / skills_dir / "trail-workflow/docs"
            self.assertEqual(len(list(docs.glob("*.md"))), 9)
            template = target / skills_dir / "trail-init/AGENTS.md.template"
            self.assertIn(
                "](AGENTS.md.template)",
                template.with_name("SKILL.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                validate_text(target, target / "AGENTS.md", template.read_text(encoding="utf-8")),
                [],
            )
            self.assertEqual(validate_repository(target), ([], 11))
