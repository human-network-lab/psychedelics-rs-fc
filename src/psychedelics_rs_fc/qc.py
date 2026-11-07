"""Motion QC summary statistics (preregistration §4.1, "Motion QC" section)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pingouin as pg
from nilearn import signal
from scipy import stats

from psychedelics_rs_fc.confounds import build_spike_regressors, flagged_fraction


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


def compute_qcfc(
    fc_matrices: dict[str, pd.DataFrame], mean_fd: pd.Series
) -> pd.DataFrame:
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
    stacked = np.stack(
        [fc_matrices[sub].to_numpy() for sub in subjects]
    )  # (n_subjects, P, P)

    iu = np.triu_indices(n_parcels, k=1)
    edge_values = stacked[
        :, iu[0], iu[1]
    ]  # (n_subjects, n_edges), no NaN (diagonal excluded)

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


def qcfc_significant_fraction(
    qcfc: pd.DataFrame, n_subjects: int, alpha: float = 0.05
) -> float:
    """Fraction of off-diagonal edges with a significant (uncorrected) QC-FC correlation."""
    r = qcfc.to_numpy()
    iu = np.triu_indices_from(r, k=1)
    r_edges = r[iu]

    t_stat = r_edges * np.sqrt((n_subjects - 2) / (1 - r_edges**2))
    p_values = 2 * stats.t.sf(np.abs(t_stat), df=n_subjects - 2)

    return float(np.mean(p_values < alpha))


def qcfc_distance_correlation(
    qcfc: pd.DataFrame, distance: pd.DataFrame
) -> tuple[float, float]:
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


def mean_fc_per_subject(fc_matrices: dict[str, pd.DataFrame]) -> pd.Series:
    """Mean Fisher-z FC over all distinct edges (upper triangle), one value per subject.

    Parameters
    ----------
    fc_matrices : dict
        Subject ID -> parcel x parcel FC matrix (diagonal NaN, as written by
        ``fc.compute_fc_matrix``).

    Returns
    -------
    pd.Series
        Mean FC indexed by subject ID, in dict order.
    """
    means = {}
    for sub_id, fc in fc_matrices.items():
        values = fc.to_numpy()
        iu = np.triu_indices_from(values, k=1)
        means[sub_id] = float(np.nanmean(values[iu]))
    return pd.Series(means, name="mean_fc")


def mean_fc_fd_correlation(
    mean_fc: pd.Series, mean_fd: pd.Series
) -> tuple[float, float]:
    """Spearman correlation between participants' mean FC and mean FD (§4.1 item 1, literal).

    This is the preregistration's wording of the QC-FC criterion; the
    edge-wise QC-FC of `compute_qcfc` is the implemented diagnostic
    (docs/decisions/003). Both are reported.

    Parameters
    ----------
    mean_fc : pd.Series
        Output of `mean_fc_per_subject`, indexed by subject ID.
    mean_fd : pd.Series
        Mean FD indexed by subject ID; may contain extra subjects.

    Returns
    -------
    tuple of float
        Spearman rho and its p-value, over the subjects of ``mean_fc``.

    Raises
    ------
    ValueError
        If a subject in ``mean_fc`` has no mean FD.
    """
    missing = mean_fc.index.difference(mean_fd.index).tolist()
    if missing:
        raise ValueError(f"no mean FD for: {missing}")
    rho, p = stats.spearmanr(mean_fc.to_numpy(), mean_fd.loc[mean_fc.index].to_numpy())
    return float(rho), float(p)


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
        "n_a": len(x),
        "n_b": len(y),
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
            result["group_a"]
            if result["mean_a"] > result["mean_b"]
            else result["group_b"]
        )
        if (
            row[f"n_{'a' if higher_motion_group == result['group_a'] else 'b'}"]
            <= min_group_size
        ):
            log_rows.append(row)
            break

        candidates = current_fd[current_groups == higher_motion_group]
        sub_to_drop = candidates.idxmax()

        row["dropped_sub"] = sub_to_drop
        log_rows.append(row)
        remaining.remove(sub_to_drop)
        iteration += 1

    return remaining, pd.DataFrame(log_rows)


def effective_temporal_dof(
    confounds: pd.DataFrame,
    low_pass: float,
    t_r: float,
    n_series: int = 300,
    seed: int | None = None,
) -> float:
    """Effective temporal degrees of freedom left after denoising (descriptive QC).

    White-noise time series are cleaned exactly as the BOLD data
    (`denoise.clean_bold`: detrending, the subject's confound matrix
    including spike regressors, low-pass filter) and correlated with each
    other. Under the null the Fisher-z correlation has variance
    1 / (dof - 3), so dof = 1 / var(z) + 3. Low values mean that FC
    estimates for that subject rest on few independent samples.

    Parameters
    ----------
    confounds : pd.DataFrame
        The subject's full regressor matrix (volumes x regressors), as
        written by scripts/10_preprocessing/11_scrub_and_bandpass.py.
    low_pass : float
        Low-pass cutoff in Hz (``preprocessing.bandpass_high``).
    t_r : float
        Repetition time in seconds.
    n_series : int, optional
        Number of simulated noise series (pairs: n_series * (n_series - 1) / 2).
    seed : int or None, optional
        Seed for the noise generator.

    Returns
    -------
    float
        Effective degrees of freedom.
    """
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal((len(confounds), n_series))
    cleaned = signal.clean(
        noise,
        confounds=confounds.to_numpy(dtype=float),
        low_pass=low_pass,
        t_r=t_r,
        detrend=True,
        standardize=None,
    )
    r = np.corrcoef(cleaned.T)[np.triu_indices(n_series, k=1)]
    return float(1 / np.var(np.arctanh(r)) + 3)


def motion_rule_exclusions(
    framewise_displacement: dict[str, pd.Series],
    fd_threshold: float,
    max_fraction: float = 0.30,
) -> list[str]:
    """Participants the flagged-volume rule excludes at one FD threshold (§4.1).

    Volumes are flagged as in scripts/10_preprocessing/11_scrub_and_bandpass.py
    (FD above the threshold and the following volume), and a participant is
    excluded when more than ``max_fraction`` of their volumes are flagged.

    Parameters
    ----------
    framewise_displacement : dict of str to pd.Series
        FD per volume (fMRIPrep confounds) for each participant.
    fd_threshold : float
        FD threshold in mm.
    max_fraction : float, optional
        Largest admissible fraction of flagged volumes (default 0.30).

    Returns
    -------
    list of str
        Excluded participants, sorted.
    """
    return sorted(
        sub
        for sub, fd in framewise_displacement.items()
        if flagged_fraction(build_spike_regressors(fd, fd_threshold), len(fd))
        > max_fraction
    )
