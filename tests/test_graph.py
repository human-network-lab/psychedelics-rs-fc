import bct
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.graph import (
    consensus_partition,
    graph_metrics,
    modularity,
    participation,
    positive_weights,
    proportional_threshold,
)


def two_block_graph(n_per_block=6, within=0.8, between=0.05, noise=0.02, seed=0):
    rng = np.random.default_rng(seed)
    n = 2 * n_per_block
    blocks = np.repeat([0, 1], n_per_block)
    w = np.where(np.equal.outer(blocks, blocks), within, between)
    w = w + rng.uniform(0, noise, size=(n, n))
    w = (w + w.T) / 2
    np.fill_diagonal(w, 0)
    return w, blocks


def test_positive_weights_zeroes_negatives_diagonal_and_nan():
    fc = pd.DataFrame([[np.nan, 0.5, -0.2], [0.5, np.nan, 0.1], [-0.2, 0.1, np.nan]])
    w = positive_weights(fc)
    assert np.array_equal(w, [[0, 0.5, 0], [0.5, 0, 0.1], [0, 0.1, 0]])


def test_positive_weights_rejects_non_square():
    with pytest.raises(ValueError):
        positive_weights(np.zeros((2, 3)))


def test_proportional_threshold_keeps_fraction_of_edges():
    w, _ = two_block_graph()
    kept = proportional_threshold(w, 0.1)
    n_edges = w.shape[0] * (w.shape[0] - 1) / 2
    assert np.count_nonzero(np.triu(kept)) == round(0.1 * n_edges)


def test_modularity_matches_bctpy_louvain():
    w, _ = two_block_graph()
    communities, q = bct.community_louvain(w, seed=1)
    assert modularity(w, communities) == pytest.approx(q)


def test_consensus_partition_recovers_blocks():
    w, blocks = two_block_graph()
    communities = consensus_partition(w, n_runs=20, seed=42)
    assert len(np.unique(communities)) == 2
    assert all(len(np.unique(communities[blocks == b])) == 1 for b in (0, 1))


def test_participation_is_zero_without_between_edges():
    w, blocks = two_block_graph(between=0, noise=0)
    assert np.allclose(participation(w, np.array(["a", "b"])[blocks]), 0)


def test_graph_metrics_keys_and_ranges():
    w, blocks = two_block_graph()
    metrics = graph_metrics(w, blocks, n_runs=10, seed=0)
    assert set(metrics) == {
        "modularity",
        "global_efficiency",
        "mean_strength",
        "participation",
    }
    assert 0 < metrics["modularity"] < 1
    assert 0 <= metrics["participation"] < 1
