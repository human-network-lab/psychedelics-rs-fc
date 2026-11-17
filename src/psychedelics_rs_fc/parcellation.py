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

# Template space of the atlas images: nilearn's (FSL) or the data's (TemplateFlow
# files in <paths.atlases>/templateflow/, docs/decisions/019)
NILEARN_SPACE = "MNI152NLin6Asym"
TEMPLATEFLOW_SPACE = "MNI152NLin2009cAsym"


@dataclass
class Atlas:
    name: str
    maps: str
    labels: list[str]


def atlas_source(config: dict) -> dict:
    """``space`` and ``atlas_dir`` for the atlas loaders, from the config.

    ``parcellation.atlas_space`` selects the space (default: nilearn's
    MNI152NLin6Asym); ``paths.atlases`` holds the TemplateFlow files.
    """
    return {
        "space": config["parcellation"].get("atlas_space", NILEARN_SPACE),
        "atlas_dir": config["paths"]["atlases"],
    }


def templateflow_atlas_path(
    atlas_dir: Path | str, atlas: str, desc: str, resolution_mm: int = 2
) -> Path:
    """Path of a TemplateFlow MNI152NLin2009cAsym atlas image under ``atlas_dir``.

    Raises
    ------
    FileNotFoundError
        If the file is not in ``<atlas_dir>/templateflow/``.
    """
    path = (
        Path(atlas_dir)
        / "templateflow"
        / f"tpl-{TEMPLATEFLOW_SPACE}_res-{resolution_mm:02d}_atlas-{atlas}"
        f"_desc-{desc}_dseg.nii.gz"
    )
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found (docs/decisions/019)")
    return path


def check_atlas_space(space: str, atlas_dir: Path | str | None) -> None:
    """Raise ValueError for an unknown space, or the data's space without ``atlas_dir``."""
    if space not in (NILEARN_SPACE, TEMPLATEFLOW_SPACE):
        raise ValueError(f"unknown atlas space {space!r}")
    if space == TEMPLATEFLOW_SPACE and atlas_dir is None:
        raise ValueError(f"atlas_dir is required for {TEMPLATEFLOW_SPACE}")


def load_schaefer_atlas(
    n_rois: int = 200,
    yeo_networks: int = 17,
    resolution_mm: int = 2,
    space: str = NILEARN_SPACE,
    atlas_dir: Path | str | None = None,
) -> Atlas:
    """Load the Schaefer cortical parcellation.

    In MNI152NLin6Asym (default) the image is the one nilearn fetches and
    caches. In MNI152NLin2009cAsym it is the TemplateFlow image of the same
    parcellation (docs/decisions/019). Its parcels match nilearn's by label
    value, but its table carries the names of an earlier Schaefer release, so
    the names are always nilearn's.

    labels[0] is "Background" (label value 0 in the atlas image, not a parcel);
    labels[1:] are the n_rois parcel names, in the same order as their label
    values in the atlas image.

    Raises
    ------
    ValueError
        If ``space`` is unknown, or MNI152NLin2009cAsym comes without ``atlas_dir``.
    """
    check_atlas_space(space, atlas_dir)
    fetched = fetch_atlas_schaefer_2018(
        n_rois=n_rois, yeo_networks=yeo_networks, resolution_mm=resolution_mm
    )
    labels = [
        label.decode() if isinstance(label, bytes) else label
        for label in fetched.labels
    ]
    name = f"schaefer{n_rois}-{yeo_networks}networks"
    maps = fetched.maps
    if space == TEMPLATEFLOW_SPACE:
        maps = str(
            templateflow_atlas_path(
                atlas_dir,
                "Schaefer2018",
                f"{n_rois}Parcels{yeo_networks}Networks",
                resolution_mm,
            )
        )
    return Atlas(name=name, maps=maps, labels=labels)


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


def containment(mask: np.ndarray, other: np.ndarray) -> float:
    """Share of the voxels of ``mask`` that are also in ``other``.

    Raises
    ------
    ValueError
        If the masks differ in shape or ``mask`` is empty.
    """
    if mask.shape != other.shape:
        raise ValueError(f"shape mismatch: {mask.shape} vs {other.shape}")
    n_voxels = int(mask.sum())
    if n_voxels == 0:
        raise ValueError("empty mask")
    return float(np.logical_and(mask, other).sum() / n_voxels)


def dice(mask: np.ndarray, other: np.ndarray) -> float:
    """Dice coefficient of two boolean masks of the same shape."""
    if mask.shape != other.shape:
        raise ValueError(f"shape mismatch: {mask.shape} vs {other.shape}")
    total = int(mask.sum() + other.sum())
    if total == 0:
        raise ValueError("both masks empty")
    return float(2 * np.logical_and(mask, other).sum() / total)


def shift_containment(mask: np.ndarray) -> float:
    """Mean containment of ``mask`` in itself shifted by one voxel, over the six axis directions.

    The reference of the atlas-space rule (docs/decisions/019): the overlap a
    region keeps when it is displaced by one voxel of its grid. Voxels shifted
    past the edge of the grid are dropped.
    """
    shares = []
    for axis in range(mask.ndim):
        for step in (-1, 1):
            source = [slice(None)] * mask.ndim
            target = [slice(None)] * mask.ndim
            source[axis] = slice(0, -1) if step == 1 else slice(1, None)
            target[axis] = slice(1, None) if step == 1 else slice(0, -1)
            shifted = np.zeros_like(mask)
            shifted[tuple(target)] = mask[tuple(source)]
            shares.append(containment(mask, shifted))
    return float(np.mean(shares))
