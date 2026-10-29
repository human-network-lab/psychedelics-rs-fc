"""Clean the raw participant scheduling spreadsheet into config/participants.tsv.

The source spreadsheet is a scheduling sheet, not a clean participant table:
one row per time slot (including empty slots and no-shows), summary/aggregate
rows mixed in, and rows for participants excluded during the original study
(see docs/decisions/007_participant_exclusions.md). A row only counts as a
real, included participant if its Group is cleanly "Users" or "Non-users" —
excluded participants have that field annotated (e.g. "Users (nie wchodzi do
analizy)") or blank, which this filter drops naturally.
"""

from __future__ import annotations

import pandas as pd

GROUP_MAP = {"Users": "users", "Non-users": "nonusers"}
SEX_MAP = {"Male": "M", "Female": "F"}


def clean_participants(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a clean sub/group/age/sex table from the raw scheduling sheet."""
    df = raw[raw["Group"].isin(GROUP_MAP)].copy()

    df["sub"] = "sub-" + df["Sub_id"].astype(str).str.extract(r"(\d+)")[0].str.zfill(2)
    df["group"] = df["Group"].map(GROUP_MAP)
    df["sex"] = df["Gender"].map(SEX_MAP)
    df["age"] = pd.to_numeric(df["Age"], errors="coerce")

    return df[["sub", "group", "age", "sex"]].reset_index(drop=True)


def build_analysis_cohort(
    participants: pd.DataFrame, motion_summary: pd.DataFrame, exclude: list[str]
) -> pd.DataFrame:
    """Analysis cohort: participants minus exclusions, with mean FD attached.

    Parameters
    ----------
    participants : pd.DataFrame
        config/participants.tsv (``sub``, ``group``, ``age``, ``sex``).
    motion_summary : pd.DataFrame
        outputs/qc/motion_summary.tsv (needs ``sub`` and ``mean_fd``).
    exclude : list of str
        ``subjects.exclude`` from config.yaml.

    Returns
    -------
    pd.DataFrame
        ``sub``, ``group``, ``age``, ``sex``, ``mean_fd`` for included
        subjects, sorted by ``sub``.

    Raises
    ------
    ValueError
        If an excluded ID is not a known participant, or an included subject
        has no mean FD.
    """
    unknown = set(exclude) - set(participants["sub"])
    if unknown:
        raise ValueError(f"subjects.exclude lists unknown subjects: {sorted(unknown)}")

    cohort = participants[~participants["sub"].isin(exclude)].merge(
        motion_summary[["sub", "mean_fd"]], on="sub", how="left"
    )
    missing_fd = cohort.loc[cohort["mean_fd"].isna(), "sub"].tolist()
    if missing_fd:
        raise ValueError(f"no mean FD for: {missing_fd} (run scripts/qc/20 first)")
    return cohort.sort_values("sub").reset_index(drop=True)
