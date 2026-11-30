"""OpenCode 2 preview: MCP server in `mcp.servers` plus bundled skills.

OpenCode 1 uses `mcp.<name>`, OpenCode 2 uses `mcp.servers.<name>` in the same
opencode.json. This adapter touches only `mcp.servers` and its own recorded paths.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .base import PLUGIN, Capabilities, Ctx, Harness, Step, normalize_scope, server_command
from ..skills import ALL_SKILLS, skill_files

KEY = f"mcp.servers.{PLUGIN}"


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


class Opencode2Harness(Harness):
    name = "opencode2"
    cli = None
    modes = ("auto", "mcp")
    capabilities = Capabilities(
        scopes=("global", "project"),
        needs_restart=True,
        notes="global = ~/.config/opencode/opencode.json (mcp.servers); local/project = opencode.json in folder",
    )

    def _global_cfg(self, ctx: Ctx) -> Path:
        return ctx.home / ".config" / "opencode" / "opencode.json"

    def _project_cfg(self, ctx: Ctx) -> Path:
        return ctx.project_dir / "opencode.json"

    def _skill_root(self, ctx: Ctx, scope: str) -> Path:
        return (ctx.home / ".config" / "opencode" / "skills" if normalize_scope(scope) == "global"
                else ctx.project_dir / ".opencode" / "skills")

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
            data.setdefault("mcp", {}).setdefault("servers", {})[PLUGIN] = {
                "type": "local", "command": server_command(ctx.python)
            }
            steps.append(Step(self.name, f"{scope} mcp", "ok", f"{cfg}: {KEY}"))
            self.record(ctx, scope, {"kind": "json-key", "path": str(cfg), "key": KEY})
        else:
            data.get("mcp", {}).get("servers", {}).pop(PLUGIN, None)

        root = self._skill_root(ctx, scope)
        for name in _selected(ctx):
            for rel, text in skill_files(name).items():
                dest = root / name / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(text, encoding="utf-8")
            self.record(ctx, scope, {"kind": "skill-dir", "path": str(root / name), "skill": name})
        entries = data.setdefault("skills", [])
        if str(root) not in entries:
            entries.append(str(root))
            self.record(ctx, scope, {"kind": "config-list", "path": str(root), "key": "skills"})
        _write(cfg, data)

        other = "local" if normalize_scope(scope) == "global" else "global"
        other_cfg = self._global_cfg(ctx) if other == "global" else self._project_cfg(ctx)
        if other_cfg.exists():
            try:
                other_data = _read(other_cfg)
            except json.JSONDecodeError:
                other_data = {}
            changed = other_data.get("mcp", {}).get("servers", {}).pop(PLUGIN, None) is not None
            other_root = str(self._skill_root(ctx, other))
            if other_root in other_data.get("skills", []):
                other_data["skills"].remove(other_root)
                changed = True
            if changed:
                _backup(other_cfg)
                _write(other_cfg, other_data)
                steps.append(Step(self.name, f"alt scop curatat ({other})", "ok", str(other_cfg)))
        for item in self.recorded(ctx, other):
            if item.get("kind") == "skill-dir" and Path(item["path"]).exists():
                shutil.rmtree(item["path"], ignore_errors=True)
        self.forget(ctx, other)
        steps.append(Step(self.name, "restart", "ok", "reporneste OpenCode 2"))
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
                data.get("mcp", {}).get("servers", {}).pop(PLUGIN, None)
                if data.get("mcp", {}).get("servers") == {}:
                    data["mcp"].pop("servers", None)
                skill_root = str(self._skill_root(ctx, sc))
                if skill_root in data.get("skills", []):
                    data["skills"].remove(skill_root)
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
            has_mcp = PLUGIN in data.get("mcp", {}).get("servers", {})
            has_skills = any(item.get("kind") == "skill-dir" for item in self.recorded(ctx, sc))
            if has_mcp or has_skills:
                present.append(sc)
            steps.append(Step(self.name, sc, "ok" if (has_mcp or has_skills) else "skipped",
                              f"MCP={'da' if has_mcp else 'nu'}, skills={'da' if has_skills else 'nu'} in {cfg}"))
        if ctx.which("opencode2") is not None:
            code, out = ctx.run(["opencode2", "mcp", "list"])
            steps.append(Step(self.name, "cli mcp list", "ok" if code == 0 and PLUGIN in out else "warning",
                              "serverul apare in 'opencode2 mcp list'" if code == 0 and PLUGIN in out
                              else "nu apare in 'opencode2 mcp list' (reporneste clientul)"))
        if not present:
            steps.append(Step(self.name, "status", "error", "nu e instalat nici global, nici in folderul proiectului"))
        return steps
