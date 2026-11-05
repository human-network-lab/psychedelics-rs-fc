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


BEHAVIOUR_COLUMNS = {
    "lt_psychedelics": "lifetime_psychedelics",
    "ly_psychedelics": "lastyear_psychedelics",
    "Meditation_index": "meditation_hours",
    "PIQ_AMP": "piq_amp",
    "PIQ_GAP": "piq_gap",
    "PERS_Pos": "pers_pos",
    "PERS_Neg": "pers_neg",
}


def load_behaviour(raw: pd.DataFrame) -> pd.DataFrame:
    """Behavioural variables for E3-E4 from the Orłowski et al. (2025) OSF table.

    Parameters
    ----------
    raw : pd.DataFrame
        ``participants_data_final.csv`` (OSF 46gmu), one row per participant,
        numeric ``Sub_id`` matching the fMRIPrep subject folders.

    Returns
    -------
    pd.DataFrame
        ``sub`` (``sub-NN``) and the columns of ``BEHAVIOUR_COLUMNS`` under
        their new names. PIQ subscales are missing for non-users.

    Raises
    ------
    ValueError
        If a subject ID appears twice or a column is missing.
    """
    missing = ({"Sub_id"} | set(BEHAVIOUR_COLUMNS)) - set(raw.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if raw["Sub_id"].duplicated().any():
        raise ValueError("duplicate Sub_id in behavioural table")
    behaviour = raw[list(BEHAVIOUR_COLUMNS)].rename(columns=BEHAVIOUR_COLUMNS)
    behaviour.insert(0, "sub", raw["Sub_id"].map(lambda n: f"sub-{int(n):02d}"))
    return behaviour.reset_index(drop=True)


def build_analysis_cohort(
    participants: pd.DataFrame, motion_summary: pd.DataFrame, exclude: list[str]
) -> pd.DataFrame:
    """Analysis cohort: participants minus exclusions, with mean FD attached.

    Two exclusions are applied: the IDs in ``exclude`` (config
    ``subjects.exclude``) and subjects flagged ``excluded`` in the motion
    summary, i.e. more than 30 % flagged volumes (preregistered rule, §4.1;
    set by scripts/10_preprocessing/11_scrub_and_bandpass.py).

    Parameters
    ----------
    participants : pd.DataFrame
        config/participants.tsv (``sub``, ``group``, ``age``, ``sex``).
    motion_summary : pd.DataFrame
        outputs/qc/motion_summary.tsv (needs ``sub`` and ``mean_fd``; an
        ``excluded`` column, when present, removes the subjects marked True).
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

    motion_columns = ["sub", "mean_fd"]
    if "excluded" in motion_summary:
        motion_columns.append("excluded")
    cohort = participants[~participants["sub"].isin(exclude)].merge(
        motion_summary[motion_columns], on="sub", how="left"
    )
    if "excluded" in cohort:
        flagged = cohort["excluded"].fillna(False).astype(bool)
        cohort = cohort[~flagged].drop(columns="excluded")
    missing_fd = cohort.loc[cohort["mean_fd"].isna(), "sub"].tolist()
    if missing_fd:
        raise ValueError(
            f"no mean FD for: {missing_fd} (run scripts/30_qc/30_motion_summary.py first)"
        )
    return cohort.sort_values("sub").reset_index(drop=True)
