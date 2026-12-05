import copy
import json
from pathlib import Path
import tempfile
import unittest

from catalog import END, START, load_catalog, render_readme


class CatalogTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "skills.json"
        self.data = {
            "pack_base_url": "https://github.com/example/skills/releases/download/v1/",
            "packs": {"sample": {"asset": "sample.zip", "sha256": "a" * 64}},
            "skills": [
                {"name": "z-skill", "summary": "Z", "upstream": "https://github.com/example/z",
                 "source": {"pack": "sample", "license": "example/z/main/LICENSE"}},
                {"name": "a-skill", "summary": "A", "upstream": "https://github.com/example/a",
                 "source": {"revision": "example/a/" + "f" * 40,
                            "files": {"SKILL.md": "skill/SKILL.md", "LICENSE": "LICENSE"}}},
            ],
        }

    def load(self, data=None):
        self.path.write_text(json.dumps(self.data if data is None else data), encoding="utf-8")
        return load_catalog(self.path)

    def test_return_order_is_stable_and_keeps_both_source_types(self):
        entries = self.load()["skills"]
        self.assertEqual([skill["name"] for skill in entries], ["a-skill", "z-skill"])
        self.assertEqual(entries[0]["source"]["files"]["SKILL.md"], "skill/SKILL.md")
        self.assertEqual(entries[1]["source"]["pack"], "sample")

    def test_invalid_and_duplicate_names_are_rejected(self):
        for name in ("UpperCase", "-bad", "z-skill"):
            with self.subTest(name=name):
                data = copy.deepcopy(self.data)
                data["skills"][1]["name"] = name
                with self.assertRaisesRegex(ValueError, "Invalid or duplicate skill name"):
                    self.load(data)

    def test_invalid_public_metadata_is_rejected(self):
        for field, value, error in (
            ("summary", "A | extra column", "Invalid README summary"),
            ("summary", "A\nsecond line", "Invalid README summary"),
            ("upstream", "https://example.com/private", "Invalid public source"),
        ):
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(self.data)
                data["skills"][0][field] = value
                with self.assertRaisesRegex(ValueError, error):
                    self.load(data)

    def test_unknown_pack_invalid_checksum_and_unpinned_sources_are_rejected(self):
        for case in ("pack", "checksum", "revision"):
            with self.subTest(case=case):
                data = copy.deepcopy(self.data)
                if case == "pack":
                    data["skills"][0]["source"]["pack"] = "missing"
                    error = "Unknown release pack"
                elif case == "checksum":
                    data["packs"]["sample"]["sha256"] = "a" * 63
                    error = "Invalid archive name or checksum"
                else:
                    data["skills"][1]["source"]["revision"] = "example/a/main"
                    error = "require a pinned Git revision"
                with self.assertRaisesRegex(ValueError, error):
                    self.load(data)

    def test_invalid_paths_and_incomplete_direct_source_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["skills"][0]["source"]["license"] = "/LICENSE"
        with self.assertRaisesRegex(ValueError, "Invalid catalog path"):
            self.load(data)
        data = copy.deepcopy(self.data)
        del data["skills"][1]["source"]["files"]["LICENSE"]
        with self.assertRaisesRegex(ValueError, "lacks SKILL.md or LICENSE"):
            self.load(data)

    def test_renderer_only_replaces_the_table_and_is_idempotent(self):
        skills = self.load()["skills"]
        text = f"# Intro\n{START}\nold table\n{END}\n# Keep this\n"
        result = render_readme(text, skills)
        self.assertTrue(result.startswith(f"# Intro\n{START}\n"))
        self.assertTrue(result.endswith(f"{END}\n# Keep this\n"))
        self.assertNotIn("old table", result)
        self.assertLess(result.index("a-skill"), result.index("z-skill"))
        self.assertEqual(render_readme(result, skills), result)

    def test_renderer_requires_one_ordered_pair_of_markers(self):
        for text in ("# No markers", f"{START}\n{END}\n{END}", f"{END}\n{START}"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "markers"):
                render_readme(text, [])
