"""Graph-theoretic measures on FC matrices (E1, E2; preregistration §4.5).

Graphs are weighted and undirected: Fisher-z FC with negative edges and the
diagonal set to zero (docs/decisions/014). Shortest-path measures use
lengths 1/w (bctpy). Community detection is Louvain with a consensus
partition; participation coefficients use the a priori Yeo network labels.
"""

from __future__ import annotations

import bct
import numpy as np
import pandas as pd


def positive_weights(fc: pd.DataFrame | np.ndarray) -> np.ndarray:
    """Weighted adjacency matrix from an FC matrix: negatives, diagonal, NaN -> 0.

    Parameters
    ----------
    fc : pd.DataFrame or np.ndarray
        Square, symmetric Fisher-z FC matrix (NaN on the diagonal is allowed).

    Returns
    -------
    np.ndarray
        Copy with non-positive and missing entries and the diagonal set to 0.

    Raises
    ------
    ValueError
        If the matrix is not square.
    """
    w = np.array(fc, dtype=float)
    if w.ndim != 2 or w.shape[0] != w.shape[1]:
        raise ValueError(f"FC matrix must be square, got shape {w.shape}")
    w = np.nan_to_num(w, nan=0.0)
    w[w < 0] = 0.0
    np.fill_diagonal(w, 0.0)
    return w


def proportional_threshold(w: np.ndarray, density: float) -> np.ndarray:
    """Keep the strongest ``density`` fraction of edges (bctpy threshold_proportional).

    Raises
    ------
    ValueError
        If ``density`` is not in (0, 1].
    """
    if not 0 < density <= 1:
        raise ValueError(f"density must be in (0, 1], got {density}")
    return bct.threshold_proportional(w, density, copy=True)


def modularity(w: np.ndarray, communities: np.ndarray) -> float:
    """Newman modularity Q of a given partition of a weighted undirected graph.

    Parameters
    ----------
    w : np.ndarray
        Symmetric non-negative weight matrix with zero diagonal.
    communities : np.ndarray
        Community label per node.

    Returns
    -------
    float
        Q = (1 / 2m) * sum_ij (w_ij - k_i k_j / 2m) * [c_i == c_j].
    """
    strength = w.sum(axis=1)
    two_m = strength.sum()
    same = np.equal.outer(communities, communities)
    expected = np.outer(strength, strength) / two_m
    return float(((w - expected) * same).sum() / two_m)


def _louvain_runs(w: np.ndarray, n_runs: int, rng: np.random.Generator) -> np.ndarray:
    """Partitions from ``n_runs`` Louvain runs, one column per run."""
    return np.column_stack(
        [
            bct.community_louvain(w, seed=int(rng.integers(2**31 - 1)))[0]
            for _ in range(n_runs)
        ]
    )


def _agreement(partitions: np.ndarray) -> np.ndarray:
    """Fraction of partitions in which each pair of nodes shares a community."""
    return np.mean([np.equal.outer(p, p) for p in partitions.T], axis=0, dtype=float)


def consensus_partition(
    w: np.ndarray,
    n_runs: int = 100,
    tau: float = 0.5,
    seed: int | None = None,
    max_iter: int = 50,
) -> np.ndarray:
    """Consensus community partition from repeated Louvain runs.

    Consensus clustering (Lancichinetti & Fortunato, 2012): the agreement
    matrix of ``n_runs`` Louvain partitions is thresholded at ``tau`` and
    partitioned again, until all runs agree. Written here because bctpy's
    ``consensus_und`` fails with NumPy 2.

    Parameters
    ----------
    w : np.ndarray
        Symmetric non-negative weight matrix.
    n_runs : int, optional
        Louvain runs per iteration (default 100).
    tau : float, optional
        Agreement threshold (default 0.5).
    seed : int or None, optional
        Seed for the random number generator shared by all runs.
    max_iter : int, optional
        Maximum number of consensus iterations.

    Returns
    -------
    np.ndarray
        Community label per node (1-based, bctpy convention).

    Raises
    ------
    RuntimeError
        If the runs do not agree within ``max_iter`` iterations.
    """
    rng = np.random.default_rng(seed)
    partitions = _louvain_runs(w, n_runs, rng)
    for _ in range(max_iter):
        agreement = _agreement(partitions)
        if np.all((agreement == 0) | (agreement == 1)):
            return partitions[:, 0]
        agreement[agreement < tau] = 0
        np.fill_diagonal(agreement, 0)
        partitions = _louvain_runs(agreement, n_runs, rng)
    raise RuntimeError(f"no consensus after {max_iter} iterations")


def participation(w: np.ndarray, networks: np.ndarray) -> np.ndarray:
    """Participation coefficient per node for an a priori partition.

    Parameters
    ----------
    w : np.ndarray
        Symmetric non-negative weight matrix.
    networks : np.ndarray
        Network label per node (strings allowed).

    Returns
    -------
    np.ndarray
        Participation coefficient per node (bctpy participation_coef).
    """
    _, codes = np.unique(networks, return_inverse=True)
    return bct.participation_coef(w, codes + 1)


def graph_metrics(
    w: np.ndarray, networks: np.ndarray, n_runs: int = 100, seed: int | None = None
) -> dict[str, float]:
    """Global measures of E1 for one weighted graph.

    Returns
    -------
    dict
        ``modularity`` (Q of the Louvain consensus partition),
        ``global_efficiency`` (weighted, lengths 1/w), ``mean_strength``
        (node strength averaged over nodes) and ``participation`` (mean
        participation coefficient over nodes, a priori networks).
    """
    communities = consensus_partition(w, n_runs=n_runs, seed=seed)
    return {
        "modularity": modularity(w, communities),
        "global_efficiency": float(bct.efficiency_wei(w)),
        "mean_strength": float(np.mean(bct.strengths_und(w))),
        "participation": float(np.mean(participation(w, networks))),
    }
