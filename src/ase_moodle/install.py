"""Dispatcher pentru instalare. Logica fiecarui harness e in ase_moodle/harnesses/<nume>.py, izolata.

- `install all` / `update all` / `uninstall all` ruleaza adaptoarele, unul dupa altul, fara sa-si imparta nimic.
  Un harness care nu suporta scopul cerut e sarit cu un mesaj; cu un nume explicit, e eroare.
- Comenzile per harness (`ase-moodle claude install ...`) sunt in cli.py si merg direct la adaptorul respectiv.
- `doctor` verifica fiecare harness in felul lui, plus token, .env si procesele MCP.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from .harnesses.base import (
    DEFAULT_SOURCE,
    MODES,
    PLUGIN,
    SCOPES,
    Ctx,
    normalize_scope,
    Step,
    UnsupportedScope,
    default_source,
    repo_root,
    server_command,
    skill_text,
)
from .config import find_dotenv, load_settings
from .harnesses import REGISTRY
from .skills import materialize, resolve_selection, sync_presets

Env = Ctx
TARGETS = tuple(REGISTRY)
UNINSTALL_SCOPES = (*SCOPES, "all")

__all__ = [
    "DEFAULT_SOURCE", "Env", "MODES", "PLUGIN", "SCOPES", "TARGETS", "Step", "default_source", "doctor", "install",
    "repo_root", "server_command", "skill_text", "sync_plugin_skill", "sync_plugin_skills", "uninstall", "update",
]


def sync_plugin_skill(root: Path) -> Path:
    """Compatibilitate: sincronizează skill-ul de bază."""
    target = root / "plugins" / PLUGIN / "skills" / PLUGIN / "SKILL.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(skill_text(), encoding="utf-8")
    return target


def sync_plugin_skills(root: Path) -> list[Path]:
    """Scrie toate variantele de plugin din manifestele canonice."""
    return sync_presets(root)


def _targets(names: list[str] | None) -> list[str]:
    if not names or "all" in names:
        return list(TARGETS)
    unknown = [n for n in names if n not in TARGETS]
    if unknown:
        raise ValueError(f"Tinte necunoscute: {unknown}. Valide: {', '.join(TARGETS)} sau all")
    return names


def _check(scope: str, valid: tuple[str, ...]) -> None:
    effective = normalize_scope(scope)
    if scope != "all" and effective not in tuple(map(normalize_scope, valid)):
        raise ValueError(f"Scop necunoscut: {scope}. Valide: {', '.join(valid)}")


def _prepare_selection(env: Env) -> Env:
    """Resolve skills/MCP flags into plugin identity; materialize custom bundles."""
    selection = resolve_selection(
        preset=getattr(env, "preset", "full") or "full",
        skills=getattr(env, "skills", None),
        no_mcp=bool(getattr(env, "no_mcp", False)),
        mcp_mode=getattr(env, "mode", "auto") == "mcp",
        items=getattr(env, "items", None),
    )
    env.selection = selection
    env.plugin = selection.plugin
    env.marketplace = selection.marketplace
    if selection.preset == "custom":
        env.source = str(materialize(env.home, selection).root)
    return env


def _dispatch(names, env, scope, action, method_name, valid_scopes):
    _check(scope, valid_scopes)
    env = _prepare_selection(env)
    scope = normalize_scope(scope)
    explicit = bool(names) and "all" not in names
    steps: list[Step] = []
    for name in _targets(names):
        harness = REGISTRY[name]
        harness.check_mode(env)
        try:
            steps += getattr(harness, method_name)(env, scope)
        except UnsupportedScope as exc:
            if explicit:
                raise
            steps.append(Step(name, action, "skipped", str(exc)))
    return steps


def install(names: list[str] | None = None, env: Env | None = None, scope: str = "global") -> list[Step]:
    env = env or Env(source=default_source())
    return _dispatch(names, env, scope, "install", "install", SCOPES)


def update(names: list[str] | None = None, env: Env | None = None, scope: str = "global") -> list[Step]:
    env = env or Env(source=default_source())
    return _dispatch(names, env, scope, "update", "update", SCOPES)


def uninstall(names: list[str] | None = None, env: Env | None = None, scope: str = "all") -> list[Step]:
    env = env or Env(source=default_source())
    _check(scope, UNINSTALL_SCOPES)
    scope = normalize_scope(scope)
    explicit = bool(names) and "all" not in names
    steps: list[Step] = []
    for name in _targets(names):
        REGISTRY[name].check_mode(env)
        try:
            steps += REGISTRY[name].uninstall(env, scope)
        except UnsupportedScope as exc:
            if explicit:
                raise
            steps.append(Step(name, "uninstall", "skipped", str(exc)))
    return steps


def _running_mcp_processes() -> int:
    """Cate procese ase-moodle-mcp ruleaza (Windows: tasklist; Linux/macOS: pgrep)."""
    if sys.platform == "win32":
        cmd = ["tasklist", "/FI", "IMAGENAME eq ase-moodle-mcp.exe", "/FO", "CSV", "/NH"]
    else:
        if shutil.which("pgrep") is None:
            return 0
        cmd = ["pgrep", "-f", "ase-moodle-mcp|ase_moodle.mcp_server"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return 0
    if sys.platform == "win32":
        return sum(1 for line in out.splitlines() if "ase-moodle-mcp" in line.lower())
    return sum(1 for line in out.splitlines() if line.strip().isdigit())


def doctor(env: Env | None = None) -> list[Step]:
    """Verifica fiecare harness in felul lui, plus token, .env, procese MCP si versiunea pachetului."""
    env = env or Env(source=default_source())
    steps: list[Step] = []
    try:
        load_settings()
        steps.append(Step("package", "token", "ok", "token gasit"))
    except Exception as exc:  # noqa: BLE001
        steps.append(Step("package", "token", "error", str(exc)))
    mcp_bin = env.which("ase-moodle-mcp")
    steps.append(Step("package", "ase-moodle-mcp in PATH", "ok" if mcp_bin else "error",
                      mcp_bin or "lipseste; ruleaza: pipx install --force git+https://github.com/FiredMosquito831/ase-moodle-mcp.git"))

    for name in TARGETS:
        steps += REGISTRY[name].doctor(env)

    try:
        settings = load_settings()
        steps.append(Step("security", "token source", "ok", f"{settings.source} (tokenul nu se afiseaza)"))
        dotenv = find_dotenv()
        steps.append(Step("security", ".env", "ok", str(dotenv) if dotenv else "nu exista (optional)"))
    except Exception as exc:  # noqa: BLE001
        steps.append(Step("security", "token source", "error", str(exc)))

    running = _running_mcp_processes()
    steps.append(Step("package", "procese MCP pornite", "ok" if running == 0 else "warning",
                      f"{running} proces(e) ase-moodle-mcp. Inchide-le inainte de reinstalare (pipx install --force ...) dupa update"))
    try:
        from importlib.metadata import version

        steps.append(Step("package", "metadate pachet", "ok", f"versiunea {version('ase-moodle')}"))
    except Exception as exc:  # noqa: BLE001
        steps.append(Step("package", "metadate pachet", "warning",
                          f"metadatele sunt rupte ({exc.__class__.__name__}); ruleaza pipx install --force ... dupa inchiderea MCP"))
    steps.append(_moodle_functions_step())
    return steps


def _moodle_functions_step() -> Step:
    """Un singur apel core_webservice_get_site_info: are site-ul toate functiile Moodle folosite de pachet?"""
    from .client import MoodleClient
    from .functions import missing_functions

    action = "functii Moodle"
    try:
        settings = load_settings()
    except Exception:  # noqa: BLE001
        return Step("package", action, "skipped", "fara token; ruleaza ase-moodle login")
    try:
        with MoodleClient(settings.base_url, settings.token, timeout=20.0) as client:
            info = client.siteinfo
    except Exception as exc:  # noqa: BLE001  (retea, token invalid: avertisment, nu oprim doctor)
        reason = str(exc).replace(settings.token, "***")[:200] if settings.token else str(exc)[:200]
        return Step("package", action, "warning", f"nu s-a putut verifica site-ul: {reason}")
    required, optional = missing_functions(f.get("name") for f in info.get("functions") or [] if isinstance(f, dict))
    parts = [f"Moodle {info['release']}"] if info.get("release") else []
    parts.append("obligatorii lipsa: " + (", ".join(required) or "niciuna"))
    parts.append("optionale lipsa: " + (", ".join(optional) or "niciuna"))
    return Step("package", action, "warning" if required else "ok", "; ".join(parts))
