import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.fc import compute_fc_matrix


def test_compute_fc_matrix_matches_manual_fisher_z():
    rng = np.random.default_rng(0)
    timeseries = pd.DataFrame(
        {
            "a": rng.standard_normal(50),
            "b": rng.standard_normal(50),
            "c": rng.standard_normal(50),
        }
    )

    fc = compute_fc_matrix(timeseries)
    pearson_r = timeseries.corr(method="pearson")

    for i in ("a", "b", "c"):
        for j in ("a", "b", "c"):
            if i == j:
                assert np.isnan(fc.loc[i, j])
            else:
                assert fc.loc[i, j] == pytest.approx(np.arctanh(pearson_r.loc[i, j]))


def test_compute_fc_matrix_symmetric():
    rng = np.random.default_rng(1)
    timeseries = pd.DataFrame(
        {"a": rng.standard_normal(50), "b": rng.standard_normal(50)}
    )

    fc = compute_fc_matrix(timeseries)

    assert fc.loc["a", "b"] == pytest.approx(fc.loc["b", "a"])
