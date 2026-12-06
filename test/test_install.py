from hashlib import sha256
import importlib.util
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from unittest.mock import patch

import yaml

spec = importlib.util.spec_from_file_location("install", Path(__file__).resolve().parents[1] / "install.py")
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)
SKILL = "---\nname: sample\ndescription: >-\n  A sample skill.\nallowed-tools: Bash(*)\n---\n\n# Test\n"


class InstallerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.root = self.work / "catalog"
        self.root.mkdir()

    def test_common_catalog_and_checksum(self):
        path = self.work / "pack.zip"
        with ZipFile(path, "w") as archive:
            archive.writestr("sample/SKILL.md", SKILL)
            archive.writestr("other/SKILL.md", "ignored")
            archive.writestr("ATTRIBUTION.md", "- sample | Example Author | MIT\n")
        with self.assertRaisesRegex(ValueError, "checksum"):
            install.unpack(path, self.root, {"sample"}, "0" * 64)
        self.assertEqual(list(self.root.iterdir()), [])
        install.unpack(path, self.root, {"sample"}, sha256(path.read_bytes()).hexdigest())
        self.assertEqual([p.name for p in self.root.iterdir()], ["sample"])
        self.assertIn("Example Author", (self.root / "sample" / "ATTRIBUTION.md").read_text())

    def test_stage_combines_direct_and_archive_sources_from_test_data(self):
        asset = "fixture.zip"
        archive_file = self.work / asset
        with ZipFile(archive_file, "w") as archive:
            archive.writestr("packed/SKILL.md", SKILL.replace("sample", "packed"))
            archive.writestr("ATTRIBUTION.md", "- packed | Example | MIT\n")
        revision = "example/direct/" + "0" * 40
        pack_license = "example/packed/main/LICENSE"
        base_url = "https://github.com/example/catalog/releases/download/v1/"
        snapshot = archive_file.read_bytes()
        fixture = {
            "pack_base_url": base_url,
            "packs": {"fixture": {"asset": asset, "sha256": sha256(snapshot).hexdigest()}},
            "skills": [
                {"name": "packed", "source": {"pack": "fixture", "license": pack_license}},
                {"name": "direct", "source": {"revision": revision,
                    "files": {"SKILL.md": "SKILL.md", "LICENSE": "LICENSE"}}},
            ],
        }
        downloads = {
            base_url + asset: snapshot,
            install.RAW + pack_license: b"packed license",
            install.RAW + revision + "/SKILL.md": SKILL.replace("sample", "direct").encode(),
            install.RAW + revision + "/LICENSE": b"direct license",
        }

        def fake_fetch(url, dest):
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(downloads[url])

        work = self.work / "work"
        work.mkdir()
        with patch.object(install, "fetch", side_effect=fake_fetch) as fetch:
            root = install.stage(work, fixture)
        self.assertCountEqual([c.args[0] for c in fetch.call_args_list], downloads.keys())
        self.assertEqual((root / "packed" / "LICENSE").read_bytes(), b"packed license")
        self.assertEqual((root / "direct" / "LICENSE").read_bytes(), b"direct license")
        self.assertTrue((root / "packed" / "ATTRIBUTION.md").is_file())

    def test_readme_and_cli_follow_catalog(self):
        skills = install.load_catalog()["skills"]
        readme = (install.ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(install.render_readme(readme, skills), readme)
        changed = [*skills, {"name": "sample", "summary": "Sample", "upstream": "https://github.com/example/sample"}]
        generated = install.render_readme(readme, changed)
        self.assertIn("| `sample` | Sample |", generated)
        self.assertNotEqual(generated, readme)
        output = subprocess.check_output([sys.executable, str(install.ROOT / "install.py"), "--list"], text=True)
        self.assertEqual(output.splitlines(), [skill["name"] for skill in skills])

    def test_muse_preserves_existing_then_replaces_with_backup(self):
        new = self.root / "sample"
        new.mkdir()
        (new / "SKILL.md").write_text(SKILL)
        destination = self.work / "muse"
        old = destination / "sample"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("existing")
        install.install_folders(self.root, destination, False)
        self.assertEqual((old / "SKILL.md").read_text(), "existing")
        install.install_folders(self.root, destination, True)
        self.assertEqual((old / "SKILL.md").read_text(), SKILL)
        backups = list(self.work.glob("muse-backup-*/sample/SKILL.md"))
        self.assertEqual([p.read_text() for p in backups], ["existing"])

    def test_dot_zip_keeps_resources_and_wont_overwrite(self):
        new = self.root / "sample"
        new.mkdir()
        (new / "SKILL.md").write_text(SKILL)
        (new / "LICENSE").write_text("sample notice")
        output = self.work / "dot.zip"
        install.export_dot(self.root, output, yaml)
        with ZipFile(output) as archive:
            skill = archive.read("sample/SKILL.md").decode()
            self.assertEqual(yaml.safe_load(skill.split("---", 2)[1]), {
                "name": "sample", "description": "A sample skill.",
            })
            self.assertEqual(archive.read("sample/LICENSE"), b"sample notice")
        with self.assertRaises(FileExistsError):
            install.export_dot(self.root, output, yaml)


if __name__ == "__main__":
    unittest.main()
