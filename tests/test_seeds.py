from types import SimpleNamespace

import nibabel as nib
import numpy as np
import pandas as pd
import pytest
from nilearn.maskers import NiftiLabelsMasker

from psychedelics_rs_fc.parcellation import TEMPLATEFLOW_SPACE, Atlas
from psychedelics_rs_fc.seeds import (
    HO_SUBCORTICAL,
    SARANATHAN_FILE,
    bilateral,
    cortical_seed_parcels,
    exclude_seed_voxels,
    load_harvard_oxford_regions,
    masks_on_grid,
    mean_parcel_signal,
    mean_seed_fc,
    merge_atlas_labels,
    points_to_parcels,
    region_mean_timeseries,
    resample_labels_to_grid,
    saranathan_group_masks,
    seed_to_targets_fc,
    seed_to_voxel_fc,
    sphere_labels_on_grid,
    tian_group_masks,
)

LABELS = [
    "17Networks_LH_DefaultA_PFCm_1",
    "17Networks_LH_DefaultA_pCunPCC_1",
    "17Networks_RH_DefaultA_PFCm_1",
    "17Networks_LH_ContA_PFCl_1",
    "17Networks_RH_ContB_PFCld_1",
    "17Networks_RH_ContB_PFClv_1",
]


def test_cortical_seed_parcels_matches_network_region_pairs():
    seeds = cortical_seed_parcels(
        LABELS,
        {
            "mPFC": [("DefaultA", "PFCm")],
            "DLPFC": [("ContA", "PFCl"), ("ContB", "PFCld")],
        },
    )

    assert seeds["mPFC"] == [LABELS[0], LABELS[2]]
    assert seeds["DLPFC"] == [LABELS[3], LABELS[4]]  # PFClv not included


def test_cortical_seed_parcels_rejects_empty_seed():
    with pytest.raises(ValueError, match="matches no parcel"):
        cortical_seed_parcels(LABELS, {"dACC": [("SalVentAttnA", "FrMed")]})


def test_bilateral():
    assert bilateral({"caudate": "Caudate"}) == {
        "caudate": ["Left Caudate", "Right Caudate"]
    }


def _atlas():
    data = np.zeros((4, 4, 4), dtype=np.int16)
    data[0] = 1  # Left Caudate
    data[1] = 2  # Right Caudate
    data[2] = 3  # Left Putamen
    data[3, :2] = 4  # Right Putamen
    labels = [
        "Background",
        "Left Caudate",
        "Right Caudate",
        "Left Putamen",
        "Right Putamen",
    ]
    return nib.Nifti1Image(data, np.eye(4)), labels


def test_merge_atlas_labels_unions_left_and_right():
    img, labels = _atlas()

    merged = merge_atlas_labels(
        img, labels, bilateral({"caudate": "Caudate", "putamen": "Putamen"})
    )
    data = np.asarray(merged.dataobj)

    assert (data[:2] == 1).all()
    assert (data[2] == 2).all() and (data[3, :2] == 2).all()
    assert (data[3, 2:] == 0).all()


def test_merge_atlas_labels_rejects_unknown_label():
    img, labels = _atlas()

    with pytest.raises(ValueError, match="not an atlas label"):
        merge_atlas_labels(img, labels, {"amygdala": ["Left Amygdala"]})


def test_merge_atlas_labels_rejects_label_in_two_regions():
    img, labels = _atlas()

    with pytest.raises(ValueError, match="more than one region"):
        merge_atlas_labels(img, labels, {"a": ["Left Caudate"], "b": ["Left Caudate"]})


def test_resample_labels_to_grid_keeps_integer_labels_on_coarser_grid():
    img, _ = _atlas()
    reference = nib.Nifti1Image(
        np.zeros((2, 2, 2), dtype=np.float32), np.diag([2, 2, 2, 1])
    )

    resampled = resample_labels_to_grid(img, reference)

    assert resampled.shape == (2, 2, 2)
    assert set(np.unique(resampled)) <= {0, 1, 2, 3, 4}


def test_exclude_seed_voxels_removes_only_seed_voxels():
    targets = np.array([[1, 1, 2], [2, 0, 3]])
    seed = np.array([[True, False, False], [True, True, False]])

    exclusive = exclude_seed_voxels(targets, seed)

    np.testing.assert_array_equal(exclusive, [[0, 1, 2], [0, 0, 3]])
    np.testing.assert_array_equal(targets, [[1, 1, 2], [2, 0, 3]])  # input untouched


def test_exclude_seed_voxels_rejects_shape_mismatch():
    with pytest.raises(ValueError, match="shape mismatch"):
        exclude_seed_voxels(np.zeros((2, 2), dtype=int), np.zeros((3, 2), dtype=bool))


def test_region_mean_timeseries_matches_nilearn_masker():
    img, labels = _atlas()
    label_img = merge_atlas_labels(
        img, labels, bilateral({"caudate": "Caudate", "putamen": "Putamen"})
    )
    rng = np.random.default_rng(0)
    bold = rng.normal(size=(4, 4, 4, 20)).astype(np.float32)
    bold_img = nib.Nifti1Image(bold, np.eye(4))

    ours = region_mean_timeseries(
        bold, np.asarray(label_img.dataobj), ["caudate", "putamen"]
    )
    nilearn = NiftiLabelsMasker(labels_img=label_img, standardize=None).fit_transform(
        bold_img
    )

    np.testing.assert_allclose(ours.to_numpy(), nilearn, rtol=1e-5)


