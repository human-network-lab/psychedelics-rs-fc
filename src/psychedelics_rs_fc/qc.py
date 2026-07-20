"""Motion QC summary statistics (preregistration §4.1, "Motion QC" section)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pingouin as pg
from scipy import stats


def mean_framewise_displacement(framewise_displacement: pd.Series) -> float:
    """Mean FD across the run, ignoring the undefined first-volume NaN."""
    return float(framewise_displacement.dropna().mean())


def max_framewise_displacement(framewise_displacement: pd.Series) -> float:
    """Peak FD across the run, ignoring the undefined first-volume NaN.

    Post-hoc QC criterion (docs/decisions/008) — a rare but very large
    motion spike can pass the mean-FD and %-flagged-volumes checks while
    still being a data quality concern worth manual review.
    """
    return float(framewise_displacement.dropna().max())


def compute_qcfc(fc_matrices: dict[str, pd.DataFrame], mean_fd: pd.Series) -> pd.DataFrame:
    """Edge-wise Spearman correlation between FC and mean FD, across subjects.

    The standard QC-FC diagnostic (Power et al., 2014; Parkes et al., 2018):
    for each edge, correlate that edge's FC value across subjects with each
    subject's mean FD. Returns a symmetric parcel x parcel matrix of Spearman
    r values (the "QC-FC vector" in matrix form); diagonal is NaN.
    """
    subjects = list(fc_matrices.keys())
    labels = fc_matrices[subjects[0]].columns
    n_parcels = len(labels)

    fd = mean_fd.loc[subjects].to_numpy()
    stacked = np.stack([fc_matrices[sub].to_numpy() for sub in subjects])  # (n_subjects, P, P)

    iu = np.triu_indices(n_parcels, k=1)
    edge_values = stacked[:, iu[0], iu[1]]  # (n_subjects, n_edges), no NaN (diagonal excluded)

    ranked_edges = stats.rankdata(edge_values, axis=0)
    ranked_fd = stats.rankdata(fd)

    edges_centered = ranked_edges - ranked_edges.mean(axis=0)
    fd_centered = ranked_fd - ranked_fd.mean()

    numerator = edges_centered.T @ fd_centered
    denom = np.sqrt((edges_centered**2).sum(axis=0)) * np.sqrt((fd_centered**2).sum())
    edge_qcfc = numerator / denom

    qcfc = np.full((n_parcels, n_parcels), np.nan)
    qcfc[iu] = edge_qcfc
    qcfc[(iu[1], iu[0])] = edge_qcfc

    return pd.DataFrame(qcfc, index=labels, columns=labels)


def qcfc_significant_fraction(qcfc: pd.DataFrame, n_subjects: int, alpha: float = 0.05) -> float:
    """Fraction of off-diagonal edges with a significant (uncorrected) QC-FC correlation."""
    r = qcfc.to_numpy()
    iu = np.triu_indices_from(r, k=1)
    r_edges = r[iu]

    t_stat = r_edges * np.sqrt((n_subjects - 2) / (1 - r_edges**2))
    p_values = 2 * stats.t.sf(np.abs(t_stat), df=n_subjects - 2)

    return float(np.mean(p_values < alpha))


def qcfc_distance_correlation(qcfc: pd.DataFrame, distance: pd.DataFrame) -> tuple[float, float]:
    """Pearson correlation between the QC-FC vector and inter-parcel Euclidean
    distance (§4.1 Motion QC item 3; Parkes et al., 2018). Residual
    distance-dependence after cleaning shows up as a nonzero correlation here.
    """
    labels = qcfc.columns
    distance = distance.loc[labels, labels]

    iu = np.triu_indices(len(labels), k=1)
    qcfc_edges = qcfc.to_numpy()[iu]
    distance_edges = distance.to_numpy()[iu]

    r, p = stats.pearsonr(qcfc_edges, distance_edges)
    return float(r), float(p)


def welch_ttest_by_group(values: pd.Series, groups: pd.Series) -> dict:
    """Welch's t-test on values between the two groups in `groups` (§4.1 Motion QC item 2).

    Always uses Welch's (unequal-variance) correction, regardless of sample
    size or variance homogeneity, per the preregistration's explicit choice
    of test.
    """
    labels = sorted(groups.unique())
    if len(labels) != 2:
        raise ValueError(f"expected exactly 2 groups, got {labels}")
    group_a, group_b = labels

    x = values[groups == group_a]
    y = values[groups == group_b]
    result = pg.ttest(x, y, correction=True)

    return {
        "group_a": group_a,
        "group_b": group_b,
        "n_a": int(len(x)),
        "n_b": int(len(y)),
        "mean_a": float(x.mean()),
        "mean_b": float(y.mean()),
        "t": float(result["T"].iloc[0]),
        "dof": float(result["dof"].iloc[0]),
        "p": float(result["p_val"].iloc[0]),
    }


def motion_match_groups(
    mean_fd: pd.Series, groups: pd.Series, alpha: float = 0.05, min_group_size: int = 2
) -> tuple[list, pd.DataFrame]:
    """Iteratively drop the highest-FD subject from the higher-motion group
    until the between-group Welch's t-test on mean FD is no longer
    significant (§4.1 Motion QC item 2). Returns the retained subject IDs and
    a log of every iteration (including the final, non-significant one).
    """
    remaining = list(mean_fd.index)
    log_rows = []
    iteration = 0

    while True:
        current_fd = mean_fd.loc[remaining]
        current_groups = groups.loc[remaining]
        result = welch_ttest_by_group(current_fd, current_groups)

        row = {
            "iteration": iteration,
            "n_a": result["n_a"],
            "n_b": result["n_b"],
            "mean_fd_a": result["mean_a"],
            "mean_fd_b": result["mean_b"],
            "t": result["t"],
            "p": result["p"],
            "dropped_sub": None,
        }

        if result["p"] >= alpha:
            log_rows.append(row)
            break

        higher_motion_group = (
            result["group_a"] if result["mean_a"] > result["mean_b"] else result["group_b"]
        )
        if row[f"n_{'a' if higher_motion_group == result['group_a'] else 'b'}"] <= min_group_size:
            log_rows.append(row)
            break

        candidates = current_fd[current_groups == higher_motion_group]
        sub_to_drop = candidates.idxmax()

        row["dropped_sub"] = sub_to_drop
        log_rows.append(row)
        remaining.remove(sub_to_drop)
        iteration += 1

    return remaining, pd.DataFrame(log_rows)
