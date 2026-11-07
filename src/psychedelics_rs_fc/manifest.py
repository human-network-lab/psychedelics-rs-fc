"""Checksums of the input files, so that a copy of the data can be verified."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

MANIFEST_COLUMNS = ["source", "path", "bytes", "sha256"]


def file_sha256(path: Path, chunk_size: int = 1 << 20) -> str:
    """SHA-256 of a file, read in chunks.

    Parameters
    ----------
    path : Path
        File to hash.
    chunk_size : int
        Bytes read at a time.

    Returns
    -------
    str
        Hexadecimal digest.
    """
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_rows(source: str, root: Path, files: list[Path]) -> pd.DataFrame:
    """One manifest row per file: its path relative to ``root``, size and hash.

    Parameters
    ----------
    source : str
        Label of the input (e.g. ``"fmriprep"``, ``"behaviour"``).
    root : Path
        Folder the recorded paths are relative to, so the manifest does not
        depend on where the data are stored.
    files : list of Path
        Files under ``root``.

    Returns
    -------
    pd.DataFrame
        Columns ``MANIFEST_COLUMNS``, sorted by path.

    Raises
    ------
    FileNotFoundError
        If a listed file does not exist.
    """
    rows = []
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(f"input file not found: {path}")
        rows.append(
            {
                "source": source,
                "path": path.relative_to(root).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": file_sha256(path),
            }
        )
    return pd.DataFrame(rows, columns=MANIFEST_COLUMNS).sort_values(
        "path", ignore_index=True
    )


def compare_manifests(recorded: pd.DataFrame, current: pd.DataFrame) -> pd.DataFrame:
    """Files that are missing, extra or different in ``current``.

    Parameters
    ----------
    recorded, current : pd.DataFrame
        Manifests with columns ``MANIFEST_COLUMNS``.

    Returns
    -------
    pd.DataFrame
        Columns ``source``, ``path`` and ``status`` (``missing``, ``extra`` or
        ``changed``); empty when the two manifests match.
    """
    keys = ["source", "path"]
    merged = recorded.merge(
        current,
        on=keys,
        how="outer",
        suffixes=("_recorded", "_current"),
        indicator=True,
    )
    status = pd.Series("changed", index=merged.index)
    status[merged["_merge"] == "left_only"] = "missing"
    status[merged["_merge"] == "right_only"] = "extra"
    same = (merged["_merge"] == "both") & (
        merged["sha256_recorded"] == merged["sha256_current"]
    )
    merged["status"] = status
    return merged.loc[~same, [*keys, "status"]].reset_index(drop=True)
