import contextlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import trail_install


class GitignoreConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True)
        self.ignore = self.root / ".gitignore"
        self.ignore.write_bytes(b"custom/\n")

    def run_cli(self, mode="--apply", answer="yes", tty=True):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            with mock.patch("sys.stdin.isatty", return_value=tty), mock.patch("builtins.input", return_value=answer) as prompt:
                code = trail_install.main([str(self.root), mode])
        return code, output.getvalue(), prompt.call_count

    def assert_unchanged(self, original):
        self.assertEqual(self.ignore.read_bytes(), original)
        self.assertFalse((self.root / ".agents").exists())

    def test_trail_init_requires_shared_env_coverage_without_other_exceptions(self):
        skill = trail_install.REPO_ROOT / ".agents/skills/trail-init/SKILL.md"
        section = skill.read_text(encoding="utf-8").split("## 共有 .gitignore の確認\n", 1)[1]
        requirements = section.split("不足があれば", 1)[0]
        self.assertIn("共有 `.gitignore` に `.env.*` 全体をカバーする除外ルール", requirements)
        self.assertIn("`.env.example` 以外を再び追跡可能にする有効な例外", requirements)
        self.assertIn("`!.env.development`", requirements)

    def test_confirm_preserves_bytes_mode_and_ignores_environment_files(self):
        for original in (b"custom/", b"custom/\n", b"custom/\r\n", b"", b"# non-UTF-8: \xff\n"):
            with self.subTest(original=original):
                self.ignore.write_bytes(original)
                self.ignore.chmod(0o640)
                code, output, prompts = self.run_cli()
                self.assertEqual(code, 0, output)
                self.assertEqual(prompts, 1)
                self.assertTrue(self.ignore.read_bytes().startswith(original))
                self.assertEqual(self.ignore.stat().st_mode & 0o777, 0o640)
                self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))
                if b"\r\n" in original:
                    self.assertNotIn(b"\n", self.ignore.read_bytes().replace(b"\r\n", b""))

    def test_decline_and_noninteractive_do_not_write_any_files(self):
        for answer, tty in (("no", True), ("", True), ("yes", False)):
            with self.subTest(answer=answer, tty=tty):
                original = self.ignore.read_bytes()
                code, output, prompts = self.run_cli(answer=answer, tty=tty)
                self.assertNotEqual(code, 0, output)
                self.assertEqual(prompts, int(tty))
                self.assert_unchanged(original)

    def test_eof_does_not_write(self):
        original = self.ignore.read_bytes()
        with mock.patch("sys.stdin.isatty", return_value=True), mock.patch("builtins.input", side_effect=EOFError):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(trail_install.main([str(self.root), "--apply"]), 1)
        self.assert_unchanged(original)

    def test_dry_run_displays_append_without_prompt_or_writes(self):
        original = self.ignore.read_bytes()
        code, output, prompts = self.run_cli(mode="--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("追記案", output)
        self.assertEqual(prompts, 0)
        self.assert_unchanged(original)

    def test_equivalent_ignore_rules_skip_confirmation_and_append(self):
        for original in (b".env\n.env.*\n!.env.example\n", b".env*\n!/.env.example\n", b"/.env\n/.env.*\n!/.env.example\n"):
            with self.subTest(original=original):
                self.ignore.write_bytes(original)
                code, output, prompts = self.run_cli(tty=False)
                self.assertEqual(code, 0, output)
                self.assertEqual(prompts, 0)
                self.assertEqual(self.ignore.read_bytes(), original)

    def test_global_excludes_do_not_satisfy_shared_rules(self):
        global_excludes = self.root / "global-excludes"
        global_excludes.write_bytes(b".env\n.env.*\n!.env.example\n")
        subprocess.run(
            ["git", "-C", str(self.root), "config", "--local", "core.excludesFile", str(global_excludes)],
            check=True,
        )
        self.assert_missing_shared_rules()

    def test_info_exclude_does_not_satisfy_shared_rules(self):
        (self.root / ".git" / "info" / "exclude").write_bytes(
            b".env\n.env.*\n!.env.example\n"
        )
        self.assert_missing_shared_rules()

    def test_env_and_env_local_alone_do_not_cover_other_variants(self):
        self.ignore.write_bytes(b".env\n.env.local\n")
        self.assert_missing_shared_rules()

    def test_fixed_environment_names_do_not_cover_all_variants(self):
        self.ignore.write_bytes(b".env\n.env.local\n.env.production\n.env.test.local\n")
        self.assert_missing_shared_rules()

    def assert_missing_shared_rules(self):
        original = self.ignore.read_bytes()
        self.assertFalse(trail_install.env_ignore_rules_are_effective(self.root))
        code, output, prompts = self.run_cli(mode="--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("追記案", output)
        self.assertEqual(prompts, 0)
        self.assert_unchanged(original)

    def test_negation_is_overridden_by_confirmed_append(self):
        self.ignore.write_bytes(b".env*\n!.env.local\n")
        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))

    def test_wildcard_exceptions_can_unignore_environment_variants(self):
        for exception in (b"!.env.dev*", b"![.]env.development"):
            with self.subTest(exception=exception):
                self.ignore.write_bytes(b".env\n.env.*\n!.env.example\n" + exception + b"\n")
                self.assert_missing_shared_rules()

    def test_extension_wildcard_unignores_an_environment_variant(self):
        original = b".env\n.env.*\n!.env.example\n!*.staging\n"
        self.ignore.write_bytes(original)
        self.assert_missing_shared_rules()

        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)
        self.assertTrue(self.ignore.read_bytes().startswith(original))
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))

    def test_path_qualified_extension_wildcard_unignores_an_environment_variant(self):
        self.ignore.write_bytes(b".env\n.env.*\n!.env.example\n!packages/**/*.staging\n")
        self.assert_missing_shared_rules()

    def test_apply_overrides_exception_for_another_environment_variant(self):
        original = b".env\n.env.*\n!.env.example\n!.env.development\n"
        self.ignore.write_bytes(original)
        self.assert_missing_shared_rules()

        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)
        self.assertTrue(self.ignore.read_bytes().startswith(original))

        for name, expected in ((".env.development", 0), (".env.example", 1)):
            (self.root / name).touch()
            result = subprocess.run(
                ["git", "-C", str(self.root), "check-ignore", "--quiet", "--", name],
                check=False,
            )
            self.assertEqual(result.returncode, expected, name)

    def test_apply_overrides_path_qualified_environment_exception(self):
        original = b".env\n.env.*\n!.env.example\n!packages/api/.env.development\n"
        self.ignore.write_bytes(original)
        secret = self.root / "packages/api/.env.development"
        secret.parent.mkdir(parents=True)
        secret.touch()
        self.assert_missing_shared_rules()

        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)
        self.assertTrue(self.ignore.read_bytes().startswith(original))
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))
        (self.root / ".env.example").touch()
        for path, expected in ((secret.relative_to(self.root), 0), (".env.example", 1)):
            result = subprocess.run(
                ["git", "-C", str(self.root), "check-ignore", "--quiet", "--", str(path)],
                check=False,
            )
            self.assertEqual(result.returncode, expected, path)

    def test_root_only_reexclusion_leaves_unqualified_exception_in_subdirectories(self):
        original = b".env\n.env.*\n!.env.example\n!.env.development\n/.env.development\n"
        self.ignore.write_bytes(original)
        self.assert_missing_shared_rules()

        code, output, prompts = self.run_cli(tty=False)
        self.assertNotEqual(code, 0, output)
        self.assertEqual(prompts, 0)
        self.assert_unchanged(original)

        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)

        for name, expected in (("packages/api/.env.development", 0), (".env.example", 1)):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            result = subprocess.run(
                ["git", "-C", str(self.root), "check-ignore", "--quiet", "--", name],
                check=False,
            )
            self.assertEqual(result.returncode, expected, name)

    def test_double_star_exception_survives_reexclusion_at_shallower_depths(self):
        self.ignore.write_bytes(
            b".env\n.env.*\n!.env.example\n"
            b"!packages/**/.env.development\n"
            b"packages/.env.development\npackages/*/.env.development\n"
        )
        self.assert_missing_shared_rules()

    def test_unrelated_wildcard_exception_skips_append(self):
        self.assert_noninteractive_apply_preserves_gitignore(
            b".env\n.env.*\n!.env.example\n!docs/report*.md\n"
        )

    def test_later_rule_reexcludes_extension_wildcard_exception(self):
        self.assert_noninteractive_apply_preserves_gitignore(
            b".env\n.env.*\n!.env.example\n!*.staging\n.env.*.staging\n.env.staging\n"
        )

    def test_later_rule_reexcludes_environment_exception(self):
        for path in (b".env.development", b"packages/api/.env.development"):
            with self.subTest(path=path):
                self.assert_noninteractive_apply_preserves_gitignore(
                    b".env\n.env.*\n!.env.example\n!" + path + b"\n" + path + b"\n"
                )

    def assert_noninteractive_apply_preserves_gitignore(self, original):
        self.ignore.write_bytes(original)
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))
        code, output, prompts = self.run_cli(tty=False)
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 0)
        self.assertEqual(self.ignore.read_bytes(), original)

    def test_catch_all_ignore_gets_example_exception(self):
        self.ignore.write_bytes(b".env*\n")
        code, output, prompts = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 1)
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))

    def test_changed_during_confirmation_stops_without_overwriting(self):
        def change(_):
            self.ignore.write_bytes(b"user change\n")
            return "yes"
        with mock.patch("sys.stdin.isatty", return_value=True), mock.patch("builtins.input", side_effect=change):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(trail_install.main([str(self.root), "--apply"]), 0)
        self.assert_unchanged(b"user change\n")

    def test_symlink_created_during_confirmation_is_not_followed(self):
        outside = self.root / "outside"
        outside.write_bytes(b"keep\n")
        def change(_):
            self.ignore.unlink()
            self.ignore.symlink_to(outside)
            return "yes"
        with mock.patch("sys.stdin.isatty", return_value=True), mock.patch("builtins.input", side_effect=change):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(trail_install.main([str(self.root), "--apply"]), 0)
        self.assertEqual(outside.read_bytes(), b"keep\n")
        self.assertFalse((self.root / ".agents").exists())

    def test_windows_reparse_point_stops_before_open(self):
        original = self.ignore.read_bytes()
        info = self.ignore.lstat()
        reparse = SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
        with mock.patch.object(trail_install, "_is_windows", return_value=True), \
                mock.patch.object(Path, "lstat", return_value=reparse), \
                mock.patch.object(trail_install.os, "open") as open_mock:
            with self.assertRaises(trail_install.InstallError):
                trail_install.open_gitignore(self.ignore, os.O_RDWR | os.O_APPEND)
        open_mock.assert_not_called()
        self.assert_unchanged(original)

    def test_windows_without_nofollow_appends(self):
        original = self.ignore.read_bytes()
        with mock.patch.object(trail_install, "_is_windows", return_value=True), mock.patch.object(trail_install.os, "O_NOFOLLOW", create=True):
            del trail_install.os.O_NOFOLLOW
            code, output, _ = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertTrue(self.ignore.read_bytes().startswith(original))

    def test_windows_without_nofollow_restores_after_unexpected_error(self):
        original = self.ignore.read_bytes()
        real_check = trail_install.env_ignore_rules_are_effective
        calls = 0
        def fail_after_append(root):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise ValueError("unexpected failure")
            return real_check(root)
        with mock.patch.object(trail_install, "_is_windows", return_value=True), mock.patch.object(trail_install.os, "O_NOFOLLOW", create=True), mock.patch.object(trail_install, "env_ignore_rules_are_effective", side_effect=fail_after_append):
            del trail_install.os.O_NOFOLLOW
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assert_unchanged(original)

    def test_posix_without_nofollow_fails_closed(self):
        original = self.ignore.read_bytes()
        with mock.patch.object(trail_install, "_is_windows", return_value=False), mock.patch.object(trail_install.os, "O_NOFOLLOW", create=True):
            del trail_install.os.O_NOFOLLOW
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assert_unchanged(original)

    def test_unexpected_failure_and_rollback_failure_are_reported(self):
        original = self.ignore.read_bytes()
        real_check = trail_install.env_ignore_rules_are_effective
        calls = 0
        def fail_after_append(root):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise ValueError("unexpected failure")
            return real_check(root)
        with mock.patch.object(trail_install, "env_ignore_rules_are_effective", side_effect=fail_after_append):
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assert_unchanged(original)

        with mock.patch.object(trail_install, "env_ignore_rules_are_effective", side_effect=fail_after_append), mock.patch.object(trail_install, "open_gitignore", side_effect=[trail_install.open_gitignore(self.ignore, os.O_RDWR | os.O_APPEND), ValueError("rollback failure")]):
            calls = 0
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assertIn("manual recovery required", output)
        self.assertIn("restore .gitignore", output)

    def test_missing_gitignore_keeps_noninteractive_creation(self):
        self.ignore.unlink()
        code, output, prompts = self.run_cli(tty=False)
        self.assertEqual(code, 0, output)
        self.assertEqual(prompts, 0)
        self.assertTrue(trail_install.env_ignore_rules_are_effective(self.root))

    def test_git_failure_stops_without_writes(self):
        original = self.ignore.read_bytes()
        with mock.patch.object(trail_install.subprocess, "run", side_effect=FileNotFoundError):
            code, _, prompts = self.run_cli()
        self.assertNotEqual(code, 0)
        self.assertEqual(prompts, 0)
        self.assert_unchanged(original)

    def test_content_changed_before_append_rolls_back_installed_files(self):
        real_install = trail_install.install
        def change_before_install(root, additions, migrations, cleanup, append, skill_updates):
            self.ignore.write_bytes(b"new user rule\n")
            return real_install(root, additions, migrations, cleanup, append, skill_updates)
        with mock.patch.object(trail_install, "install", side_effect=change_before_install):
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assert_unchanged(b"new user rule\n")

    def test_failure_after_append_restores_original(self):
        original = self.ignore.read_bytes()
        real_check = trail_install.env_ignore_rules_are_effective
        calls = 0
        def fail_after_append(root):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise trail_install.InstallError("fixture failure after append")
            return real_check(root)
        with mock.patch.object(trail_install, "env_ignore_rules_are_effective", side_effect=fail_after_append):
            code, output, _ = self.run_cli()
        self.assertNotEqual(code, 0, output)
        self.assert_unchanged(original)


if __name__ == "__main__":
    unittest.main()
