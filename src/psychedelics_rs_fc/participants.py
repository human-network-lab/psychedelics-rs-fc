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