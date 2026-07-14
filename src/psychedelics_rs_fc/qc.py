"""Motion QC summary statistics (preregistration §4.1, "Motion QC" section)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def mean_framewise_displacement(framewise_displacement: pd.Series) -> float:
    """Mean FD across the run, ignoring the undefined first-volume NaN."""
    return float(framewise_displacement.dropna().mean())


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