def test_region_mean_timeseries_omits_empty_region():
    bold = np.random.default_rng(1).normal(size=(2, 2, 2, 5))
    label_data = np.zeros((2, 2, 2), dtype=int)
    label_data[0] = 2  # region 1 has no voxels

    timeseries = region_mean_timeseries(bold, label_data, ["gone", "kept"])

    assert list(timeseries.columns) == ["kept"]


def test_region_mean_timeseries_rejects_grid_mismatch():
    with pytest.raises(ValueError, match="do not match"):
        region_mean_timeseries(
            np.zeros((2, 2, 2, 5)), np.zeros((3, 2, 2), dtype=int), ["a"]
        )


def test_mean_parcel_signal():
    timeseries = pd.DataFrame(
        {"a": [1.0, 2.0, 3.0], "b": [3.0, 4.0, 5.0], "c": [9.0, 9.0, 9.0]}
    )

    np.testing.assert_allclose(
        mean_parcel_signal(timeseries, ["a", "b"]), [2.0, 3.0, 4.0]
    )


def test_seed_to_targets_fc_fisher_z():
    rng = np.random.default_rng(1)
    seed = pd.Series(rng.normal(size=100))
    targets = pd.DataFrame(
        {"t1": seed + rng.normal(size=100), "t2": rng.normal(size=100)}
    )

    z = seed_to_targets_fc(seed, targets)

    assert z["t1"] == pytest.approx(np.arctanh(np.corrcoef(seed, targets["t1"])[0, 1]))
    assert list(z.index) == ["t1", "t2"]


def test_seed_to_targets_fc_rejects_target_identical_to_seed():
    seed = pd.Series(np.arange(10.0))
    targets = pd.DataFrame({"self": seed, "other": np.sin(np.arange(10.0))})

    with pytest.raises(ValueError, match="identical to the seed"):
        seed_to_targets_fc(seed, targets)


def _seed_fc():
    return pd.DataFrame(
        {
            "target_set": ["schaefer", "schaefer", "schaefer", "ho", "ho"],
            "z": [0.1, 0.3, 0.9, 0.5, 0.7],
        },
        index=pd.Index(["p1", "p2", "p3", "ACC", "MFG"], name="target"),
    )


def test_mean_seed_fc_averages_selected_targets_within_set():
    assert mean_seed_fc(_seed_fc(), ["p1", "p2"], "schaefer") == pytest.approx(0.2)
    assert mean_seed_fc(_seed_fc(), ["ACC", "MFG"], "ho") == pytest.approx(0.6)


def test_mean_seed_fc_rejects_target_from_other_set():
    with pytest.raises(ValueError, match="not in 'schaefer'"):
        mean_seed_fc(_seed_fc(), ["p1", "ACC"], "schaefer")


def test_sphere_labels_on_grid_radius_and_nearest_centre_wins():
    reference = nib.Nifti1Image(np.zeros((9, 9, 9), dtype=np.float32), np.eye(4))
    centers = np.array([[2.0, 4.0, 4.0], [5.0, 4.0, 4.0]])  # 3 mm apart, radius 2

    labels = sphere_labels_on_grid(centers, 2.0, reference)

    assert labels[2, 4, 4] == 1 and labels[5, 4, 4] == 2
    assert labels[3, 4, 4] == 1  # 1 mm from sphere 1, 2 mm from sphere 2
    assert labels[4, 4, 4] == 2
    assert labels[2, 4, 7] == 0  # 3 mm away from both
    assert (labels == 1).sum() > 1


def test_sphere_labels_on_grid_rejects_empty_sphere():
    reference = nib.Nifti1Image(
        np.zeros((3, 3, 3), dtype=np.float32), np.diag([3, 3, 3, 1])
    )

    with pytest.raises(ValueError, match="contains no voxel"):
        sphere_labels_on_grid(np.array([[1.5, 1.5, 1.5]]), 1.0, reference)


def test_points_to_parcels(tmp_path):
    data = np.zeros((4, 4, 4), dtype=np.int16)
    data[0] = 1
    data[1] = 2
    path = tmp_path / "atlas.nii.gz"
    nib.save(nib.Nifti1Image(data, np.eye(4)), path)
    atlas = Atlas(name="toy", maps=str(path), labels=["Background", "first", "second"])

    parcels = points_to_parcels(
        np.array([[0, 1, 1], [1.2, 2, 2], [3, 0, 0], [9, 9, 9]]), atlas
    )

    assert parcels == ["first", "second", None, None]


