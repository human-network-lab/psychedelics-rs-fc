"""Filenames (docs/naming.md) and the readers and writers of the tabular outputs.

Always use make_filename to build output paths — never construct filenames
with f-strings in scripts (see docs/naming.md). Scripts read per-subject
tables with `read_fc`, `read_timeseries`, `read_seed_fc` and `read_values`,
and write group-level tables with `write_table`.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# fMRIPrep 24.0.1 resting-state files, after the subject prefix ("sub-01_").
BOLD_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
MASK_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-brain_mask.nii.gz"
RAW_CONFOUNDS_SUFFIX = "task-rest_desc-confounds_timeseries.tsv"


def find_subjects(fmriprep_dir: Path, subject: str | None = None) -> list[Path]:
    """List subject folders in an fMRIPrep derivatives directory.

    Parameters
    ----------
    fmriprep_dir : Path
        fMRIPrep output folder (``paths.fmriprep`` in config.yaml).
    subject : str or None, optional
        One subject (e.g. ``"sub-01"``); None lists every ``sub-*`` folder.

    Returns
    -------
    list of Path
        Subject folders, sorted by name.
    """
    if subject:
        return [fmriprep_dir / subject]
    return sorted(
        p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-")
    )


def make_filename(
    sub: str | int | None = None,
    task: str | None = "rest",
    seed: str | None = None,
    atlas: str | None = None,
    metric: str | None = None,
    desc: str | None = None,
    suffix: str = "",
    ext: str = "tsv",
) -> str:
    """Build a filename per docs/naming.md.

    Parameters
    ----------
    sub : subject identifier (e.g. "7", "007", "sub-007", or 7). Zero-padded
        to 3 digits. Omit (None) for group-level outputs ("group_...").
    task : task label, or None to omit the task entity (group-level outputs).
    seed, atlas, metric, desc : optional BIDS entities, included in that order.
    suffix : trailing filename suffix (e.g. "timeseries", "fc", "seedfc", "stats").
    ext : file extension, without the leading dot.
    """
    if sub is not None:
        sub_str = str(sub)
        sub_str = sub_str.removeprefix("sub-")
        entities = [f"sub-{int(sub_str):03d}"]
    else:
        entities = ["group"]

    if task is not None:
        entities.append(f"task-{task}")
    if seed is not None:
        entities.append(f"seed-{seed}")
    if atlas is not None:
        entities.append(f"atlas-{atlas}")
    if metric is not None:
        entities.append(f"metric-{metric}")
    if desc is not None:
        entities.append(f"desc-{desc}")

    name = "_".join(entities)
    if suffix:
        name = f"{name}_{suffix}"
    return f"{name}.{ext}"


def read_fc(
    outputs_dir: Path, sub: str, atlas: str, metric: str = "pearson"
) -> pd.DataFrame:
    """Parcel-by-parcel FC matrix of one subject (``outputs/fc``), parcels as index and columns."""
    name = make_filename(sub=sub, atlas=atlas, metric=metric, suffix="fc")
    return pd.read_csv(outputs_dir / "fc" / name, sep="\t", index_col=0)


def read_timeseries(outputs_dir: Path, sub: str, atlas: str) -> pd.DataFrame:
    """Parcel time series of one subject (``outputs/timeseries``), one column per parcel."""
    name = make_filename(sub=sub, atlas=atlas, suffix="timeseries")
    return pd.read_csv(outputs_dir / "timeseries" / name, sep="\t")


def read_seed_fc(
    outputs_dir: Path, sub: str, seed: str, atlas: str, metric: str = "pearson"
) -> pd.DataFrame:
    """Seed-to-target FC of one subject and seed (``outputs/seed_fc``), targets as index."""
    name = make_filename(
        sub=sub, seed=seed, atlas=atlas, metric=metric, suffix="seedfc"
    )
    return pd.read_csv(outputs_dir / "seed_fc" / name, sep="\t", index_col="target")


def read_values(folder: Path, desc: str) -> pd.DataFrame:
    """Per-subject values of one analysis: ``group_desc-<desc>_values.tsv`` in ``folder``."""
    name = make_filename(task=None, desc=desc, suffix="values")
    return pd.read_csv(folder / name, sep="\t")


def write_table(
    table: pd.DataFrame, out_dir: Path, index: bool = True, **entities: str
) -> Path:
    """Write a group-level table named by `make_filename`, say so, return the path.

    Parameters
    ----------
    table : pd.DataFrame
        Per-subject values (``index=False``) or a results table whose index is
        the outcome (``index=True``, the default).
    out_dir : Path
        Folder of the file.
    index : bool, optional
        Write the index as the first column.
    **entities
        Filename entities of `make_filename` (``desc``, ``suffix``, ``seed``,
        ...); the subject and task entities are left out (``group_...``).

    Returns
    -------
    Path
        The file written.
    """
    path = out_dir / make_filename(task=None, **entities)
    table.to_csv(path, sep="\t", index=index)
    print(f"wrote {path}")
    return path


# Folders that depend only on the FD threshold (denoising, timeseries, FC);
# a variant with the same threshold as another run reuses them.
UPSTREAM_FOLDERS = (
    "confounds",
    "cleaned",
    "timeseries",
    "fc",
    "seed_timeseries",
    "seed_fc",
)


def link_upstream(
    outputs_dir: Path, upstream_dir: Path, folders: tuple[str, ...] = UPSTREAM_FOLDERS
) -> list[Path]:
    """Symlink the threshold-dependent folders of ``upstream_dir`` into ``outputs_dir``.

    Parameters
    ----------
    outputs_dir : Path
        Output folder of the variant (created if missing).
    upstream_dir : Path
        Output folder of a run with the same FD threshold.
    folders : tuple of str
        Folders to link, by default all of `UPSTREAM_FOLDERS`; a variant that
        recomputes the FC links only the denoising (docs/decisions/019).

    Returns
    -------
    list of Path
        The links, one per folder in ``folders``.

    Raises
    ------
    FileNotFoundError
        If an upstream folder does not exist.
    FileExistsError
        If ``outputs_dir`` already holds a real folder (not a link) of that name.
    ValueError
        If the two folders are not siblings (links are relative, ``../<upstream>``).
    """
    if outputs_dir.absolute().parent != upstream_dir.absolute().parent:
        raise ValueError(f"{outputs_dir} and {upstream_dir} must share a parent folder")
    outputs_dir.mkdir(parents=True, exist_ok=True)
    links = []
    for name in folders:
        source = upstream_dir / name
        if not source.is_dir():
            raise FileNotFoundError(
                f"{source} not found — run the upstream pipeline first"
            )
        link = outputs_dir / name
        if link.exists() and not link.is_symlink():
            raise FileExistsError(f"{link} is a real folder, not a link — not replaced")
        if link.is_symlink():
            link.unlink()
        link.symlink_to(Path("..") / upstream_dir.name / name)
        links.append(link)
    return links
