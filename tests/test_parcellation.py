from types import SimpleNamespace

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.parcellation import (
    Atlas,
    extract_parcel_timeseries,
    load_schaefer_atlas,
    parcel_centroids,
    parcel_distance_matrix,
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
