"""Local student profile: academic context and working preferences, never secrets.

The global file is ~/.ase-moodle/profile.json. A project override lives at
<project>/.ase-moodle/profile.json. Both are local state and are never bundled.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from .config import _restrict

GLOBAL_REL = Path(".ase-moodle/profile.json")
PROJECT_REL = Path(".ase-moodle/profile.json")
SECRET_WORDS = ("token", "password", "secret", "email", "phone", "grade", "submission", "one-time", "parola")
HEX32 = re.compile(r"^[0-9a-fA-F]{32}$")

ALLOWED: dict[str, set[str]] = {
    "academic": {"study_year", "semester", "tip", "academic_year"},
    "paths": {"download_root", "voice_sample"},
    "preferences": {
        "language", "timezone", "study_order", "flashcards_per_week",
        "include_all_group_variants", "full_homework_solutions", "show_before_submit",
        "materials_policy", "answer_first", "evidence_labels",
    },
}


class ProfileError(ValueError):
    """Invalid profile key or value."""


@dataclass(frozen=True)
class ProfileView:
    effective: dict[str, Any]
    sources: dict[str, str]  # dotted key -> global | local
    files: tuple[Path, ...]


def profile_paths(project_dir: Path | None = None, home: Path | None = None) -> tuple[Path, Path]:
    base = Path(home) if home else Path.home()
    project = Path(project_dir) if project_dir else Path.cwd()
    return base / GLOBAL_REL, project / PROJECT_REL


def _read(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ProfileError(f"{path}: JSON invalid: {exc}") from exc
    if not isinstance(data, dict):
        raise ProfileError(f"{path}: profilul trebuie să fie un obiect JSON")
    return data


def _validate_mapping(data: Mapping[str, Any]) -> None:
    for top, value in data.items():
        if top == "notes":
            if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                raise ProfileError("notes trebuie să fie o listă de siruri")
            continue
        if top not in ALLOWED:
            raise ProfileError(f"Cheie necunoscută: {top}")
        if not isinstance(value, dict):
            raise ProfileError(f"{top} trebuie să fie un obiect JSON")
        for key, item in value.items():
            if key not in ALLOWED[top]:
                raise ProfileError(f"Cheie necunoscută: {top}.{key}")
            if isinstance(item, str) and HEX32.fullmatch(item.strip()):
                raise ProfileError(f"Valoare care arată a token la {top}.{key}")


def _validate_key(key: str, value: Any) -> tuple[str, str]:
    parts = key.split(".")
    if len(parts) != 2:
        raise ProfileError("Cheia trebuie să fie de forma <grup>.<câmp> sau notes")
    top, leaf = parts
    if top == "notes" or top not in ALLOWED or leaf not in ALLOWED.get(top, set()):
        raise ProfileError(f"Cheie necunoscută: {key}")
    lowered = key.lower()
    if any(word in lowered for word in SECRET_WORDS):
        raise ProfileError(f"Cheia {key} nu poate stoca secrete sau date personale")
    if isinstance(value, str) and HEX32.fullmatch(value.strip()):
        raise ProfileError(f"Valoare care arată a token la {key}")
    return top, leaf


def _flatten(data: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for top, value in data.items():
        if top == "notes":
            out["notes"] = value
        elif isinstance(value, dict):
            for leaf, item in value.items():
                out[f"{top}.{leaf}"] = item
    return out


def load_profile(project_dir: Path | None = None, home: Path | None = None) -> ProfileView:
    """Deep-merge global then project override; record which file supplied each key."""
    global_path, local_path = profile_paths(project_dir, home)
    global_data, local_data = _read(global_path), _read(local_path)
    _validate_mapping(global_data)
    _validate_mapping(local_data)
    effective: dict[str, Any] = dict(global_data)
    sources: dict[str, str] = {k: "global" for k in _flatten(global_data)}
    for top, value in local_data.items():
        if isinstance(value, dict) and isinstance(effective.get(top), dict):
            merged = dict(effective[top])
            merged.update(value)
            effective[top] = merged
        else:
            effective[top] = value
    for key, value in _flatten(local_data).items():
        sources[key] = "local"
    return ProfileView(effective=effective, sources=sources,
                       files=(global_path, local_path))


def _write(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        os.replace(path, path.with_suffix(path.suffix + ".bak"))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _restrict(tmp)
    os.replace(tmp, path)
    _restrict(path)


def save_profile(
    updates: Mapping[str, Any],
    scope: str = "global",
    project_dir: Path | None = None,
    home: Path | None = None,
) -> Path:
    """Apply dotted-key updates to one profile file, atomically, with a .bak."""
    if scope not in ("global", "local"):
        raise ProfileError(f"Scope necunoscut: {scope}. Valide: global, local")
    global_path, local_path = profile_paths(project_dir, home)
    path = global_path if scope == "global" else local_path
    data = _read(path)
    _validate_mapping(data)
    for key, value in updates.items():
        if "." not in key:
            if not isinstance(value, dict):
                raise ProfileError(f"Cheia {key} trebuie să fie <grup>.<câmp> sau un obiect")
            pairs = {f"{key}.{leaf}": item for leaf, item in value.items()}
        else:
            pairs = {key: value}
        for dotted, item in pairs.items():
            top, leaf = _validate_key(dotted, item)
            data.setdefault(top, {})[leaf] = item
    _validate_mapping(data)
    _write(path, data)
    return path


def clear_profile(
    scope: str = "global",
    project_dir: Path | None = None,
    home: Path | None = None,
) -> Path | None:
    """Remove one profile file (a .bak is kept)."""
    if scope not in ("global", "local"):
        raise ProfileError(f"Scope necunoscut: {scope}. Valide: global, local")
    global_path, local_path = profile_paths(project_dir, home)
    path = global_path if scope == "global" else local_path
    if not path.exists():
        return None
    os.replace(path, path.with_suffix(path.suffix + ".bak"))
    return path
