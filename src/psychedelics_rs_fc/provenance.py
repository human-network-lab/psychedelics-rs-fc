"""Provenance of a pipeline stage: code version, packages and config.

Run as ``python -m psychedelics_rs_fc.provenance STAGE`` at the end of a make
target; it adds an entry for STAGE to ``provenance.json`` in the outputs
folder of the active config, so every set of outputs records which commit,
package versions and configuration produced it.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import yaml

from psychedelics_rs_fc.config import BASE_KEY, CONFIG_ENV_VAR, load_config
from psychedelics_rs_fc.manifest import file_sha256

PACKAGES = [
    "numpy",
    "scipy",
    "pandas",
    "nibabel",
    "nilearn",
    "statsmodels",
    "pingouin",
    "bctpy",
    "matplotlib",
]
PROVENANCE_FILE = "provenance.json"


def git_state(repo: Path) -> dict:
    """Commit hash of ``repo`` and whether tracked files have local changes.

    Parameters
    ----------
    repo : Path
        Folder inside the git repository.

    Returns
    -------
    dict
        ``commit`` (full hash, or ``None`` outside git) and ``dirty`` (True if
        a tracked file differs from the commit).
    """

    def run(*args: str) -> str | None:
        result = subprocess.run(
            ["git", *args], cwd=repo, capture_output=True, text=True, check=False
        )
        return result.stdout.strip() if result.returncode == 0 else None

    commit = run("rev-parse", "HEAD")
    status = run("status", "--porcelain", "--untracked-files=no")
    return {"commit": commit, "dirty": bool(status)}


def package_versions(packages: list[str]) -> dict[str, str | None]:
    """Installed version of each package (``None`` if it is not installed)."""
    versions = {}
    for name in packages:
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return versions


def config_chain(path: Path, repo: Path) -> list[Path]:
    """The config file and the files it inherits from through ``base``.

    Parameters
    ----------
    path : Path
        Active config file.
    repo : Path
        Repository root (``base`` paths are relative to it).

    Returns
    -------
    list of Path
        Active file first, then each base in turn.
    """
    chain = [path]
    while True:
        base = (yaml.safe_load(chain[-1].read_text()) or {}).get(BASE_KEY)
        if base is None or len(chain) > 10:
            return chain
        base_path = Path(base)
        chain.append(base_path if base_path.is_absolute() else repo / base_path)


def stage_record(stage: str, repo: Path, config_path: Path) -> dict:
    """Provenance entry for one stage.

    Parameters
    ----------
    stage : str
        Name of the make target (e.g. ``"confirmatory"``).
    repo : Path
        Repository root.
    config_path : Path
        Active config file; it and the files it inherits from are recorded
        with their SHA-256.

    Returns
    -------
    dict
        Stage, UTC time, git state, Python and package versions, and the
        config files with their checksums.
    """
    return {
        "stage": stage,
        "finished_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "git": git_state(repo),
        "python": platform.python_version(),
        "packages": package_versions(PACKAGES),
        "config": [
            {"path": str(path), "sha256": file_sha256(path)}
            for path in config_chain(config_path, repo)
        ],
    }


def update_provenance(outputs_dir: Path, record: dict) -> Path:
    """Add or replace the entry for ``record["stage"]`` in provenance.json.

    Parameters
    ----------
    outputs_dir : Path
        Outputs folder of the active config.
    record : dict
        Entry from :func:`stage_record`.

    Returns
    -------
    Path
        The provenance file.
    """
    outputs_dir.mkdir(parents=True, exist_ok=True)
    path = outputs_dir / PROVENANCE_FILE
    entries = json.loads(path.read_text()) if path.exists() else {}
    entries[record["stage"]] = record
    path.write_text(json.dumps(entries, indent=2) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Record provenance of a stage.")
    parser.add_argument("stage", help="name of the make target that just finished")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    config_path = Path(
        os.environ.get(CONFIG_ENV_VAR) or repo / "config" / "config.yaml"
    )
    config = load_config(config_path)
    record = stage_record(args.stage, repo, config_path)
    path = update_provenance(Path(config["paths"]["outputs"]), record)
    print(f"provenance: {args.stage} -> {path}")


if __name__ == "__main__":
    main()
