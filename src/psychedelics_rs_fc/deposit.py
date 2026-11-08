"""Derived data for a public deposit: which output files go in and how they are packed.

The deposit keeps the layout of the analysis repository (``outputs/``,
``outputs_<variant>/``, ``config/``), so the manuscript scripts
(``manuscript/make_numbers.py``, ``manuscript/supplement/make_tables.py``)
read it as they read the repository. From the primary outputs it takes the
participant-level connectivity (parcel and seed matrices) and every
group-level table and map; from the sensitivity variants only the tables.
Images and time series of single participants (``cleaned/``,
``timeseries/``, ``seed_timeseries/``, ``seed_voxel/``) stay out.

Files that state a participant's group, age or sex form a separate tier,
added only on request, because sharing them is a decision of the team.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.manifest import manifest_rows

PRIMARY = "outputs"
VARIANT_PREFIX = "outputs_"
# Folders of the primary outputs that go in, and the file types kept there
PRIMARY_FOLDERS = ("fc", "seed_fc", "confirmatory", "exploratory", "qc", "reporting")
PRIMARY_SUFFIXES = (".tsv", ".json", ".nii.gz")
# Sensitivity variants: tables only (their matrices repeat the primary ones)
VARIANT_FOLDERS = ("confirmatory", "exploratory", "qc", "reporting")
VARIANT_SUFFIXES = (".tsv", ".json")
PROVENANCE = "provenance.json"
# Per-participant group, age or sex
PARTICIPANT_FILES = ("config/participants.tsv",)
PARTICIPANT_NAMES = ("motion_matched_sample.tsv",)
# Fixed time stamp of the archive entries, so the same files give the same archive
ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def _has_suffix(path: Path, suffixes: tuple[str, ...]) -> bool:
    return path.name.endswith(suffixes) and not path.name.startswith(".")


def is_participant_file(relative: Path) -> bool:
    """Whether a deposit path states a participant's group, age or sex."""
    return (
        relative.as_posix() in PARTICIPANT_FILES or relative.name in PARTICIPANT_NAMES
    )


def select_files(root: Path, with_participants: bool = False) -> list[Path]:
    """Output files of the analysis repository that go into the deposit.

    Parameters
    ----------
    root : Path
        Root of the analysis repository.
    with_participants : bool
        Also take the files that state each participant's group, age or sex
        (``config/participants.tsv``, ``qc/motion_matched_sample.tsv``).

    Returns
    -------
    list of Path
        Absolute paths, sorted.

    Raises
    ------
    FileNotFoundError
        If the primary outputs folder does not exist.
    """
    primary = root / PRIMARY
    if not primary.is_dir():
        raise FileNotFoundError(f"outputs folder not found: {primary}")
    sources = [(primary, PRIMARY_FOLDERS, PRIMARY_SUFFIXES)]
    sources += [
        (folder, VARIANT_FOLDERS, VARIANT_SUFFIXES)
        for folder in sorted(root.glob(f"{VARIANT_PREFIX}*"))
        if folder.is_dir()
    ]
    files = []
    for outputs, folders, suffixes in sources:
        files += [outputs / PROVENANCE] if (outputs / PROVENANCE).is_file() else []
        for name in folders:
            files += [
                path
                for path in (outputs / name).rglob("*")
                if path.is_file() and _has_suffix(path, suffixes)
            ]
    files += [root / name for name in PARTICIPANT_FILES if (root / name).is_file()]
    if not with_participants:
        files = [
            path for path in files if not is_participant_file(path.relative_to(root))
        ]
    return sorted(files)


def copy_files(root: Path, files: list[Path], out_dir: Path) -> pd.DataFrame:
    """Copy files to ``out_dir`` under their paths relative to ``root``.

    Parameters
    ----------
    root : Path
        Root of the analysis repository.
    files : list of Path
        Files under ``root`` (from :func:`select_files`).
    out_dir : Path
        Deposit folder; must not exist yet, so no earlier file is left in it.

    Returns
    -------
    pd.DataFrame
        Manifest of the copies (``manifest.MANIFEST_COLUMNS``); ``source`` is
        the top folder (``outputs``, ``outputs_fd05``, ``config``).

    Raises
    ------
    FileExistsError
        If ``out_dir`` exists.
    """
    if out_dir.exists():
        raise FileExistsError(f"deposit folder exists, remove it first: {out_dir}")
    copies = []
    for path in files:
        target = out_dir / path.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        copies.append(target)
    manifest = manifest_rows("", out_dir, copies)
    manifest["source"] = manifest["path"].str.split("/").str[0]
    return manifest


def write_zip(folder: Path, zip_path: Path) -> Path:
    """Pack ``folder`` into ``zip_path`` with fixed entry times and order.

    Parameters
    ----------
    folder : Path
        Folder to pack; entries are named relative to its parent, so the
        archive unpacks into one folder of the same name.
    zip_path : Path
        Archive to write.

    Returns
    -------
    Path
        The archive.
    """
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(folder.parent).as_posix(), ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return zip_path