def test_seed_to_voxel_fc_matches_numpy_corrcoef():
    rng = np.random.default_rng(3)
    bold = rng.normal(size=(3, 3, 2, 40))
    mask = np.ones((3, 3, 2), dtype=bool)
    mask[0, 0, 0] = False
    seed = bold[1, 1, 1] + rng.normal(size=40)

    z = seed_to_voxel_fc(bold, mask, seed)

    expected = [np.arctanh(np.corrcoef(v, seed)[0, 1]) for v in bold[mask]]
    np.testing.assert_allclose(z, expected, rtol=1e-6)
    assert len(z) == mask.sum()


def test_seed_to_voxel_fc_rejects_wrong_seed_length():
    with pytest.raises(ValueError, match="volumes"):
        seed_to_voxel_fc(
            np.zeros((2, 2, 2, 10)), np.ones((2, 2, 2), dtype=bool), np.zeros(9)
        )


def _hemi_image(values):
    data = np.zeros((6, 6, 6), dtype=np.int16)
    for (x, y, z), value in values.items():
        data[x, y, z] = value
    return nib.Nifti1Image(data, np.eye(4))


def test_saranathan_group_masks_merge_hemispheres_and_nuclei(tmp_path):
    left = _hemi_image({(0, 0, 0): 4, (0, 0, 1): 12, (0, 0, 2): 9})  # VA, MD, LGN
    right = _hemi_image({(5, 5, 5): 7, (5, 5, 4): 8})  # VPL, Pul
    nib.save(left, tmp_path / SARANATHAN_FILE.format(hemi="left"))
    nib.save(right, tmp_path / SARANATHAN_FILE.format(hemi="right"))
    masks = saranathan_group_masks(tmp_path)
    ventral = np.asarray(masks["vTHA"].dataobj)
    dorsal = np.asarray(masks["dTHA"].dataobj)
    assert ventral[0, 0, 0] == 1 and ventral[5, 5, 5] == 1 and ventral.sum() == 2
    assert dorsal[0, 0, 1] == 1 and dorsal[5, 5, 4] == 1 and dorsal.sum() == 2


def test_tian_group_masks_by_parcel_prefix(tmp_path):
    labels = ["HIP-rh", "THA-VPm-rh", "THA-DAm-rh", "THA-VAi-lh"]
    (tmp_path / "labels.txt").write_text("\n".join(labels))
    img = _hemi_image({(0, 0, 0): 1, (1, 0, 0): 2, (2, 0, 0): 3, (3, 0, 0): 4})
    nib.save(img, tmp_path / "tian.nii.gz")
    masks = tian_group_masks(tmp_path / "tian.nii.gz", tmp_path / "labels.txt")
    assert np.asarray(masks["vTHA"].dataobj).sum() == 2
    assert np.asarray(masks["dTHA"].dataobj).sum() == 1


def test_masks_on_grid_assigns_majority_mask():
    fine = np.zeros((4, 4, 4), dtype=np.int8)
    fine[:2] = 1  # first half of the volume
    a = nib.Nifti1Image(fine, np.eye(4))
    b = nib.Nifti1Image((1 - fine).astype(np.int8), np.eye(4))
    reference = nib.Nifti1Image(np.zeros((2, 2, 2)), np.diag([2.0, 2.0, 2.0, 1.0]))
    labels = masks_on_grid({"a": a, "b": b}, reference)
    assert set(np.unique(labels)) <= {1, 2}
    assert labels.shape == (2, 2, 2)


def fake_ho_fetch(monkeypatch, labels):
    nilearn_img = nib.Nifti1Image(np.zeros((3, 3, 3), dtype="int16"), np.eye(4))
    monkeypatch.setattr(
        "psychedelics_rs_fc.seeds.fetch_atlas_harvard_oxford",
        lambda name: SimpleNamespace(maps=nilearn_img, labels=labels),
    )


def test_load_harvard_oxford_regions_in_data_space_reads_templateflow(
    monkeypatch, tmp_path
):
    fake_ho_fetch(monkeypatch, ["Background", "Left Amygdala", "Right Amygdala"])
    data = np.zeros((3, 3, 3), dtype="int16")
    data[0, 0, 0], data[2, 2, 2] = 1, 2
    tf_file = (
        tmp_path
        / "templateflow"
        / "tpl-MNI152NLin2009cAsym_res-02_atlas-HOSPA_desc-th50_dseg.nii.gz"
    )
    tf_file.parent.mkdir()
    nib.save(nib.Nifti1Image(data, np.eye(4)), tf_file)

    merged = load_harvard_oxford_regions(
        HO_SUBCORTICAL,
        {"amygdala": ["Left Amygdala", "Right Amygdala"]},
        space=TEMPLATEFLOW_SPACE,
        atlas_dir=tmp_path,
    )

    assert np.asarray(merged.dataobj).sum() == 2  # both voxels from the TF image


def test_load_harvard_oxford_regions_rejects_atlas_without_templateflow_version(
    monkeypatch, tmp_path
):
    fake_ho_fetch(monkeypatch, ["Background", "Left Amygdala"])
    with pytest.raises(ValueError):
        load_harvard_oxford_regions(
            "sub-maxprob-thr25-2mm",
            {"amygdala": ["Left Amygdala"]},
            space=TEMPLATEFLOW_SPACE,
            atlas_dir=tmp_path,
        )
