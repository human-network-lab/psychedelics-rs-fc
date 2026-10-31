"""Load config/config.yaml — the single source of paths and parameters (see CLAUDE.md)."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

CONFIG_ENV_VAR = "PSYCHEDELICS_RS_FC_CONFIG"


def _find_repo_root(start: Path) -> Path:
    for parent in (start, *start.parents):
        if (parent / "pyproject.toml").exists():
            return parent
    raise FileNotFoundError(
        f"could not locate repo root (no pyproject.toml) above {start}"
    )


def load_config(path: Path | str | None = None) -> dict:
    """Load the analysis config.

    Resolution order: the ``path`` argument; the ``PSYCHEDELICS_RS_FC_CONFIG``
    environment variable (e.g. ``config/config_fd03.yaml`` for the FD 0.3 mm
    sensitivity run, docs/decisions/003); otherwise
    ``<repo_root>/config/config.yaml``.
    """
    if path is None:
        path = os.environ.get(CONFIG_ENV_VAR) or (
            _find_repo_root(Path(__file__).resolve()) / "config" / "config.yaml"
        )
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found — copy config/config.template.yaml to config/config.yaml "
            "and fill in your local paths"
        )
    with path.open() as f:
        return yaml.safe_load(f)
