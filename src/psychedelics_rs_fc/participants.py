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

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from psychedelics_rs_fc.config import load_config, output_dir, repo_root
from psychedelics_rs_fc.io import read_values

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
    """Behavioural variables for E3-E4 from the Orłowski et al. (2026) OSF table.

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


# Variables on which the original study matched the groups (Orłowski et al.,
# 2026), for Table 1: education and residence as one binary each, alcohol and
# cannabis screening scores, lifetime use of the commonest other substances.
MATCHING_COLUMNS = {
    "AUDIT.C_Sum": "audit_c",
    "CUDIT.R_Sum": "cudit_r",
    "Stims_lt": "stimulants_lifetime",
    "Emps_lt": "empathogens_lifetime",
    "Diss_lt": "dissociatives_lifetime",
}


def load_matching(raw: pd.DataFrame) -> pd.DataFrame:
    """Matching variables of the original study from the OSF table.

    Parameters
    ----------
    raw : pd.DataFrame
        ``participants_data_final.csv`` (OSF 46gmu), as in `load_behaviour`.

    Returns
    -------
    pd.DataFrame
        ``sub``, ``higher_education`` (bachelor's degree or higher),
        ``large_city`` (city over 500,000 inhabitants) and the columns of
        ``MATCHING_COLUMNS`` under their new names.
    """
    missing = ({"Sub_id", "education", "residence"} | set(MATCHING_COLUMNS)) - set(
        raw.columns
    )
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    matching = raw[list(MATCHING_COLUMNS)].rename(columns=MATCHING_COLUMNS)
    matching.insert(
        0, "large_city", raw["residence"].str.startswith("City—population over 500K")
    )
    matching.insert(0, "higher_education", raw["education"] != "Secondary")
    matching.insert(0, "sub", raw["Sub_id"].map(lambda n: f"sub-{int(n):02d}"))
    return matching.reset_index(drop=True)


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


def load_cohort(config: dict | None = None, behaviour: bool = False) -> pd.DataFrame:
    """Analysis cohort of the active config (participants, mean FD, exclusions).

    `build_analysis_cohort` on ``subjects.file`` and the motion summary of
    ``paths.outputs`` (both counted from the repository root when relative),
    minus ``subjects.exclude``. With ``behaviour=True`` the questionnaire
    variables of ``subjects.behaviour_csv`` are merged in (`load_behaviour`
    and `load_matching`; left join, so a participant without a questionnaire row keeps NaN).

    Parameters
    ----------
    config : dict or None, optional
        Loaded config; None loads the active one (`config.load_config`).
    behaviour : bool, optional
        Merge the behavioural variables.

    Returns
    -------
    pd.DataFrame
        One row per included participant, sorted by ``sub``.
    """
    config = config or load_config()
    cohort = build_analysis_cohort(
        pd.read_csv(repo_root() / config["subjects"]["file"], sep="\t"),
        pd.read_csv(output_dir(config) / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    if behaviour:
        raw = pd.read_csv(config["subjects"]["behaviour_csv"])
        for table in (load_behaviour(raw), load_matching(raw)):
            cohort = cohort.merge(table, on="sub", how="left")
    return cohort


def load_cohort_values(
    config: dict, inputs: dict[str, list[str]], behaviour: bool = True
) -> pd.DataFrame:
    """Cohort merged with chosen per-subject values of earlier analyses.

    Parameters
    ----------
    config : dict
        Loaded config.
    inputs : dict
        Folder under ``paths.outputs`` -> columns to take from its values
        file (``group_desc-<prefix>_values.tsv``, the prefix being the folder
        name up to its first underscore), e.g.
        ``{"confirmatory/h1_within_dmn": ["h1a"]}``.
    behaviour : bool, optional
        Merge the behavioural variables as in `load_cohort`.

    Returns
    -------
    pd.DataFrame
        `load_cohort` plus the requested columns (inner join on ``sub``).
    """
    data = load_cohort(config, behaviour=behaviour)
    outputs = output_dir(config)
    for folder, columns in inputs.items():
        values = read_values(outputs / folder, Path(folder).name.split("_")[0])
        data = data.merge(values[["sub", *columns]], on="sub")
    return data


# Table 1 rows: (column, summary, test). Summaries: "count" (n per group), "f_m"
# (women / men), "mean_sd", "median_iqr". Tests: "welch" (Welch's t-test), "chi2"
# (chi-square on the group-by-category counts), "mwu" (Mann-Whitney U) or None;
# "n_true" counts the participants for whom a binary column is true. Psychedelic
# use is 0 for non-users by design and PIQ was given to users only, so they
# have no test.
SAMPLE_ROWS = [
    ("n", "count", None),
    ("age", "mean_sd", "welch"),
    ("sex", "f_m", "chi2"),
    ("higher_education", "n_true", "chi2"),
    ("large_city", "n_true", "chi2"),
    ("audit_c", "median_iqr", "mwu"),
    ("cudit_r", "median_iqr", "mwu"),
    ("mean_fd", "mean_sd", "welch"),
    ("n_flagged", "mean_sd", "welch"),
    ("flagged_pct", "mean_sd", "welch"),
    ("dof_eff", "median_iqr", "mwu"),  # effective temporal dof, descriptive
    ("lifetime_psychedelics", "median_iqr", None),
    ("lastyear_psychedelics", "median_iqr", None),
    ("stimulants_lifetime", "median_iqr", "mwu"),
    ("empathogens_lifetime", "median_iqr", "mwu"),
    ("dissociatives_lifetime", "median_iqr", "mwu"),
    ("meditation_hours", "median_iqr", "mwu"),
    ("piq_amp", "mean_sd", None),
    ("piq_gap", "mean_sd", None),
    ("pers_pos", "median_iqr", "mwu"),
    ("pers_neg", "median_iqr", "mwu"),
]


def sample_characteristics(data: pd.DataFrame) -> pd.DataFrame:
    """Sample characteristics by group (Table 1), unrounded.

    Parameters
    ----------
    data : pd.DataFrame
        One row per participant of the analysis cohort: ``group`` and the
        columns named in ``SAMPLE_ROWS`` (``sex`` as F/M, ``flagged_pct`` in
        percent).

    Returns
    -------
    pd.DataFrame
        One row per entry of ``SAMPLE_ROWS``: ``variable``, ``summary``,
        ``users_a``, ``users_b``, ``nonusers_a``, ``nonusers_b``, ``p`` and
        ``test``. ``_a``/``_b`` are mean and SD, median and interquartile
        range, women and men, or a count and nothing; NaN where a group has no
        values or a row has no test.
    """
    groups = {g: data[data["group"] == g] for g in ("users", "nonusers")}
    rows = []
    for column, summary, test in SAMPLE_ROWS:
        row = {"variable": column, "summary": summary}
        values = {}
        for g, part in groups.items():
            if summary == "count":
                a, b = len(part), np.nan
            elif summary == "f_m":
                a, b = (part["sex"] == "F").sum(), (part["sex"] == "M").sum()
            elif summary == "n_true":
                a, b = part[column].astype(bool).sum(), np.nan
            else:
                x = part[column].dropna()
                values[g] = x
                if x.empty:
                    a = b = np.nan
                elif summary == "mean_sd":
                    a, b = x.mean(), x.std(ddof=1)
                else:
                    q1, q3 = x.quantile([0.25, 0.75])
                    a, b = x.median(), q3 - q1
            row[f"{g}_a"], row[f"{g}_b"] = a, b
        if test == "welch":
            p = stats.ttest_ind(
                values["users"], values["nonusers"], equal_var=False
            ).pvalue
        elif test == "mwu":
            p = stats.mannwhitneyu(values["users"], values["nonusers"]).pvalue
        elif test == "chi2":
            p = stats.chi2_contingency(pd.crosstab(data["group"], data[column])).pvalue
        else:
            p = np.nan
        rows.append({**row, "p": float(p), "test": test or ""})
    return pd.DataFrame(rows)
