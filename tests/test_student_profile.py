"""Local student profile: merge, atomic writes, backups and secret rejection."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ase_moodle import student_profile as sp


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.project = self.root / "project"
        self.home.mkdir()
        self.project.mkdir()
        patch = mock.patch.object(sp, "_restrict", lambda path, recursive=False: None)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_global_and_project_are_merged_with_project_winning(self):
        sp.save_profile({"preferences": {"language": "ro"}}, "global", self.project, self.home)
        sp.save_profile({"preferences": {"language": "en"}}, "local", self.project, self.home)
        view = sp.load_profile(self.project, self.home)
        self.assertEqual(view.effective["preferences"]["language"], "en")
        self.assertEqual(view.sources["preferences.language"], "local")
        self.assertEqual(len(view.files), 2)

    def test_atomic_write_keeps_backup(self):
        path = sp.save_profile({"academic": {"tip": "CURS"}}, "global", self.project, self.home)
        self.assertTrue(path.exists())
        # A second write creates the .bak from the previous version.
        sp.save_profile({"academic": {"tip": "SEMINAR"}}, "global", self.project, self.home)
        self.assertTrue(path.with_suffix(".json.bak").exists())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["academic"]["tip"], "SEMINAR")

    def test_secret_like_keys_and_values_are_rejected(self):
        for update in ({"token": "x"}, {"preferences": {"password": "x"}},
                       {"academic": {"faculty": "a" * 32}}):
            with self.assertRaises(sp.ProfileError):
                sp.save_profile(update, "global", self.project, self.home)

    def test_unknown_keys_are_rejected(self):
        with self.assertRaises(sp.ProfileError):
            sp.save_profile({"academic": {"teacher_email": "x"}}, "global", self.project, self.home)
        with self.assertRaises(sp.ProfileError):
            sp.save_profile({"preferences": {"grades": "x"}}, "global", self.project, self.home)

    def test_clear_removes_file_and_returns_path(self):
        path = sp.save_profile({"preferences": {"language": "ro"}}, "local", self.project, self.home)
        self.assertEqual(sp.clear_profile("local", self.project, self.home), path)
        self.assertFalse(path.exists())

    def test_invalid_json_is_reported(self):
        path = self.home / sp.GLOBAL_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{ not json", encoding="utf-8")
        with self.assertRaises(sp.ProfileError):
            sp.load_profile(self.project, self.home)

    def test_no_profile_file_is_added_to_the_repo(self):
        sources = Path(__file__).resolve().parents[1] / "src"
        self.assertFalse(list(sources.rglob("profile.json")))


if __name__ == "__main__":
    unittest.main()
