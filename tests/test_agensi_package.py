"""Tests for the multi-file Agensi package builder."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.build_agensi_zip import PACKAGE_FILES, build, validate_skill


class AgensiPackageTests(unittest.TestCase):
    def test_skill_frontmatter_is_valid(self):
        from pathlib import Path
        skill = Path(__file__).resolve().parents[1] / "SKILL.md"
        validate_skill(skill.read_text(encoding="utf-8"))

    def test_package_contains_all_reference_files(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "skill.zip"
            build(target)
            with ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), PACKAGE_FILES)
                self.assertIsNone(archive.testzip())
                for filename in PACKAGE_FILES:
                    self.assertTrue(archive.read(filename).strip(), filename)

    def test_package_files_are_root_level(self):
        self.assertTrue(all("/" not in filename for filename in PACKAGE_FILES))


if __name__ == "__main__":
    unittest.main()
