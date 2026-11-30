"""opencode 1: config file based, no plugin.

- global: ~/.config/opencode/opencode.json, MCP key `mcp.ase-moodle`, skills under
  ~/.config/opencode/skills/ and a `skills` entry pointing there.
- local/project: <project>/opencode.json, MCP key `mcp.ase-moodle`, skills under
  <project>/.opencode/skills/ (auto-discovered; the config entry is added too).

Only our own keys and recorded directories are touched. Other MCP servers and skills stay.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .base import (PLUGIN, Capabilities, Ctx, Harness, Step, normalize_scope,
                   server_command)
from ..skills import ALL_SKILLS, skill_files

SKILLS_KEY = "skills"


def _read(path: Path) -> dict:
    if not path.exists():
        return {"$schema": "https://opencode.ai/config.json"}
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))


def _selected(ctx: Ctx) -> tuple[str, ...]:
    selection = getattr(ctx, "selection", None)
    return tuple(selection.skills) if selection else ALL_SKILLS


class OpencodeHarness(Harness):
    name = "opencode"
    cli = None  # configured through files; `opencode` is used only for `doctor`
    capabilities = Capabilities(
        scopes=("global", "project"),
        needs_restart=True,
        notes="global = ~/.config/opencode; local/project = opencode.json + .opencode/skills in folder",
    )

    def _global_cfg(self, ctx: Ctx) -> Path:
        return ctx.home / ".config" / "opencode" / "opencode.json"

    def _project_cfg(self, ctx: Ctx) -> Path:
        return ctx.project_dir / "opencode.json"

    def _skill_root(self, ctx: Ctx, scope: str) -> Path:
        return (ctx.home / ".config" / "opencode" / "skills" if normalize_scope(scope) == "global"
                else ctx.project_dir / ".opencode" / "skills")

    def _install_skills(self, ctx: Ctx, scope: str, data: dict) -> list[Step]:
        root = self._skill_root(ctx, scope)
        steps: list[Step] = []
        for name in _selected(ctx):
            for rel, text in skill_files(name).items():
                dest = root / name / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(text, encoding="utf-8")
            steps.append(Step(self.name, f"skill {name}", "ok", str(root / name / "SKILL.md")))
            self.record(ctx, scope, {"kind": "skill-dir", "path": str(root / name), "skill": name})
        entries = data.setdefault(SKILLS_KEY, [])
        entry = str(root)
        if entry not in entries:
            entries.append(entry)
            self.record(ctx, scope, {"kind": "config-list", "path": entry, "key": SKILLS_KEY})
        return steps

    def _cleanup_other_scope(self, ctx: Ctx, scope: str) -> list[Step]:
        other = "local" if normalize_scope(scope) == "global" else "global"
        other_cfg = self._global_cfg(ctx) if other == "global" else self._project_cfg(ctx)
        steps: list[Step] = []
        if other_cfg.exists():
            try:
                data = _read(other_cfg)
            except json.JSONDecodeError:
                data = {}
            other_root = self._skill_root(ctx, other)
            changed = data.get("mcp", {}).pop(PLUGIN, None) is not None
            entries = data.get(SKILLS_KEY, [])
            if str(other_root) in entries:
                entries.remove(str(other_root))
                changed = True
            # Legacy single-skill instruction path from older versions.
            legacy = str(ctx.home / ".config" / "opencode" / PLUGIN / "SKILL.md")
            if legacy in data.get("instructions", []):
                data["instructions"].remove(legacy)
                changed = True
            if changed:
                _backup(other_cfg)
                _write(other_cfg, data)
                steps.append(Step(self.name, f"alt scop curatat ({other})", "ok", str(other_cfg)))
        for item in self.recorded(ctx, other):
            if item.get("kind") == "skill-dir" and Path(item["path"]).exists():
                shutil.rmtree(item["path"], ignore_errors=True)
        self.forget(ctx, other)
        return steps

    def install(self, ctx: Ctx, scope: str) -> list[Step]:
        self.check_scope(scope)
        self.check_mode(ctx)
        cfg = self._global_cfg(ctx) if normalize_scope(scope) == "global" else self._project_cfg(ctx)
        try:
            data = _read(cfg)
        except json.JSONDecodeError as exc:
            return [Step(self.name, "config", "error", f"{cfg} nu este JSON valid: {exc}")]
        _backup(cfg)
        steps: list[Step] = []
        selection = getattr(ctx, "selection", None)
        if selection is None or selection.mcp:
            data.setdefault("mcp", {})[PLUGIN] = {
                "type": "local", "command": server_command(ctx.python), "enabled": True
            }
            steps.append(Step(self.name, f"{scope} mcp", "ok", f"{cfg}: mcp.{PLUGIN}"))
            self.record(ctx, scope, {"kind": "json-key", "path": str(cfg), "key": f"mcp.{PLUGIN}"})
        else:
            data.get("mcp", {}).pop(PLUGIN, None)
        steps += self._install_skills(ctx, scope, data)
        _write(cfg, data)
        steps += self._cleanup_other_scope(ctx, scope)
        steps.append(Step(self.name, "restart", "ok", "reporneste opencode ca sa citeasca skill-urile"))
        return steps

    def uninstall(self, ctx: Ctx, scope: str = "all") -> list[Step]:
        steps: list[Step] = []
        for sc in self.expand(scope):
            cfg = self._global_cfg(ctx) if sc == "global" else self._project_cfg(ctx)
            if not cfg.exists():
                steps.append(Step(self.name, f"{sc} uninstall", "skipped", f"nu exista {cfg}"))
            else:
                try:
                    data = _read(cfg)
                except json.JSONDecodeError as exc:
                    steps.append(Step(self.name, f"{sc} uninstall", "error", f"{cfg}: {exc}"))
                    continue
                before = json.dumps(data, sort_keys=True)
                data.get("mcp", {}).pop(PLUGIN, None)
                skill_root = str(self._skill_root(ctx, sc))
                if skill_root in data.get(SKILLS_KEY, []):
                    data[SKILLS_KEY].remove(skill_root)
                legacy = str(ctx.home / ".config" / "opencode" / PLUGIN / "SKILL.md")
                if legacy in data.get("instructions", []):
                    data["instructions"].remove(legacy)
                if json.dumps(data, sort_keys=True) != before:
                    _backup(cfg)
                    _write(cfg, data)
                    steps.append(Step(self.name, f"{sc} uninstall", "ok", f"config curatata in {cfg}"))
                else:
                    steps.append(Step(self.name, f"{sc} uninstall", "skipped", "nu era instalat"))
            for item in self.recorded(ctx, sc):
                if item.get("kind") == "skill-dir" and Path(item["path"]).exists():
                    shutil.rmtree(item["path"], ignore_errors=True)
            self.forget(ctx, sc)
        return steps

    def doctor(self, ctx: Ctx) -> list[Step]:
        steps: list[Step] = []
        present: list[str] = []
        for sc, cfg in (("global", self._global_cfg(ctx)), ("local", self._project_cfg(ctx))):
            try:
                data = _read(cfg)
            except (OSError, json.JSONDecodeError) as exc:
                steps.append(Step(self.name, sc, "error", f"{cfg}: {exc}"))
                continue
            has_mcp = PLUGIN in data.get("mcp", {})
            has_skills = any(item.get("kind") == "skill-dir" for item in self.recorded(ctx, sc))
            if has_mcp or has_skills:
                present.append(sc)
            steps.append(Step(self.name, sc, "ok" if (has_mcp or has_skills) else "skipped",
                              f"MCP={'da' if has_mcp else 'nu'}, skills={'da' if has_skills else 'nu'} in {cfg}"))
        if ctx.which("opencode") is not None:
            code, out = ctx.run(["opencode", "mcp", "list"])
            steps.append(Step(self.name, "cli mcp list", "ok" if code == 0 and PLUGIN in out else "warning",
                              "serverul apare in 'opencode mcp list'" if code == 0 and PLUGIN in out
                              else "nu apare in 'opencode mcp list'"))
        if not present:
            steps.append(Step(self.name, "status", "error", "nu e instalat nici global, nici in folderul proiectului"))
        return steps
