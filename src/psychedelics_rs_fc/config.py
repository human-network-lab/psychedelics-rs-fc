"""Load config/config.yaml, the single source of paths and parameters (see CLAUDE.md).

Also the repository root, the absolute outputs folder of the active config and
the statistics settings in the form the group comparisons take them.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml

CONFIG_ENV_VAR = "PSYCHEDELICS_RS_FC_CONFIG"
BASE_KEY = "base"


def _find_repo_root(start: Path) -> Path:
    for parent in (start, *start.parents):
        if (parent / "pyproject.toml").exists():
            return parent
    raise FileNotFoundError(
        f"could not locate repo root (no pyproject.toml) above {start}"
    )


def merge_config(base: dict, overrides: dict) -> dict:
    """Recursive merge: values in ``overrides`` replace those in ``base``.

    Nested dicts are merged key by key; any other value (including lists,
    e.g. ``subjects.exclude``) replaces the base value as a whole.

    Parameters
    ----------
    base, overrides : dict
        Parsed config dictionaries.

    Returns
    -------
    dict
        New dictionary; the inputs are not modified.
    """
    merged = dict(base)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = merge_config(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: Path | str | None = None) -> dict:
    """Load the analysis config.

    Resolution order: the ``path`` argument; the ``PSYCHEDELICS_RS_FC_CONFIG``
    environment variable (e.g. ``config/variants/fd03.yaml`` for a
    sensitivity run, docs/decisions/011); otherwise
    ``<repo_root>/config/config.yaml``.

    A config with a top-level ``base`` key (path relative to the repo root)
    inherits every value of that file and overrides only the keys it lists;
    the committed sensitivity variants in ``config/variants/`` work this way.

    Raises
    ------
    FileNotFoundError
        If the config (or its base) does not exist.
    ValueError
        If configs inherit from each other in a cycle.
    """
    repo_root = _find_repo_root(Path(__file__).resolve())
    if path is None:
        path = os.environ.get(CONFIG_ENV_VAR) or repo_root / "config" / "config.yaml"
    return _load_with_base(Path(path), repo_root, seen=())


def _load_with_base(path: Path, repo_root: Path, seen: tuple[Path, ...]) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found — copy config/config.template.yaml to config/config.yaml "
            "and fill in your local paths"
        )
    resolved = path.resolve()
    if resolved in seen:
        raise ValueError(f"config inheritance cycle at {path}")
    with path.open() as f:
        config = yaml.safe_load(f) or {}
    base = config.pop(BASE_KEY, None)
    if base is None:
        return config
    base_path = Path(base)
    if not base_path.is_absolute():
        base_path = repo_root / base_path
    parent = _load_with_base(base_path, repo_root, (*seen, resolved))
    return merge_config(parent, config)


def repo_root() -> Path:
    """Repository root: the folder holding ``pyproject.toml``."""
    return _find_repo_root(Path(__file__).resolve())


def output_dir(config: dict | None = None) -> Path:
    """Absolute ``paths.outputs`` of the active config (a relative path counts from the repo root)."""
    config = config or load_config()
    path = Path(config["paths"]["outputs"])
    return path if path.is_absolute() else repo_root() / path


def stats_settings(config: dict) -> dict:
    """The ``statistics`` block as keyword arguments of the group comparisons.

    `stats.compare_groups` and `stats.compare_family` take the Bayes-factor
    prior widths, the SESOI, the number of permutations and the random seed;
    every script passes the config's values, so they are named once here
    (``compare_family(data, outcomes, COVARIATES, **stats_settings(config))``).

    Parameters
    ----------
    config : dict
        Loaded config with a ``statistics`` block.

    Returns
    -------
    dict
        ``prior_widths``, ``sesoi_d``, ``n_permutations``, ``random_seed``.
    """
    statistics = config["statistics"]
    return {
        "prior_widths": statistics["bf_prior_r"],
        "sesoi_d": statistics["sesoi_d"],
        "n_permutations": statistics["n_permutations"],
        "random_seed": statistics["random_seed"],
    }
