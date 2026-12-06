from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import install
from catalog import START


SKILL = "---\nname: sample\ndescription: Test fixture\n---\n\n# Sample\n"
SOURCE_ROOT = Path(install.__file__).resolve().parent


class InstallCliTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_readme_check_fails_without_writing_and_update_preserves_prose(self):
        for name in ("install.sh", "install.py", "catalog.py", "skills.json", "README.md"):
            shutil.copy2(SOURCE_ROOT / name, self.root / name)
        readme = self.root / "README.md"
        correct = readme.read_text(encoding="utf-8")
        prefix, generated = correct.split(START + "\n", 1)
        _, rows = generated.split("\n", 1)
        stale = prefix + START + "\n| stale | stale | stale |\n" + rows
        self.assertNotEqual(stale, correct)
        readme.write_text(stale, encoding="utf-8")

        def invoke(flag):
            return subprocess.run([str(self.root / "install.sh"), flag],
                                  cwd=self.root, text=True, capture_output=True)

        failure = invoke("--check-readme")
        self.assertEqual(failure.returncode, 1)
        self.assertIn("--update-readme", failure.stderr)
        self.assertEqual(readme.read_text(encoding="utf-8"), stale)
        self.assertEqual(invoke("--update-readme").returncode, 0)
        self.assertEqual(readme.read_text(encoding="utf-8"), correct)
        self.assertEqual(invoke("--check-readme").returncode, 0)

    def test_each_target_writes_only_its_requested_output(self):
        for target in ("muse", "dot", "both", "claude"):
            with self.subTest(target=target):
                muse = self.root / target / "muse"
                dot = self.root / target / "dot.zip"
                claude = self.root / target / "claude"

                def staged(work, _catalog):
                    root = work / "skills"
                    skill = root / "sample"
                    skill.mkdir(parents=True)
                    (skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
                    return root

                info = {"skills": [{"name": "sample"}]}
                with (patch.object(sys, "argv", ["install.py", "--target", target]),
                      patch.dict(os.environ, {"SKILLS_DIR": str(muse), "DOT_SKILLS_ZIP": str(dot), "CLAUDE_SKILLS_DIR": str(claude)}),
                      patch.object(install, "load_catalog", return_value=info),
                      patch.object(install, "stage", side_effect=staged) as stage,
                      redirect_stdout(io.StringIO())):
                    install.main()
                    stage.assert_called_once()
                self.assertEqual((muse / "sample" / "SKILL.md").exists(), target in ("muse", "both"))
                self.assertEqual(dot.exists(), target in ("dot", "both"))
                self.assertEqual(claude.exists(), target == "claude")
                if claude.exists():
                    self.assertEqual(sorted(p.name for p in claude.iterdir()), ["sample.zip"])
                    with ZipFile(claude / "sample.zip") as archive:
                        self.assertEqual(archive.namelist(), ["sample/SKILL.md"])
                        self.assertEqual(archive.read("sample/SKILL.md").decode(), SKILL)
                if dot.exists():
                    with ZipFile(dot) as archive:
                        self.assertEqual(archive.namelist(), ["sample/SKILL.md"])

    def test_existing_dot_zip_refuses_before_acquiring_anything(self):
        dot = self.root / "dot.zip"
        dot.write_bytes(b"leave unchanged")
        with (patch.object(sys, "argv", ["install.py", "--target", "both"]),
              patch.dict(os.environ, {"SKILLS_DIR": str(self.root / "muse"), "DOT_SKILLS_ZIP": str(dot)}),
              patch.object(install, "stage") as stage, redirect_stderr(io.StringIO()),
              self.assertRaises(SystemExit) as exit_status):
            install.main()
        self.assertEqual(exit_status.exception.code, 2)
        stage.assert_not_called()
        self.assertEqual(dot.read_bytes(), b"leave unchanged")
        self.assertFalse((self.root / "muse").exists())

    def test_claude_zip_keeps_one_folder_with_its_resources(self):
        staged = self.root / "staged"
        for name in ("first", "second"):
            folder = staged / name
            (folder / "references").mkdir(parents=True)
            (folder / "SKILL.md").write_text(SKILL, encoding="utf-8")
            (folder / "references" / "example.md").write_text(name, encoding="utf-8")
            (folder / "LICENSE").write_text("fixture", encoding="utf-8")
        output = self.root / "export"
        install.export_claude(staged, output)
        self.assertEqual(sorted(p.name for p in output.iterdir()), ["first.zip", "second.zip"])
        for name in ("first", "second"):
            with ZipFile(output / f"{name}.zip") as archive:
                self.assertEqual(set(archive.namelist()), {
                    f"{name}/SKILL.md", f"{name}/LICENSE", f"{name}/references/example.md",
                })
                self.assertEqual(archive.read(f"{name}/references/example.md").decode(), name)

    def test_existing_claude_directory_refuses_before_acquiring_anything(self):
        output = self.root / "claude"
        output.mkdir()
        (output / "keep.zip").write_bytes(b"leave unchanged")
        with (patch.object(sys, "argv", ["install.py", "--target", "claude"]),
              patch.dict(os.environ, {"CLAUDE_SKILLS_DIR": str(output)}),
              patch.object(install, "stage") as stage, redirect_stderr(io.StringIO()),
              self.assertRaises(SystemExit) as exit_status):
            install.main()
        self.assertEqual(exit_status.exception.code, 2)
        stage.assert_not_called()
        self.assertEqual(list(output.iterdir()), [output / "keep.zip"])
        self.assertEqual((output / "keep.zip").read_bytes(), b"leave unchanged")

    def test_local_targets_keep_existing_and_support_override_and_backup(self):
        for target, folder, variable in (
            ("claude-code", ".claude", "CLAUDE_CODE_SKILLS_DIR"),
            ("gemini-cli", ".gemini", "GEMINI_CLI_SKILLS_DIR"),
        ):
            with self.subTest(target=target):
                self.check_local_target(target, folder, variable)

    def check_local_target(self, target, folder, variable):
        home = self.root / target / "home"
        dest = home / folder / "skills"
        muse = self.root / "muse"
        claude_web = self.root / "web"
        dot = self.root / "dot.zip"
        env = {"HOME": str(home), "SKILLS_DIR": str(muse), "CLAUDE_SKILLS_DIR": str(claude_web),
               "DOT_SKILLS_ZIP": str(dot)}

        def staged(work, _catalog):
            root = work / "staged"
            skill = root / "sample"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
            (skill / "references" / "example.md").write_text("new", encoding="utf-8")
            return root

        def run(*flags):
            with (patch.object(sys, "argv", ["install.py", "--target", target, *flags]),
                  patch.dict(os.environ, env, clear=True),
                  patch.object(install, "load_catalog", return_value={"skills": [{"name": "sample"}]}),
                  patch.object(install, "stage", side_effect=staged),
                  redirect_stdout(io.StringIO())):
                install.main()

        run()
        self.assertEqual((dest / "sample" / "references" / "example.md").read_text(), "new")
        current = dest / "sample" / "SKILL.md"
        self.assertEqual(current.read_text(), SKILL)
        current.write_text("my edits", encoding="utf-8")
        run()
        self.assertEqual(current.read_text(), "my edits")
        run("--replace")
        self.assertEqual(current.read_text(), SKILL)
        backups = list(dest.parent.glob("skills-backup-*/sample/SKILL.md"))
        self.assertEqual([p.read_text() for p in backups], ["my edits"])
        self.assertFalse(any(p.exists() for p in (muse, claude_web, dot)))

        override = self.root / target / "project" / folder / "skills"
        env[variable] = str(override)
        run()
        self.assertEqual((override / "sample" / "SKILL.md").read_text(), SKILL)
