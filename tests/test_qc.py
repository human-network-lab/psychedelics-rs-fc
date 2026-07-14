import numpy as np
import pandas as pd
import pytest
from scipy import stats

from psychedelics_rs_fc.qc import (
    compute_qcfc,
    mean_framewise_displacement,
    qcfc_distance_correlation,
    qcfc_significant_fraction,
)


def test_mean_framewise_displacement_ignores_leading_nan():
    fd = pd.Series([np.nan, 0.1, 0.2, 0.3])

    assert mean_framewise_displacement(fd) == pytest.approx(0.2)


def test_mean_framewise_displacement_no_nan():
    fd = pd.Series([0.1, 0.2, 0.3])

    assert mean_framewise_displacement(fd) == pytest.approx((0.1 + 0.2 + 0.3) / 3)


def _make_fc_matrices(fd_values, target_edge=(0, 1), target_corr_strength=3.0, n_parcels=4, seed=0):
    """Fake FC matrices: one edge built to correlate strongly with fd_values,
    all other edges independent noise (uncorrelated with FD)."""
    rng = np.random.default_rng(seed)
    n_subjects = len(fd_values)
    labels = [f"p{i}" for i in range(n_parcels)]
    subjects = [f"sub-{i:02d}" for i in range(n_subjects)]

    iu = np.triu_indices(n_parcels, k=1)
    n_edges = len(iu[0])
    target_idx = next(k for k, (i, j) in enumerate(zip(*iu)) if (i, j) == target_edge)

    edge_values = rng.standard_normal((n_subjects, n_edges))
    edge_values[:, target_idx] = fd_values * target_corr_strength + rng.standard_normal(n_subjects) * 0.05

    fc_matrices = {}
    for s, sub in enumerate(subjects):
        mat = np.full((n_parcels, n_parcels), np.nan)
        mat[iu] = edge_values[s]
        mat[(iu[1], iu[0])] = edge_values[s]
        fc_matrices[sub] = pd.DataFrame(mat, index=labels, columns=labels)

    return fc_matrices, subjects


def test_compute_qcfc_matches_scipy_spearmanr():
    rng = np.random.default_rng(0)
    fd_values = rng.standard_normal(20)

    fc_matrices, subjects = _make_fc_matrices(fd_values, seed=0)
    mean_fd = pd.Series(fd_values, index=subjects)

    qcfc = compute_qcfc(fc_matrices, mean_fd)

    edge_01_values = np.array([fc_matrices[sub].loc["p0", "p1"] for sub in subjects])
    expected_r, _ = stats.spearmanr(edge_01_values, fd_values)

    assert qcfc.loc["p0", "p1"] == pytest.approx(expected_r, abs=1e-8)
    assert qcfc.loc["p1", "p0"] == pytest.approx(expected_r, abs=1e-8)


def test_compute_qcfc_diagonal_is_nan():
    rng = np.random.default_rng(1)
    fd_values = rng.standard_normal(10)

    fc_matrices, subjects = _make_fc_matrices(fd_values, seed=1)
    mean_fd = pd.Series(fd_values, index=subjects)

    qcfc = compute_qcfc(fc_matrices, mean_fd)

    for label in qcfc.columns:
        assert np.isnan(qcfc.loc[label, label])


def test_qcfc_significant_fraction_flags_strong_signal():
    rng = np.random.default_rng(3)
    n_subjects = 25
    fd_values = rng.standard_normal(n_subjects)

    fc_matrices, subjects = _make_fc_matrices(fd_values, target_edge=(0, 1), n_parcels=4, seed=3)
    mean_fd = pd.Series(fd_values, index=subjects)

    edge_01_values = np.array([fc_matrices[sub].loc["p0", "p1"] for sub in subjects])
    _, expected_p = stats.spearmanr(edge_01_values, fd_values)
    assert expected_p < 0.05  # sanity check on the synthetic setup itself

    qcfc = compute_qcfc(fc_matrices, mean_fd)
    frac = qcfc_significant_fraction(qcfc, n_subjects=n_subjects, alpha=0.05)

    assert frac > 0


def test_qcfc_distance_correlation_matches_scipy_pearsonr():
    labels = ["p0", "p1", "p2", "p3"]
    rng = np.random.default_rng(4)
    n = len(labels)

    qcfc_mat = np.full((n, n), np.nan)
    distance_mat = np.full((n, n), np.nan)
    iu = np.triu_indices(n, k=1)

    distance_values = rng.uniform(10, 100, size=len(iu[0]))
    qcfc_values = distance_values * 0.01 + rng.standard_normal(len(iu[0])) * 0.01

    qcfc_mat[iu] = qcfc_values
    qcfc_mat[(iu[1], iu[0])] = qcfc_values
    distance_mat[iu] = distance_values
    distance_mat[(iu[1], iu[0])] = distance_values

    qcfc_df = pd.DataFrame(qcfc_mat, index=labels, columns=labels)
    distance_df = pd.DataFrame(distance_mat, index=labels, columns=labels)

    r, p = qcfc_distance_correlation(qcfc_df, distance_df)
    expected_r, expected_p = stats.pearsonr(qcfc_values, distance_values)

    assert r == pytest.approx(expected_r)
    assert p == pytest.approx(expected_p)


def test_qcfc_distance_correlation_label_realignment():
    # distance matrix has a different row/column order than qcfc -- function
    # must realign by label, not assume matching order
    labels = ["p0", "p1", "p2"]
    qcfc_df = pd.DataFrame(
        [[np.nan, 0.5, 0.2], [0.5, np.nan, 0.1], [0.2, 0.1, np.nan]],
        index=labels,
        columns=labels,
    )
    distance_df = pd.DataFrame(
        [[np.nan, 5.0, 50.0], [5.0, np.nan, 20.0], [50.0, 20.0, np.nan]],
        index=["p2", "p1", "p0"],
        columns=["p2", "p1", "p0"],
    )

    r, _ = qcfc_distance_correlation(qcfc_df, distance_df)

    qcfc_edges = [0.5, 0.2, 0.1]  # (p0,p1), (p0,p2), (p1,p2)
    distance_edges = [20.0, 50.0, 5.0]  # (p0,p1)=20, (p0,p2)=50, (p1,p2)=5
    expected_r, _ = stats.pearsonr(qcfc_edges, distance_edges)

    assert r == pytest.approx(expected_r)
