"""Load config/config.yaml — the single source of paths and parameters (see CLAUDE.md)."""

from __future__ import annotations

from pathlib import Path

import yaml


def _find_repo_root(start: Path) -> Path:
    for parent in (start, *start.parents):
        if (parent / "pyproject.toml").exists():
            return parent
    raise FileNotFoundError(f"could not locate repo root (no pyproject.toml) above {start}")


def load_config(path: Path | str | None = None) -> dict:
    """Load the analysis config. Defaults to <repo_root>/config/config.yaml."""
    if path is None:
        path = _find_repo_root(Path(__file__).resolve()) / "config" / "config.yaml"
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found — copy config/config.template.yaml to config/config.yaml "
            "and fill in your local paths"
        )
    with path.open() as f:
        return yaml.safe_load(f)
