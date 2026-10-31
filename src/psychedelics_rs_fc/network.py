"""Network membership of Schaefer parcels and network-level FC summaries (§3 H1-H2).

Schaefer labels look like ``17Networks_LH_DefaultA_PFCm_1``: atlas prefix,
hemisphere, network, region, index (the index is absent when a region has a
single parcel, e.g. ``17Networks_RH_TempPar_3`` has no region).

The 7-network label of a parcel can be obtained two ways, and they disagree
for 31 of the 200 parcels:

- ``collapse``: map the 17-network name onto its 7-network family with
  `COLLAPSE_17_TO_7` (preregistration §4.2 wording)
- ``schaefer7``: take the label of the same parcel in the official Schaefer
  7-network atlas via `match_parcels` (H2 wording, "Yeo 7-network Schaefer
  labels")
"""

from __future__ import annotations

import nibabel as nib
import numpy as np
import pandas as pd

from psychedelics_rs_fc.parcellation import Atlas

COLLAPSE_17_TO_7 = {
    "VisCent": "Vis",
    "VisPeri": "Vis",
    "SomMotA": "SomMot",
    "SomMotB": "SomMot",
    "DorsAttnA": "DorsAttn",
    "DorsAttnB": "DorsAttn",
    "SalVentAttnA": "SalVentAttn",
    "SalVentAttnB": "SalVentAttn",
    "LimbicA": "Limbic",
    "LimbicB": "Limbic",
    "ContA": "Cont",
    "ContB": "Cont",
    "ContC": "Cont",
    "DefaultA": "Default",
    "DefaultB": "Default",
    "DefaultC": "Default",
    "TempPar": "Default",
}


def parse_network(label: str) -> str:
    """Network name of a Schaefer parcel label (``..._DefaultA_PFCm_1`` -> ``DefaultA``).

    Raises
    ------
    ValueError
        If the label does not follow the Schaefer ``<atlas>_<hemi>_<network>_...``
        pattern.
    """
    parts = label.split("_")
    if len(parts) < 3 or parts[1] not in ("LH", "RH"):
        raise ValueError(f"not a Schaefer parcel label: {label!r}")
    return parts[2]


def parse_region(label: str) -> str | None:
    """Region name of a Schaefer parcel label (``..._DefaultA_PFCm_1`` -> ``PFCm``).

    Returns None for labels with no region part (e.g. ``17Networks_RH_TempPar_3``).
    """
    parse_network(label)  # validates the label
    parts = label.split("_")
    if len(parts) >= 5:
        return parts[3]
    return None


def collapse_to_7networks(labels: list[str]) -> pd.Series:
    """7-network family of each 17-network label, by name (`COLLAPSE_17_TO_7`).

    Returns
    -------
    pd.Series
        Indexed by parcel label, values are 7-network names.

    Raises
    ------
    ValueError
        If a label's network is not a 17-network Schaefer name.
    """
    networks = {}
    for label in labels:
        network = parse_network(label)
        if network not in COLLAPSE_17_TO_7:
            raise ValueError(
                f"{label!r}: {network!r} is not a 17-network Schaefer name"
            )
        networks[label] = COLLAPSE_17_TO_7[network]
    return pd.Series(networks, name="network")


def match_parcels(
    atlas_from: Atlas, atlas_to: Atlas, min_overlap: float = 0.99
) -> pd.Series:
    """Label in ``atlas_to`` of every parcel of ``atlas_from``, by voxel overlap.

    Intended for two Schaefer versions with identical parcel boundaries but
    different label names/order (e.g. 200 parcels, 17 vs. 7 networks).

    Parameters
    ----------
    atlas_from, atlas_to : Atlas
        Atlases in the same space and resolution.
    min_overlap : float, optional
        Minimum fraction of a parcel's voxels that must fall in its matched
        parcel (default 0.99).

    Returns
    -------
    pd.Series
        Indexed by ``atlas_from`` parcel labels, values are ``atlas_to`` labels.

    Raises
    ------
    ValueError
        If the images differ in shape, or a parcel's best match covers less
        than ``min_overlap`` of it.
    """
    data_from = np.asarray(nib.load(atlas_from.maps).dataobj)
    data_to = np.asarray(nib.load(atlas_to.maps).dataobj)
    if data_from.shape != data_to.shape:
        raise ValueError(f"atlas shapes differ: {data_from.shape} vs {data_to.shape}")

    matches = {}
    for value, label in enumerate(atlas_from.labels[1:], start=1):
        target_values = data_to[data_from == value]
        target_values = target_values[target_values > 0]
        if target_values.size == 0:
            raise ValueError(f"{label!r} has no overlap with {atlas_to.name}")
        counts = np.bincount(target_values.astype(int))
        best = int(counts.argmax())
        overlap = counts[best] / target_values.size
        if overlap < min_overlap:
            raise ValueError(f"{label!r} best match covers only {overlap:.1%}")
        matches[label] = atlas_to.labels[best]
    return pd.Series(matches, name="matched_label")


def within_network_fc(fc: pd.DataFrame, parcels: list[str]) -> float:
    """Mean Fisher-z FC over all distinct parcel pairs within one set (upper triangle).

    Raises
    ------
    ValueError
        If fewer than two parcels are given.
    """
    if len(parcels) < 2:
        raise ValueError("within-network FC needs at least two parcels")
    block = fc.loc[parcels, parcels].to_numpy()
    iu = np.triu_indices(len(parcels), k=1)
    return float(np.mean(block[iu]))


def between_network_fc(
    fc: pd.DataFrame, parcels_a: list[str], parcels_b: list[str]
) -> float:
    """Mean Fisher-z FC over all parcel pairs with one parcel in each set.

    Raises
    ------
    ValueError
        If the two sets share parcels or either is empty.
    """
    if not parcels_a or not parcels_b:
        raise ValueError("both parcel sets must be non-empty")
    shared = set(parcels_a) & set(parcels_b)
    if shared:
        raise ValueError(f"parcel sets overlap: {sorted(shared)}")
    return float(np.mean(fc.loc[parcels_a, parcels_b].to_numpy()))


def seed_pair_fc(
    timeseries: pd.DataFrame, parcels_a: list[str], parcels_b: list[str]
) -> float:
    """Fisher-z correlation between two seeds, each the mean signal of its parcels.

    Raises
    ------
    ValueError
        If the two sets share parcels or either is empty.
    """
    if not parcels_a or not parcels_b:
        raise ValueError("both parcel sets must be non-empty")
    shared = set(parcels_a) & set(parcels_b)
    if shared:
        raise ValueError(f"parcel sets overlap: {sorted(shared)}")
    seed_a = timeseries[parcels_a].mean(axis=1)
    seed_b = timeseries[parcels_b].mean(axis=1)
    return float(np.arctanh(seed_a.corr(seed_b)))


def select_parcels(
    labels: list[str], network: str, region: str | None = None
) -> list[str]:
    """Parcels of one network (optionally one region within it), in input order.

    Raises
    ------
    ValueError
        If nothing matches.
    """
    selected = [
        label
        for label in labels
        if parse_network(label) == network
        and (region is None or parse_region(label) == region)
    ]
    if not selected:
        raise ValueError(f"no parcels for network={network!r}, region={region!r}")
    return selected


def parcels_by_network(networks: pd.Series, network: str) -> list[str]:
    """Parcels assigned to ``network`` in a label -> network Series (e.g. 7-network map).

    Raises
    ------
    ValueError
        If no parcel is assigned to ``network``.
    """
    selected = networks.index[networks == network].tolist()
    if not selected:
        raise ValueError(f"no parcels assigned to {network!r}")
    return selected
