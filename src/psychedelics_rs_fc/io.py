"""Filename construction following the BIDS-inspired convention in docs/naming.md.

Always use make_filename to build output paths — never construct filenames
with f-strings in scripts (see docs/naming.md).
"""

from __future__ import annotations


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
