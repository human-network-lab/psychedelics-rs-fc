import numpy as np
import pandas as pd
import pingouin as pg
import pytest
from scipy import stats

from psychedelics_rs_fc.qc import (
    compute_qcfc,
    effective_temporal_dof,
    max_framewise_displacement,
    mean_fc_fd_correlation,
    mean_fc_per_subject,
    mean_framewise_displacement,
    motion_match_groups,
    motion_rule_exclusions,
    qcfc_distance_correlation,
    qcfc_significant_fraction,
    welch_ttest_by_group,
)


def test_mean_framewise_displacement_ignores_leading_nan():
    fd = pd.Series([np.nan, 0.1, 0.2, 0.3])

    assert mean_framewise_displacement(fd) == pytest.approx(0.2)


def test_mean_framewise_displacement_no_nan():
    fd = pd.Series([0.1, 0.2, 0.3])

    assert mean_framewise_displacement(fd) == pytest.approx((0.1 + 0.2 + 0.3) / 3)


def test_max_framewise_displacement_ignores_leading_nan():
    fd = pd.Series([np.nan, 0.1, 5.2, 0.3])

    assert max_framewise_displacement(fd) == pytest.approx(5.2)


def _make_fc_matrices(
    fd_values, target_edge=(0, 1), target_corr_strength=3.0, n_parcels=4, seed=0
):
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
    edge_values[:, target_idx] = (
        fd_values * target_corr_strength + rng.standard_normal(n_subjects) * 0.05
    )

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

    fc_matrices, subjects = _make_fc_matrices(
        fd_values, target_edge=(0, 1), n_parcels=4, seed=3
    )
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


def test_welch_ttest_by_group_matches_pingouin():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1, 20)
    y = rng.normal(0.6, 1.5, 15)
    values = pd.Series(np.concatenate([x, y]))
    groups = pd.Series(["a"] * 20 + ["b"] * 15)

    result = welch_ttest_by_group(values, groups)
    expected = pg.ttest(x, y, correction=True)

    assert result["t"] == pytest.approx(expected["T"].iloc[0])
    assert result["p"] == pytest.approx(expected["p_val"].iloc[0])
    assert result["dof"] == pytest.approx(expected["dof"].iloc[0])
    assert result["n_a"] == 20
    assert result["n_b"] == 15


def test_welch_ttest_by_group_raises_on_wrong_group_count():
    values = pd.Series([1, 2, 3])
    groups = pd.Series(["a", "b", "c"])

    with pytest.raises(ValueError):
        welch_ttest_by_group(values, groups)


def test_motion_match_groups_converges_to_nonsignificant():
    rng = np.random.default_rng(0)
    n = 15
    subs_high = [f"sub-h{i:02d}" for i in range(n)]
    subs_low = [f"sub-l{i:02d}" for i in range(n)]

    fd_high = rng.normal(0.15, 0.03, n)
    fd_high[:3] += (
        0.3  # inject a few high-motion outliers to force initial significance
    )
    fd_low = rng.normal(0.10, 0.03, n)

    mean_fd = pd.Series(np.concatenate([fd_high, fd_low]), index=subs_high + subs_low)
    groups = pd.Series(["high"] * n + ["low"] * n, index=subs_high + subs_low)

    initial = welch_ttest_by_group(mean_fd, groups)
    assert initial["p"] < 0.05  # sanity check: synthetic setup starts out significant

    remaining, log = motion_match_groups(mean_fd, groups, alpha=0.05)

    assert len(remaining) < len(mean_fd)
    final = welch_ttest_by_group(mean_fd.loc[remaining], groups.loc[remaining])
    assert final["p"] >= 0.05
    assert log.iloc[-1]["p"] == pytest.approx(final["p"])
    assert pd.isna(log.iloc[-1]["dropped_sub"])

    dropped = log["dropped_sub"].dropna().tolist()
    assert len(set(dropped)) == len(dropped)  # no duplicate drops
    assert set(remaining) == set(mean_fd.index) - set(dropped)


