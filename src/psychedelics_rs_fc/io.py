"""Filenames: fMRIPrep inputs and derivatives (docs/naming.md).

Always use make_filename to build output paths — never construct filenames
with f-strings in scripts (see docs/naming.md).
"""

from __future__ import annotations

from pathlib import Path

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
        if sub_str.startswith("sub-"):
            sub_str = sub_str[len("sub-") :]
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
