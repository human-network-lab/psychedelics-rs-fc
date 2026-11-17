from types import SimpleNamespace

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.parcellation import (
    NILEARN_SPACE,
    TEMPLATEFLOW_SPACE,
    Atlas,
    atlas_source,
    containment,
    dice,
    extract_parcel_timeseries,
    load_schaefer_atlas,
    parcel_centroids,
    parcel_distance_matrix,
    shift_containment,
)


def test_load_schaefer_atlas_builds_name_and_decodes_labels(monkeypatch):
    fake_bunch = SimpleNamespace(
        maps="/fake/path/atlas.nii.gz",
        labels=[b"Background", b"17Networks_LH_VisCent_1"],
    )

    def fake_fetch(n_rois, yeo_networks, resolution_mm):
        assert n_rois == 200
        assert yeo_networks == 17
        assert resolution_mm == 2
        return fake_bunch

    monkeypatch.setattr(
        "psychedelics_rs_fc.parcellation.fetch_atlas_schaefer_2018", fake_fetch
    )

    atlas = load_schaefer_atlas(n_rois=200, yeo_networks=17)

    assert atlas.name == "schaefer200-17networks"
    assert atlas.maps == "/fake/path/atlas.nii.gz"
    assert atlas.labels == ["Background", "17Networks_LH_VisCent_1"]


N_SCANS = 10


@pytest.fixture
def fake_labeled_run(tmp_path):
    # 3 parcels (label values 1, 2, 3) in a 4x4x4 volume, label 0 = background
    label_data = np.zeros((4, 4, 4), dtype="int16")
    label_data[0:2, :, :] = 1
    label_data[2:3, :, :] = 2
    label_data[3:4, :, :] = 3
    labels_img = nib.Nifti1Image(label_data, affine=np.eye(4))
    labels_path = tmp_path / "atlas.nii.gz"
    nib.save(labels_img, labels_path)

    bold = nib.Nifti1Image(
        np.random.rand(4, 4, 4, N_SCANS).astype("float32"), affine=np.eye(4)
    )
    bold_path = tmp_path / "bold.nii.gz"
    nib.save(bold, bold_path)

    return bold_path, labels_path


def test_extract_parcel_timeseries_shape_and_columns(fake_labeled_run):
    bold_path, labels_path = fake_labeled_run
    atlas = Atlas(
        name="fake3", maps=str(labels_path), labels=["Background", "p1", "p2", "p3"]
    )

    timeseries = extract_parcel_timeseries(bold_path, atlas)

    assert timeseries.shape == (N_SCANS, 3)
    assert list(timeseries.columns) == ["p1", "p2", "p3"]


def test_parcel_centroids_identity_affine(fake_labeled_run):
    _, labels_path = fake_labeled_run
    atlas = Atlas(
        name="fake3", maps=str(labels_path), labels=["Background", "p1", "p2", "p3"]
    )

    centroids = parcel_centroids(atlas)

    assert list(centroids.index) == ["p1", "p2", "p3"]
    # identity affine -> world coords == voxel-index centroids
    assert centroids.loc["p1"].tolist() == pytest.approx([0.5, 1.5, 1.5])
    assert centroids.loc["p2"].tolist() == pytest.approx([2.0, 1.5, 1.5])
    assert centroids.loc["p3"].tolist() == pytest.approx([3.0, 1.5, 1.5])


def test_parcel_distance_matrix():
    centroids = pd.DataFrame(
        {"x": [0.5, 2.0, 3.0], "y": [1.5, 1.5, 1.5], "z": [1.5, 1.5, 1.5]},
        index=["p1", "p2", "p3"],
    )

    distances = parcel_distance_matrix(centroids)

    assert distances.loc["p1", "p2"] == pytest.approx(1.5)
    assert distances.loc["p2", "p3"] == pytest.approx(1.0)
    assert distances.loc["p1", "p3"] == pytest.approx(2.5)
    assert distances.loc["p1", "p1"] == pytest.approx(0.0)
    assert distances.loc["p1", "p2"] == pytest.approx(distances.loc["p2", "p1"])


def fake_schaefer_fetch(monkeypatch):
    fake_bunch = SimpleNamespace(
        maps="/fake/path/atlas.nii.gz",
        labels=[b"Background", b"17Networks_LH_VisCent_1"],
    )
    monkeypatch.setattr(
        "psychedelics_rs_fc.parcellation.fetch_atlas_schaefer_2018",
        lambda n_rois, yeo_networks, resolution_mm: fake_bunch,
    )


def test_load_schaefer_atlas_in_data_space_reads_templateflow_file(
    monkeypatch, tmp_path
):
    fake_schaefer_fetch(monkeypatch)
    tf_file = (
        tmp_path
        / "templateflow"
        / "tpl-MNI152NLin2009cAsym_res-02_atlas-Schaefer2018_desc-200Parcels17Networks_dseg.nii.gz"
    )
    tf_file.parent.mkdir()
    tf_file.write_bytes(b"")

    atlas = load_schaefer_atlas(space=TEMPLATEFLOW_SPACE, atlas_dir=tmp_path)

    assert atlas.maps == str(tf_file)
    assert atlas.name == "schaefer200-17networks"
    assert atlas.labels == ["Background", "17Networks_LH_VisCent_1"]


def test_load_schaefer_atlas_in_data_space_needs_the_file(monkeypatch, tmp_path):
    fake_schaefer_fetch(monkeypatch)
    with pytest.raises(FileNotFoundError):
        load_schaefer_atlas(space=TEMPLATEFLOW_SPACE, atlas_dir=tmp_path)


@pytest.mark.parametrize(
    "space, atlas_dir", [("MNI152Lin", None), (TEMPLATEFLOW_SPACE, None)]
)
def test_load_schaefer_atlas_rejects_bad_space(monkeypatch, space, atlas_dir):
    fake_schaefer_fetch(monkeypatch)
    with pytest.raises(ValueError):
        load_schaefer_atlas(space=space, atlas_dir=atlas_dir)


def test_atlas_source_defaults_to_nilearn_space():
    config = {"parcellation": {}, "paths": {"atlases": "/atlases"}}
    assert atlas_source(config) == {"space": NILEARN_SPACE, "atlas_dir": "/atlases"}
    config["parcellation"]["atlas_space"] = TEMPLATEFLOW_SPACE
    assert atlas_source(config)["space"] == TEMPLATEFLOW_SPACE


def test_containment_and_dice():
    mask = np.zeros((4, 4, 4), dtype=bool)
    mask[0:2] = True  # 32 voxels
    other = np.zeros_like(mask)
    other[1:3] = True  # 32 voxels, 16 shared

    assert containment(mask, other) == 0.5
    assert dice(mask, other) == 0.5
    with pytest.raises(ValueError):
        containment(np.zeros_like(mask), other)


def test_shift_containment_of_a_block():
    # 2 x 2 x 2 block inside a larger grid: a one-voxel shift along any axis
    # keeps half of it, so the mean over the six directions is 0.5
    mask = np.zeros((6, 6, 6), dtype=bool)
    mask[2:4, 2:4, 2:4] = True
    assert shift_containment(mask) == 0.5


def test_shift_containment_drops_voxels_past_the_edge():
    # a full slab along x: shifting along y or z loses one of two rows
    # (0.5), along x it keeps 3 of 4 layers (0.75)
    mask = np.zeros((4, 2, 2), dtype=bool)
    mask[:, :, :] = True
    expected = (0.75 + 0.75 + 0.5 + 0.5 + 0.5 + 0.5) / 6
    assert shift_containment(mask) == pytest.approx(expected)