def test_motion_match_groups_no_drop_if_already_matched():
    mean_fd = pd.Series(
        [0.10, 0.11, 0.09, 0.10, 0.10, 0.11, 0.09, 0.10],
        index=[f"sub-{i}" for i in range(8)],
    )
    groups = pd.Series(["a", "a", "a", "a", "b", "b", "b", "b"], index=mean_fd.index)

    remaining, log = motion_match_groups(mean_fd, groups, alpha=0.05)

    assert remaining == list(mean_fd.index)
    assert len(log) == 1
    assert pd.isna(log.iloc[0]["dropped_sub"])


def _small_fc(scale=1.0):
    labels = ["a", "b", "c"]
    values = (
        np.array([[np.nan, 0.2, 0.4], [0.2, np.nan, 0.6], [0.4, 0.6, np.nan]]) * scale
    )
    return pd.DataFrame(values, index=labels, columns=labels)


def test_mean_fc_per_subject_uses_each_edge_once_and_skips_diagonal():
    means = mean_fc_per_subject({"sub-01": _small_fc(), "sub-02": _small_fc(2.0)})

    assert list(means.index) == ["sub-01", "sub-02"]
    assert means["sub-01"] == pytest.approx((0.2 + 0.4 + 0.6) / 3)
    assert means["sub-02"] == pytest.approx(2 * (0.2 + 0.4 + 0.6) / 3)


def test_mean_fc_fd_correlation_matches_scipy_and_aligns_on_subject():
    mean_fc = pd.Series({"sub-01": 0.3, "sub-02": 0.5, "sub-03": 0.4, "sub-04": 0.6})
    mean_fd = pd.Series(
        {"sub-04": 0.2, "sub-03": 0.12, "sub-02": 0.15, "sub-01": 0.1, "sub-99": 9.0}
    )

    rho, p = mean_fc_fd_correlation(mean_fc, mean_fd)

    expected = stats.spearmanr([0.3, 0.5, 0.4, 0.6], [0.1, 0.15, 0.12, 0.2])
    assert rho == pytest.approx(expected.statistic)
    assert p == pytest.approx(expected.pvalue)


def test_mean_fc_fd_correlation_rejects_missing_fd():
    with pytest.raises(ValueError, match="no mean FD"):
        mean_fc_fd_correlation(
            pd.Series({"sub-01": 0.3, "sub-02": 0.4}), pd.Series({"sub-01": 0.1})
        )


def test_effective_temporal_dof_white_noise_without_filter():
    # only detrending (constant + linear) -> about n - 2 degrees of freedom
    confounds = pd.DataFrame({"zero": np.zeros(400)})
    dof = effective_temporal_dof(confounds, low_pass=None, t_r=1.0, seed=0)
    assert 360 < dof < 440


def test_effective_temporal_dof_drops_with_low_pass_and_spike_regressors():
    n = 500
    base = pd.DataFrame({"zero": np.zeros(n)})
    spikes = pd.DataFrame(
        {f"s{k}": (np.arange(n) == k * 5).astype(float) for k in range(80)}
    )
    filtered = effective_temporal_dof(base, low_pass=0.1, t_r=1.2, seed=0)
    with_spikes = effective_temporal_dof(
        pd.concat([base, spikes], axis=1), low_pass=0.1, t_r=1.2, seed=0
    )
    # passband 0-0.1 Hz of a 0.417 Hz Nyquist: roughly a quarter of the samples
    assert 0.15 * n < filtered < 0.35 * n
    assert with_spikes < 0.8 * filtered


def test_motion_rule_exclusions_counts_the_following_volume():
    # 10 volumes; FD above 0.3 at volumes 2 and 5 -> flagged 2, 3, 5, 6 (40%)
    high = pd.Series([np.nan, 0.1, 0.4, 0.1, 0.1, 0.4, 0.1, 0.1, 0.1, 0.1])
    low = pd.Series([np.nan] + [0.1] * 9)
    fd = {"sub-02": high, "sub-01": low}
    assert motion_rule_exclusions(fd, 0.3, 0.30) == ["sub-02"]
    assert motion_rule_exclusions(fd, 0.3, 0.40) == []  # 40% is not more than 40%
    assert motion_rule_exclusions(fd, 0.05, 0.30) == ["sub-01", "sub-02"]
