import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.network import (
    between_network_fc,
    collapse_to_7networks,
    match_parcels,
    parcels_by_network,
    parse_network,
    parse_region,
    seed_pair_fc,
    select_parcels,
    within_network_fc,
)
from psychedelics_rs_fc.parcellation import Atlas


def test_parse_network_and_region():
    assert parse_network("17Networks_LH_DefaultA_PFCm_1") == "DefaultA"
    assert parse_region("17Networks_LH_DefaultA_PFCm_1") == "PFCm"
    assert parse_network("17Networks_RH_TempPar_3") == "TempPar"
    assert parse_region("17Networks_RH_TempPar_3") is None


def test_parse_network_rejects_non_schaefer_label():
    with pytest.raises(ValueError, match="not a Schaefer"):
        parse_network("Background")


def test_collapse_to_7networks():
    labels = [
        "17Networks_LH_DefaultA_PFCm_1",
        "17Networks_RH_TempPar_3",
        "17Networks_LH_ContC_pCun_2",
        "17Networks_LH_SalVentAttnB_PFCmp_1",
    ]

    networks = collapse_to_7networks(labels)

    assert networks.tolist() == ["Default", "Default", "Cont", "SalVentAttn"]


def test_collapse_to_7networks_rejects_7network_label():
    with pytest.raises(ValueError, match="not a 17-network"):
        collapse_to_7networks(["7Networks_LH_Default_PFC_1"])


def _write_atlas(tmp_path, name, data, labels):
    path = tmp_path / f"{name}.nii.gz"
    nib.save(nib.Nifti1Image(data.astype(np.int16), np.eye(4)), path)
    return Atlas(name=name, maps=str(path), labels=["Background", *labels])


def test_match_parcels_same_boundaries_different_order(tmp_path):
    data_a = np.zeros((4, 4, 4))
    data_a[:2] = 1
    data_a[2:] = 2
    data_b = np.zeros((4, 4, 4))
    data_b[:2] = 2  # same parcels, label values swapped
    data_b[2:] = 1
    atlas_a = _write_atlas(tmp_path, "a", data_a, ["A_first", "A_second"])
    atlas_b = _write_atlas(tmp_path, "b", data_b, ["B_one", "B_two"])

    matches = match_parcels(atlas_a, atlas_b)

    assert matches.to_dict() == {"A_first": "B_two", "A_second": "B_one"}


def test_match_parcels_rejects_partial_overlap(tmp_path):
    data_a = np.zeros((4, 4, 4))
    data_a[:2] = 1
    data_b = np.zeros((4, 4, 4))
    data_b[:1] = 1
    data_b[1:2] = 2  # parcel 1 of a split evenly across two parcels of b
    atlas_a = _write_atlas(tmp_path, "a", data_a, ["A_first"])
    atlas_b = _write_atlas(tmp_path, "b", data_b, ["B_one", "B_two"])

    with pytest.raises(ValueError, match="best match covers"):
        match_parcels(atlas_a, atlas_b)


def _fc():
    labels = ["p1", "p2", "p3", "p4"]
    values = np.array(
        [
            [np.nan, 0.2, 0.4, 0.6],
            [0.2, np.nan, 0.8, 1.0],
            [0.4, 0.8, np.nan, 0.1],
            [0.6, 1.0, 0.1, np.nan],
        ]
    )
    return pd.DataFrame(values, index=labels, columns=labels)


def test_within_network_fc_uses_each_pair_once():
    assert within_network_fc(_fc(), ["p1", "p2", "p3"]) == pytest.approx(
        (0.2 + 0.4 + 0.8) / 3
    )


def test_within_network_fc_needs_two_parcels():
    with pytest.raises(ValueError, match="at least two"):
        within_network_fc(_fc(), ["p1"])


def test_between_network_fc_mean_of_block():
    assert between_network_fc(_fc(), ["p1", "p2"], ["p3", "p4"]) == pytest.approx(
        (0.4 + 0.6 + 0.8 + 1.0) / 4
    )


def test_between_network_fc_rejects_overlapping_sets():
    with pytest.raises(ValueError, match="overlap"):
        between_network_fc(_fc(), ["p1", "p2"], ["p2", "p3"])


def test_seed_pair_fc_averages_parcels_before_correlating():
    rng = np.random.default_rng(0)
    signal = rng.normal(size=200)
    timeseries = pd.DataFrame(
        {
            "a1": signal + rng.normal(scale=0.5, size=200),
            "a2": signal + rng.normal(scale=0.5, size=200),
            "b1": signal + rng.normal(scale=0.5, size=200),
        }
    )
    seed_a = timeseries[["a1", "a2"]].mean(axis=1)
    expected = np.arctanh(np.corrcoef(seed_a, timeseries["b1"])[0, 1])

    assert seed_pair_fc(timeseries, ["a1", "a2"], ["b1"]) == pytest.approx(expected)


LABELS = [
    "17Networks_LH_DefaultA_PFCm_1",
    "17Networks_LH_DefaultA_pCunPCC_1",
    "17Networks_RH_DefaultA_PFCm_1",
    "17Networks_LH_DefaultB_PFCd_1",
    "17Networks_RH_TempPar_3",
]


def test_select_parcels_by_network_and_region():
    assert select_parcels(LABELS, "DefaultA") == LABELS[:3]
    assert select_parcels(LABELS, "DefaultA", "PFCm") == [LABELS[0], LABELS[2]]


def test_select_parcels_rejects_empty_selection():
    with pytest.raises(ValueError, match="no parcels"):
        select_parcels(LABELS, "DefaultA", "IPL")


def test_parcels_by_network():
    networks = pd.Series({"p1": "Default", "p2": "Cont", "p3": "Default"})

    assert parcels_by_network(networks, "Default") == ["p1", "p3"]
    with pytest.raises(ValueError, match="no parcels"):
        parcels_by_network(networks, "Vis")
