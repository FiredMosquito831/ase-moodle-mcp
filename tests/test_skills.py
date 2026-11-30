"""Skill registry, presets, custom bundles and vendored Humanizer assets."""

import json
import tempfile
import unittest
from pathlib import Path

from ase_moodle import skills
skills_module = skills


class ResolveTests(unittest.TestCase):
    def test_presets_and_aliases(self):
        self.assertEqual(skills.resolve_skills("all"), skills.ALL_SKILLS)
        self.assertEqual(skills.resolve_skills("skills"), skills.ALL_SKILLS)
        self.assertEqual(skills.resolve_skills("humanizer"), ("humanizer",))
        self.assertEqual(skills.resolve_skills("core"), ("ase-moodle",))
        self.assertEqual(skills.resolve_skills("none"), ("ase-moodle",))
        self.assertEqual(skills.resolve_skills("materials-sync,study-pack"),
                         ("materials-sync", "study-pack"))

    def test_repeated_and_unknown_names(self):
        self.assertEqual(skills.resolve_skills(["study-pack", "materials-sync,student-profile"]),
                         ("materials-sync", "study-pack", "student-profile"))
        with self.assertRaises(skills.SkillError):
            skills.resolve_skills("nu-exista")

    def test_selection_defaults_and_custom(self):
        default = skills.resolve_selection()
        self.assertEqual((default.preset, default.plugin, default.mcp), ("full", "ase-moodle", True))
        self.assertEqual(default.skills, skills.ALL_SKILLS)
        custom = skills.resolve_selection(skills=["materials-sync"], no_mcp=True)
        self.assertEqual(custom.preset, "custom")
        self.assertFalse(custom.mcp)
        self.assertTrue(custom.plugin.startswith("ase-moodle-local-"))
        self.assertEqual(custom.marketplace, custom.plugin + "-marketplace")

    def test_mcp_mode_maps_to_core_for_backwards_compatibility(self):
        selection = skills.resolve_selection(mcp_mode=True)
        self.assertEqual(selection.skills, ("ase-moodle",))
        self.assertTrue(selection.mcp)
        with self.assertRaises(skills.SkillError):
            skills.resolve_selection(mcp_mode=True, skills=["humanizer"])
        with self.assertRaises(skills.SkillError):
            skills.resolve_selection(mcp_mode=True, no_mcp=True)


class ItemTests(unittest.TestCase):
    def test_items_are_selected_one_by_one(self):
        skills, mcp = skills_module.resolve_items("mcp,materials-sync,humanizer")
        self.assertEqual(skills, ("materials-sync", "humanizer"))
        self.assertTrue(mcp)
        skills, mcp = skills_module.resolve_items(["study-pack"])
        self.assertEqual(skills, ("study-pack",))
        self.assertFalse(mcp)

    def test_items_override_presets(self):
        selection = skills_module.resolve_selection(preset="full", items="mcp,humanizer")
        self.assertEqual(selection.preset, "custom")
        self.assertEqual(selection.skills, ("humanizer",))
        self.assertTrue(selection.mcp)

    def test_unknown_and_empty_item_lists_fail(self):
        with self.assertRaises(skills_module.SkillError):
            skills_module.resolve_items("mcp,nu-exista")
        with self.assertRaises(skills_module.SkillError):
            skills_module.resolve_items("")


class BundleTests(unittest.TestCase):
    def test_materialize_writes_only_selected_skills_and_no_mcp_when_disabled(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            selection = skills.resolve_selection(skills=["humanizer"], no_mcp=True)
            bundle = skills.materialize(home, selection)
            self.assertTrue((bundle.plugin_dir / "skills/humanizer/SKILL.md").exists())
            self.assertTrue((bundle.plugin_dir / "skills/humanizer/LICENSE").exists())
            self.assertTrue((bundle.plugin_dir / "skills/humanizer/ATTRIBUTION.md").exists())
            self.assertTrue((bundle.plugin_dir / "skills/humanizer/reference/README.md").exists())
            self.assertFalse((bundle.plugin_dir / ".mcp.json").exists())
            self.assertFalse((bundle.plugin_dir / "commands").exists())
            marketplace = json.loads((bundle.root / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
            self.assertEqual(marketplace["name"], selection.marketplace)

    def test_full_bundle_has_mcp_and_commands(self):
        with tempfile.TemporaryDirectory() as td:
            bundle = skills.materialize(Path(td), skills.resolve_selection())
            self.assertTrue((bundle.plugin_dir / ".mcp.json").exists())
            self.assertTrue((bundle.plugin_dir / "commands/ase-sync.md").exists())
            for name in skills.ALL_SKILLS:
                self.assertTrue((bundle.plugin_dir / "skills" / name / "SKILL.md").exists(), name)

    def test_sync_presets_writes_five_plugin_dirs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            written = skills.sync_presets(root)
            self.assertEqual(len(written), 5)
            for path in written:
                self.assertTrue((path / "plugin.json").exists())
                self.assertTrue((path / ".claude-plugin/plugin.json").exists())
                self.assertTrue((path / ".codex-plugin/plugin.json").exists())
            self.assertFalse((root / "plugins/ase-moodle-skills/.mcp.json").exists())
            self.assertTrue((root / "plugins/ase-moodle-core/.mcp.json").exists())


class AssetTests(unittest.TestCase):
    def test_humanizer_is_mit_and_attributed(self):
        assets = skills.skill_assets("humanizer")
        self.assertIn(b"MIT License", assets["LICENSE"])
        self.assertIn(b"blader/humanizer", assets["ATTRIBUTION.md"])
        self.assertIn(b"Siqi Chen", assets["LICENSE"])

    def test_core_skill_mentions_specialists(self):
        text = skills.skill_files("ase-moodle")["SKILL.md"]
        for name in skills.ALL_SKILLS:
            if name != "ase-moodle":
                self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()
