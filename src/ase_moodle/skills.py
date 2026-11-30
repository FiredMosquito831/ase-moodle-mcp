"""Bundled skills, installer presets and local plugin bundles.

The canonical skills live in `data/SKILL.md` and `data/skills/<name>/`.
Installers either use a checked-in preset plugin from the marketplace or
materialize a local bundle for an arbitrary skill/MCP combination.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Iterable

from . import __version__

CORE = "ase-moodle"
ALL_SKILLS: tuple[str, ...] = (
    CORE,
    "materials-sync",
    "study-pack",
    "homework-submit",
    "study-method",
    "student-profile",
    "humanizer",
)
STUDY_SKILLS: tuple[str, ...] = (
    CORE, "materials-sync", "study-pack", "homework-submit", "study-method", "student-profile"
)

# preset -> (skills, include MCP, plugin id)
PRESETS: dict[str, tuple[tuple[str, ...], bool, str]] = {
    "full": (ALL_SKILLS, True, "ase-moodle"),
    "core": ((CORE,), True, "ase-moodle-core"),
    "study": (STUDY_SKILLS, True, "ase-moodle-study"),
    "skills-only": (ALL_SKILLS, False, "ase-moodle-skills"),
    "humanizer-only": (("humanizer",), False, "ase-moodle-humanizer"),
}
ALIASES = {
    "all": "full",
    "skills": "skills-only",
    "humanizer": "humanizer-only",
    "none": "core",
}
MARKETPLACE = "ase-moodle-marketplace"
CUSTOM_PLUGIN_PREFIX = "ase-moodle-local"


class SkillError(ValueError):
    """Unknown skill or preset."""


@dataclass(frozen=True)
class Selection:
    preset: str  # preset name or "custom"
    skills: tuple[str, ...]  # canonical ALL_SKILLS order
    mcp: bool
    plugin: str
    marketplace: str
    key: str

    def to_dict(self) -> dict[str, object]:
        return {"preset": self.preset, "skills": list(self.skills), "mcp": self.mcp,
                "plugin": self.plugin, "marketplace": self.marketplace}


def resolve_skills(value: str | Iterable[str] | None) -> tuple[str, ...]:
    """Accept a preset, comma-separated names or repeated names; return canonical order."""
    if value is None:
        return ALL_SKILLS
    parts = [value] if isinstance(value, str) else list(value)
    names: list[str] = []
    for part in parts:
        for name in str(part).split(","):
            name = name.strip()
            if not name:
                continue
            key = ALIASES.get(name, name)
            if key in PRESETS:
                names.extend(PRESETS[key][0])
            elif name in ALL_SKILLS:
                names.append(name)
            else:
                raise SkillError(
                    f"Skill necunoscut: {name}. Valide: {', '.join(ALL_SKILLS)} "
                    f"sau preseturi: {', '.join([*PRESETS, *ALIASES])}"
                )
    return tuple(n for n in ALL_SKILLS if n in names)


ITEM_MCP = "mcp"


def resolve_items(value: str | Iterable[str]) -> tuple[tuple[str, ...], bool]:
    """Resolve one-by-one item names into (skills, include MCP).

    Valid item names are `mcp` plus every skill name. `all` means all items.
    """
    parts = [value] if isinstance(value, str) else list(value)
    names: list[str] = []
    for part in parts:
        for name in str(part).split(","):
            name = name.strip()
            if not name:
                continue
            if name == "all":
                names.extend([ITEM_MCP, *ALL_SKILLS])
            else:
                names.append(name)
    unknown = [n for n in names if n != ITEM_MCP and n not in ALL_SKILLS]
    if unknown:
        raise SkillError(
            f"Item necunoscut: {', '.join(unknown)}. Valide: {ITEM_MCP}, {', '.join(ALL_SKILLS)}, all"
        )
    chosen = tuple(n for n in ALL_SKILLS if n in names)
    mcp = ITEM_MCP in names
    if not chosen and not mcp:
        raise SkillError("Selectează cel puțin un item: mcp sau un skill.")
    return chosen, mcp


def resolve_selection(
    preset: str = "full",
    skills: str | Iterable[str] | None = None,
    no_mcp: bool = False,
    mcp_mode: bool = False,
    items: str | Iterable[str] | None = None,
) -> Selection:
    """Resolve CLI flags into one immutable selection.

    `--items` is the primary, item-by-item interface. Presets and `--skills`
    remain as compatibility shortcuts. `--mode mcp` means MCP + core skill.
    """
    if items is not None:
        chosen, mcp = resolve_items(items)
        digest = hashlib.sha256((",".join(chosen) + "|" + str(mcp).lower()).encode("utf-8")).hexdigest()[:8]
        key = f"{CUSTOM_PLUGIN_PREFIX}-{digest}"
        return Selection("custom", chosen, mcp, key, key + "-marketplace", key)
    if mcp_mode and (skills is not None or no_mcp):
        raise SkillError("--mode mcp nu poate fi combinat cu --skills sau --no-mcp; folosește --items")
    name = ALIASES.get(preset, preset)
    if name not in PRESETS:
        raise SkillError(f"Preset necunoscut: {preset}. Valide: {', '.join([*PRESETS, *ALIASES])}")
    if mcp_mode and skills is None and not no_mcp:
        name, skills = "core", None
    if skills is None and not no_mcp:
        chosen, mcp, plugin = PRESETS[name]
        return Selection(name, chosen, mcp, plugin, MARKETPLACE, name)
    chosen = resolve_skills(skills if skills is not None else PRESETS[name][0])
    mcp = not no_mcp
    digest = hashlib.sha256((",".join(chosen) + "|" + str(mcp).lower()).encode("utf-8")).hexdigest()[:8]
    key = f"{CUSTOM_PLUGIN_PREFIX}-{digest}"
    return Selection("custom", chosen, mcp, key, key + "-marketplace", key)


def preset_names() -> tuple[str, ...]:
    return (*PRESETS, *ALIASES)


def skill_files(name: str) -> dict[str, str]:
    """Relative path -> text for every file of a bundled skill."""
    if name == CORE:
        return {"SKILL.md": resources.files("ase_moodle").joinpath("data/SKILL.md").read_text(encoding="utf-8")}
    if name not in ALL_SKILLS:
        raise SkillError(f"Skill necunoscut: {name}")
    root = resources.files("ase_moodle").joinpath("data", "skills", name)
    out: dict[str, str] = {}
    for item in root.iterdir():
        if item.is_file():
            out[item.name] = item.read_text(encoding="utf-8")
        elif item.is_dir():
            for child in item.iterdir():
                if child.is_file():
                    out[f"{item.name}/{child.name}"] = child.read_text(encoding="utf-8")
    return out


def skill_assets(name: str) -> dict[str, bytes]:
    """Relative path -> exact bytes for a skill (preserves upstream line endings)."""
    if name == CORE:
        return {"SKILL.md": resources.files("ase_moodle").joinpath("data/SKILL.md").read_bytes()}
    if name not in ALL_SKILLS:
        raise SkillError(f"Skill necunoscut: {name}")
    root = resources.files("ase_moodle").joinpath("data", "skills", name)
    out: dict[str, bytes] = {}
    for item in root.iterdir():
        if item.is_file():
            out[item.name] = item.read_bytes()
        elif item.is_dir():
            for child in item.iterdir():
                if child.is_file():
                    out[f"{item.name}/{child.name}"] = child.read_bytes()
    return out


def command_files() -> dict[str, str]:
    root = resources.files("ase_moodle").joinpath("data", "commands")
    return {p.name: p.read_text(encoding="utf-8") for p in root.iterdir() if p.is_file()}


def write_plugin(target: Path, selection: Selection, *, marketplace_json: bool = True) -> Path:
    """Write a self-contained plugin (and optionally its marketplace) for a selection."""
    plugin = target / "plugins" / selection.plugin
    plugin.mkdir(parents=True, exist_ok=True)
    common = {
        "name": selection.plugin,
        "version": __version__,
        "description": "ASE Moodle MCP server and study skills for BL@ASE",
        "author": {"name": "FiredMosquito831"},
        "homepage": "https://github.com/FiredMosquito831/ase-moodle-mcp",
        "repository": "https://github.com/FiredMosquito831/ase-moodle-mcp",
    }
    keywords = ["moodle", "ase", "politehnica", "mcp", "education"]
    (plugin / "plugin.json").write_text(
        json.dumps({**common, "keywords": keywords}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (plugin / ".claude-plugin").mkdir(exist_ok=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({**common, "keywords": keywords}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (plugin / ".codex-plugin").mkdir(exist_ok=True)
    (plugin / ".codex-plugin" / "plugin.json").write_text(
        json.dumps({**common, "skills": "./skills/", "keywords": keywords,
                    "interface": {"displayName": "ASE Moodle", "category": "Productivity",
                                  "capabilities": ["Read", "Write"]}},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    for skill in selection.skills:
        for rel, data in skill_assets(skill).items():
            dest = plugin / "skills" / skill / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

    if selection.mcp:
        (plugin / ".mcp.json").write_text(
            json.dumps({"mcpServers": {CORE: {"command": "ase-moodle-mcp", "args": []}}},
                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        if CORE in selection.skills:
            for rel, text in command_files().items():
                dest = plugin / "commands" / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(text.encode("utf-8"))

    if marketplace_json:
        (target / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (target / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps({
                "$schema": "https://json.schemastore.org/claude-code-marketplace.json",
                "name": selection.marketplace,
                "owner": {"name": "FiredMosquito831"},
                "description": "ASE Moodle skills and MCP server bundle",
                "plugins": [{"name": selection.plugin, "source": f"./plugins/{selection.plugin}",
                             "description": common["description"], "license": "Apache-2.0",
                             "keywords": keywords, "strict": False}],
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        (target / ".agents" / "plugins").mkdir(parents=True, exist_ok=True)
        (target / ".agents" / "plugins" / "marketplace.json").write_text(
            json.dumps({"name": selection.marketplace,
                        "plugins": [{"name": selection.plugin,
                                     "source": {"source": "local",
                                                "path": f"./plugins/{selection.plugin}"}}]},
                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return plugin


@dataclass
class Bundle:
    root: Path
    selection: Selection

    @property
    def plugin(self) -> str:
        return self.selection.plugin

    @property
    def marketplace(self) -> str:
        return self.selection.marketplace

    @property
    def source(self) -> str:
        return str(self.root)

    @property
    def plugin_dir(self) -> Path:
        return self.root / "plugins" / self.selection.plugin


def materialize(home: Path, selection: Selection) -> Bundle:
    """Create/update a local bundle for a custom selection under ~/.ase-moodle/state/bundles."""
    root = home / ".ase-moodle" / "state" / "bundles" / selection.key
    write_plugin(root, selection)
    return Bundle(root, selection)


def sync_presets(repo_root: Path) -> list[Path]:
    """Write all checked-in preset plugin directories; return their paths."""
    written = []
    for name in PRESETS:
        skills, mcp, plugin = PRESETS[name]
        selection = Selection(name, skills, mcp, plugin, MARKETPLACE, name)
        write_plugin(repo_root, selection, marketplace_json=False)
        written.append(repo_root / "plugins" / plugin)
    return written
