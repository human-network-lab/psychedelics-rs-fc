"""Parcellation/atlas loading (preregistration §4.2)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from nilearn.datasets import fetch_atlas_schaefer_2018
from nilearn.maskers import NiftiLabelsMasker
from scipy import ndimage
from scipy.spatial.distance import pdist, squareform


@dataclass
class Atlas:
    name: str
    maps: str
    labels: list[str]


def load_schaefer_atlas(
    n_rois: int = 200, yeo_networks: int = 17, resolution_mm: int = 2
) -> Atlas:
    """Load the Schaefer cortical parcellation (fetched/cached via nilearn).

    labels[0] is "Background" (label value 0 in the atlas image, not a parcel);
    labels[1:] are the n_rois parcel names, in the same order as their label
    values in the atlas image.
    """
    fetched = fetch_atlas_schaefer_2018(
        n_rois=n_rois, yeo_networks=yeo_networks, resolution_mm=resolution_mm
    )
    labels = [
        label.decode() if isinstance(label, bytes) else label
        for label in fetched.labels
    ]
    name = f"schaefer{n_rois}-{yeo_networks}networks"
    return Atlas(name=name, maps=fetched.maps, labels=labels)


def extract_parcel_timeseries(bold_path: Path | str, atlas: Atlas) -> pd.DataFrame:
    """Mean BOLD timeseries per parcel (one column per parcel, in atlas order)."""
    masker = NiftiLabelsMasker(labels_img=atlas.maps, standardize=None)
    timeseries = masker.fit_transform(str(bold_path))
    return pd.DataFrame(timeseries, columns=atlas.labels[1:])


def parcel_centroids(atlas: Atlas) -> pd.DataFrame:
    """World-space (mm) centroid of each parcel, via center of mass of its label mask."""
    img = nib.load(atlas.maps)
    data = np.asarray(img.dataobj)

    rows = {}
    for label_value, label_name in enumerate(atlas.labels[1:], start=1):
        voxel_com = ndimage.center_of_mass(data == label_value)
        rows[label_name] = nib.affines.apply_affine(img.affine, voxel_com)

    return pd.DataFrame.from_dict(rows, orient="index", columns=["x", "y", "z"])


def parcel_distance_matrix(centroids: pd.DataFrame) -> pd.DataFrame:
    """Pairwise Euclidean distance (mm) between parcel centroids."""
    distances = squareform(pdist(centroids.to_numpy(), metric="euclidean"))
    return pd.DataFrame(distances, index=centroids.index, columns=centroids.index)
