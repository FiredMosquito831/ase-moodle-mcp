"""Contractul comun al adaptoarelor de harness.

Fiecare harness (Claude Code, Codex, opencode, Antigravity) are propriul modul, cu:
- CLI-ul si comenzile lui exacte (sau fisierele de configurare, daca nu are CLI);
- scopurile pe care le suporta, strict: nu se ghiceste nimic si nu se muta nimic in tacere;
- o evidenta proprie: ~/.ase-moodle/state/<harness>.json, cu exact ce a scris instalarea,
  ca dezinstalarea sa stearga doar acel lucru;
- verificarea lui (doctor), in felul in care chiar functioneaza harness-ul.

Adaptoarele nu se importa intre ele. Izolarea e intentionata: o problema la Codex nu afecteaza Claude.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

PLUGIN = "ase-moodle"  # MCP server name; plugin ids can differ per selection
MARKETPLACE = "ase-moodle-marketplace"
DEFAULT_SOURCE = "FiredMosquito831/ase-moodle-mcp"
SCOPES = ("global", "local", "project")  # project is a compatibility alias for local
CANONICAL_SCOPES = ("global", "local")
MODES = ("auto", "plugin", "mcp")


def normalize_scope(scope: str) -> str:
    """`project` is accepted everywhere and means `local` (config in the project folder)."""
    return "local" if scope == "project" else scope

Runner = Callable[..., tuple[int, str]]


def default_run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    exe = shutil.which(cmd[0])
    if exe is None:
        return 127, f"{cmd[0]} nu este in PATH"
    proc = subprocess.run(
        [exe, *cmd[1:]],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
        cwd=str(cwd) if cwd else None,
    )
    return proc.returncode, (proc.stdout + proc.stderr).strip()


@dataclass
class Ctx:
    """Tot ce are nevoie un adaptor: home, folderul proiectului, sursa, cum rulezi comenzi si ce python folosim."""

    home: Path = field(default_factory=Path.home)
    project_dir: Path = field(default_factory=Path.cwd)
    source: str = ""
    run: Runner = default_run
    which: Callable[[str], str | None] = shutil.which
    python: str = sys.executable
    mode: str = "auto"  # auto = plugin acolo unde se poate, altfel MCP; plugin / mcp = explicit
    plugin: str = PLUGIN  # plugin id from the selected preset/bundle
    marketplace: str = MARKETPLACE
    selection: Any = None  # skills.Selection, set by install/update; unused by doctor/uninstall
    preset: str = "full"
    skills: Any = None
    no_mcp: bool = False
    items: object = None  # explicit one-by-one selection


@dataclass
class Step:
    target: str
    action: str
    status: str  # ok | skipped | error
    detail: str = ""

    def to_dict(self) -> dict[str, str]:
        return {"target": self.target, "action": self.action, "status": self.status, "detail": self.detail}


class UnsupportedScope(ValueError):
    """Harness-ul nu suporta scopul cerut. Mesajul spune ce poti face in schimb."""


@dataclass(frozen=True)
class Capabilities:
    scopes: tuple[str, ...]
    needs_restart: bool
    notes: str


def step_from_result(target: str, action: str, code: int, out: str) -> Step:
    """Pas de instalare: reusit daca codul e 0 sau Moodle/CLI-ul spune ca exista deja."""
    tail = out[-400:] if out else ""
    if code == 0 or "already" in out.lower():
        return Step(target, action, "ok", tail)
    return Step(target, action, "error", tail or f"cod {code}")


def cleanup_step(target: str, action: str, code: int, out: str) -> Step:
    """Pas de curatare: 'nu era instalat' nu e eroare."""
    if code == 0:
        return Step(target, action, "ok", out[-200:])
    return Step(target, action, "ok", "nimic de curatat (nu era instalat)")


def repo_root() -> Path | None:
    """Radacina repo-ului cand pachetul ruleaza din sursa (pip install -e), altfel None."""
    for parent in Path(__file__).resolve().parents:
        if (parent / ".claude-plugin" / "marketplace.json").exists():
            return parent
    return None


def default_source() -> str:
    """Sursa implicita e GitHub. Calea locala (repo-ul) se da doar cu --source, altfel instalarea din alt folder muta marketplace-ul."""
    return DEFAULT_SOURCE


def server_command(python: str) -> list[str]:
    return [python, "-m", "ase_moodle.mcp_server"]


def skill_text(name: str = PLUGIN) -> str:
    from ..skills import skill_files

    return skill_files(name)["SKILL.md"]


class Harness:
    """Baza. Subclasele definesc name, cli, capabilities si metodele install/uninstall/doctor."""

    name = ""
    cli: str | None = None  # executabilul verificat cu which; None = harness-ul e configurat prin fisiere
    capabilities = Capabilities(scopes=SCOPES, needs_restart=False, notes="")
    # 'plugin' = mecanismul nativ cu skill-uri; 'mcp' = doar serverul MCP.
    modes: tuple[str, ...] = ("auto", "plugin", "mcp")

    def use_mcp(self, ctx: Ctx) -> bool:
        """Ce mecanism folosim: selecția, modul explicit, sau auto pe harness-uri fără plugin."""
        selection = getattr(ctx, "selection", None)
        if selection is not None and not selection.mcp:
            return False
        return ctx.mode == "mcp" or (ctx.mode == "auto" and "plugin" not in self.modes)

    def check_mode(self, ctx: Ctx) -> None:
        if ctx.mode not in MODES or (ctx.mode != "auto" and ctx.mode not in self.modes):
            raise ValueError(
                f"{self.name} nu suporta modul '{ctx.mode}'. Suporta: {', '.join(self.modes)} (sau auto)."
            )

    # ---- scopuri ----

    def check_scope(self, scope: str) -> None:
        effective = normalize_scope(scope)
        valid = tuple(normalize_scope(s) for s in self.capabilities.scopes)
        if effective not in valid:
            hint = f" {self.capabilities.notes}" if self.capabilities.notes else ""
            raise UnsupportedScope(
                f"{self.name} nu suporta scopul '{scope}'. Suporta: {', '.join(self.capabilities.scopes)}.{hint}"
            )

    def expand(self, scope: str) -> list[str]:
        """'all' = scopurile canonice suportate; 'project' e alias pentru 'local'."""
        if scope == "all":
            return [s for s in CANONICAL_SCOPES if s in tuple(map(normalize_scope, self.capabilities.scopes))]
        self.check_scope(scope)
        return [normalize_scope(scope)]

    def scope_key(self, ctx: Ctx, scope: str) -> str:
        effective = normalize_scope(scope)
        return "global" if effective == "global" else f"local:{ctx.project_dir.resolve()}"

    def legacy_scope_keys(self, ctx: Ctx, scope: str) -> tuple[str, ...]:
        effective = normalize_scope(scope)
        if effective == "global":
            return ("global",)
        return ("local:" + str(ctx.project_dir.resolve()), "project:" + str(ctx.project_dir.resolve()))

    def cli_present(self, ctx: Ctx) -> bool:
        return self.cli is None or ctx.which(self.cli) is not None

    # ---- evidenta proprie (izolata pe harness) ----

    def state_path(self, ctx: Ctx) -> Path:
        return ctx.home / ".ase-moodle" / "state" / f"{self.name}.json"

    def _load(self, ctx: Ctx) -> dict[str, Any]:
        path = self.state_path(ctx)
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def _save(self, ctx: Ctx, data: dict[str, Any]) -> None:
        path = self.state_path(ctx)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def record(self, ctx: Ctx, scope: str, item: dict[str, Any]) -> None:
        """Noteaza un lucru scris de instalare. Idempotent: acelasi element apare o singura data."""
        data = self._load(ctx)
        entry = data.setdefault(self.scope_key(ctx, scope), {"items": []})
        entry["items"] = [i for i in entry["items"] if i != item] + [item]
        entry["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self._save(ctx, data)

    def recorded(self, ctx: Ctx, scope: str) -> list[dict[str, Any]]:
        data = self._load(ctx)
        items: list[dict[str, Any]] = []
        for key in self.legacy_scope_keys(ctx, scope):
            items.extend(data.get(key, {}).get("items", []))
        return items

    def forget(self, ctx: Ctx, scope: str) -> None:
        data = self._load(ctx)
        changed = False
        for key in self.legacy_scope_keys(ctx, scope):
            if data.pop(key, None) is not None:
                changed = True
        if changed:
            self._save(ctx, data)

    # ---- contract (subclasele il implementeaza) ----

    def install(self, ctx: Ctx, scope: str) -> list[Step]:
        raise NotImplementedError

    def uninstall(self, ctx: Ctx, scope: str = "all") -> list[Step]:
        raise NotImplementedError

    def update(self, ctx: Ctx, scope: str) -> list[Step]:
        return self.install(ctx, scope)

    def doctor(self, ctx: Ctx) -> list[Step]:
        raise NotImplementedError
