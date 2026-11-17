"""Seed and target region definitions and seed-based FC (preregistration §4.2-4.3, H3-H4).

Cortical seeds are sets of Schaefer 200 (17-network) parcels; a cortical seed's
signal is the mean of its parcels' timeseries (same definition as H1b).
Subcortical seeds and the H3 target regions come from the Harvard-Oxford
max-probability atlases thresholded at 50%, left and right merged into one
bilateral region.

The parcel/label choices below are the operationalisation of the
preregistration's wording (e.g. "dACC: Schaefer salience/ventral attention
parcels"); they are listed here so they can be reviewed in one place.
"""

from __future__ import annotations

from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from nilearn import image
from nilearn.datasets import fetch_atlas_harvard_oxford

from psychedelics_rs_fc.network import parse_network, parse_region
from psychedelics_rs_fc.parcellation import (
    NILEARN_SPACE,
    TEMPLATEFLOW_SPACE,
    Atlas,
    check_atlas_space,
    templateflow_atlas_path,
)

# seed -> (17-network, region) pairs of Schaefer 200 parcels
CORTICAL_SEEDS = {
    "mPFC": [("DefaultA", "PFCm")],
    "PCC": [("DefaultA", "pCunPCC")],
    "dACC": [("SalVentAttnA", "FrMed")],
    "DLPFC": [("ContA", "PFCl"), ("ContB", "PFCl"), ("ContB", "PFCld")],
}

# seed -> Harvard-Oxford subcortical label stem ("Left <stem>" + "Right <stem>")
SUBCORTICAL_SEEDS = {
    "amygdala": "Amygdala",
    "caudate": "Caudate",
    "putamen": "Putamen",
    "thalamus": "Thalamus",
}

# H3 target -> Harvard-Oxford cortical labels (bilateral in this atlas)
H3_CORTICAL_TARGETS = {
    "ACC": ["Cingulate Gyrus, anterior division"],
    "FMC": ["Frontal Medial Cortex"],
    "frontalpole": ["Frontal Pole"],
    "MFG": ["Middle Frontal Gyrus"],
    "fusiform": [
        "Temporal Fusiform Cortex, anterior division",
        "Temporal Fusiform Cortex, posterior division",
        "Temporal Occipital Fusiform Cortex",
        "Occipital Fusiform Gyrus",
    ],
    "parahippocampal": [
        "Parahippocampal Gyrus, anterior division",
        "Parahippocampal Gyrus, posterior division",
    ],
}
H3_SUBCORTICAL_TARGETS = ["amygdala"]

HO_SUBCORTICAL = "sub-maxprob-thr50-2mm"
HO_CORTICAL = "cort-maxprob-thr50-2mm"

# The same atlases in TemplateFlow, MNI152NLin2009cAsym (docs/decisions/019):
# atlas and desc of the file; the label values are FSL's, as in nilearn.
TEMPLATEFLOW_HO = {HO_SUBCORTICAL: ("HOSPA", "th50"), HO_CORTICAL: ("HOCPA", "th50")}


def cortical_seed_parcels(
    labels: list[str], definitions: dict[str, list[tuple[str, str]]]
) -> dict[str, list[str]]:
    """Schaefer parcels of each cortical seed.

    Parameters
    ----------
    labels : list of str
        Schaefer parcel labels (no "Background").
    definitions : dict
        Seed name -> list of (17-network, region) pairs, e.g. `CORTICAL_SEEDS`.

    Returns
    -------
    dict
        Seed name -> parcel labels, in atlas order.

    Raises
    ------
    ValueError
        If a seed matches no parcel.
    """
    seeds = {}
    for seed, pairs in definitions.items():
        parcels = [
            label
            for label in labels
            if (parse_network(label), parse_region(label)) in set(pairs)
        ]
        if not parcels:
            raise ValueError(f"seed {seed!r} matches no parcel for {pairs}")
        seeds[seed] = parcels
    return seeds


def merge_atlas_labels(
    atlas_img: nib.Nifti1Image, atlas_labels: list[str], regions: dict[str, list[str]]
) -> nib.Nifti1Image:
    """Label image with one integer per region, each region the union of atlas labels.

    Parameters
    ----------
    atlas_img : nib.Nifti1Image
        Integer-labelled atlas (value i = ``atlas_labels[i]``).
    atlas_labels : list of str
        Label names, index = label value (index 0 = background).
    regions : dict
        Region name -> atlas label names to merge. Region k (in dict order)
        gets value k + 1.

    Returns
    -------
    nib.Nifti1Image
        New label image on the atlas grid.

    Raises
    ------
    ValueError
        If a label name is not in the atlas, a label is used by two regions,
        or a region ends up empty.
    """
    data = np.asarray(atlas_img.dataobj).astype(int)
    merged = np.zeros(data.shape, dtype=np.int16)
    used: set[str] = set()
    for value, (region, names) in enumerate(regions.items(), start=1):
        for name in names:
            if name not in atlas_labels:
                raise ValueError(f"{name!r} (region {region!r}) is not an atlas label")
            if name in used:
                raise ValueError(f"{name!r} assigned to more than one region")
            used.add(name)
            merged[data == atlas_labels.index(name)] = value
        if not np.any(merged == value):
            raise ValueError(f"region {region!r} has no voxels")
    return nib.Nifti1Image(merged, atlas_img.affine)


def load_harvard_oxford_regions(
    atlas_name: str,
    regions: dict[str, list[str]],
    space: str = NILEARN_SPACE,
    atlas_dir: Path | str | None = None,
) -> nib.Nifti1Image:
    """Harvard-Oxford atlas merged into ``regions``.

    In MNI152NLin6Asym (default) the image is FSL's, fetched and cached by
    nilearn. In MNI152NLin2009cAsym it is the TemplateFlow image at the same
    threshold (``TEMPLATEFLOW_HO``, docs/decisions/019), whose label values
    are FSL's, so nilearn's label names apply.

    Raises
    ------
    ValueError
        If ``space`` is unknown, MNI152NLin2009cAsym comes without
        ``atlas_dir``, or ``atlas_name`` has no TemplateFlow counterpart.
    """
    check_atlas_space(space, atlas_dir)
    fetched = fetch_atlas_harvard_oxford(atlas_name)
    if space == TEMPLATEFLOW_SPACE:
        if atlas_name not in TEMPLATEFLOW_HO:
            raise ValueError(f"no TemplateFlow version of {atlas_name!r}")
        atlas, desc = TEMPLATEFLOW_HO[atlas_name]
        atlas_img = nib.load(templateflow_atlas_path(atlas_dir, atlas, desc))
    else:
        atlas_img = (
            fetched.maps
            if isinstance(fetched.maps, nib.Nifti1Image)
            else nib.load(fetched.maps)
        )
    return merge_atlas_labels(atlas_img, list(fetched.labels), regions)


def bilateral(stems: dict[str, str]) -> dict[str, list[str]]:
    """Region name -> ["Left <stem>", "Right <stem>"] for Harvard-Oxford subcortical labels."""
    return {name: [f"Left {stem}", f"Right {stem}"] for name, stem in stems.items()}


def resample_labels_to_grid(
    label_img: nib.Nifti1Image, reference_img: nib.Nifti1Image
) -> np.ndarray:
    """Integer label array of ``label_img`` on the voxel grid of ``reference_img``.

    Nearest-neighbour resampling, as `nilearn.maskers.NiftiLabelsMasker` does
    with ``resampling_target="data"``.
    """
    resampled = image.resample_to_img(
        label_img,
        reference_img,
        interpolation="nearest",
        force_resample=True,
        copy_header=True,
    )
    return np.asarray(resampled.dataobj).astype(int)


def exclude_seed_voxels(target_labels: np.ndarray, seed_mask: np.ndarray) -> np.ndarray:
    """Target label array with the seed's voxels removed (seed precedence, decision 010).

    Parameters
    ----------
    target_labels : np.ndarray
        Integer target labels on the BOLD grid (0 = no target).
    seed_mask : np.ndarray
        Boolean seed mask on the same grid.

    Returns
    -------
    np.ndarray
        Copy of ``target_labels`` with 0 wherever ``seed_mask`` is True.

    Raises
    ------
    ValueError
        If the two arrays differ in shape.
    """
    if target_labels.shape != seed_mask.shape:
        raise ValueError(f"shape mismatch: {target_labels.shape} vs {seed_mask.shape}")
    exclusive = target_labels.copy()
    exclusive[seed_mask] = 0
    return exclusive


def region_mean_timeseries(
    bold_data: np.ndarray, label_data: np.ndarray, names: list[str]
) -> pd.DataFrame:
    """Mean BOLD timeseries of each region of a label array on the BOLD grid.

    Parameters
    ----------
    bold_data : np.ndarray
        4D BOLD data (x, y, z, time).
    label_data : np.ndarray
        3D integer labels on the same grid; value k + 1 is ``names[k]``.
    names : list of str
        Region names in label-value order.

    Returns
    -------
    pd.DataFrame
        One column per region that has voxels; regions left with no voxels
        (e.g. a target entirely inside the seed) are omitted.

    Raises
    ------
    ValueError
        If the label array does not match the BOLD grid.
    """
    if label_data.shape != bold_data.shape[:3]:
        raise ValueError(
            f"labels {label_data.shape} do not match BOLD {bold_data.shape[:3]}"
        )
    columns = {}
    for value, name in enumerate(names, start=1):
        mask = label_data == value
        if mask.any():
            columns[name] = bold_data[mask].mean(axis=0)
    return pd.DataFrame(columns)


def mean_parcel_signal(timeseries: pd.DataFrame, parcels: list[str]) -> pd.Series:
    """Seed signal as the mean of its parcels' timeseries."""
    return timeseries[parcels].mean(axis=1)


def seed_to_targets_fc(seed: pd.Series, targets: pd.DataFrame) -> pd.Series:
    """Fisher-z correlation of one seed signal with every target column.

    Raises
    ------
    ValueError
        If a target is perfectly correlated with the seed (e.g. the seed
        itself), which would give an infinite z.
    """
    r = targets.corrwith(seed)
    identical = r.index[np.isclose(r.abs(), 1.0)].tolist()
    if identical:
        raise ValueError(f"targets identical to the seed: {identical}")
    return np.arctanh(r)


def mean_seed_fc(seed_fc: pd.DataFrame, targets: list[str], target_set: str) -> float:
    """Mean Fisher-z FC of one seed over a set of targets from one target set.

    Parameters
    ----------
    seed_fc : pd.DataFrame
        A seedfc table from 22_seed_timeseries.py (index = target, columns
        ``target_set`` and ``z``).
    targets : list of str
        Targets to average over (e.g. SMN_B parcel labels, or H3 target names).
    target_set : str
        Which target set the targets belong to.

    Returns
    -------
    float
        Mean z over ``targets``.

    Raises
    ------
    ValueError
        If any requested target is missing from ``target_set``.
    """
    table = seed_fc.loc[seed_fc["target_set"] == target_set, "z"]
    missing = sorted(set(targets) - set(table.index))
    if missing:
        raise ValueError(f"targets not in {target_set!r}: {missing}")
    return float(table.loc[targets].mean())


def sphere_labels_on_grid(
    centers_mm: np.ndarray, radius_mm: float, reference_img: nib.Nifti1Image
) -> np.ndarray:
    """Label array of spheres on a voxel grid (sphere k -> value k + 1).

    A voxel belongs to a sphere if its centre lies within ``radius_mm`` of the
    sphere centre; where spheres overlap, the nearest centre wins, so every
    voxel is in at most one sphere (decision 010).

    Parameters
    ----------
    centers_mm : np.ndarray
        (n_spheres, 3) world coordinates in mm.
    radius_mm : float
        Sphere radius in mm.
    reference_img : nib.Nifti1Image
        Image defining the grid (shape and affine; only the first 3 dims used).

    Returns
    -------
    np.ndarray
        Integer labels with the reference image's 3D shape.

    Raises
    ------
    ValueError
        If a sphere contains no voxel centre.
    """
    shape = reference_img.shape[:3]
    voxels = np.indices(shape).reshape(3, -1).T
    voxel_mm = nib.affines.apply_affine(reference_img.affine, voxels)

    labels = np.zeros(len(voxel_mm), dtype=np.int16)
    nearest = np.full(len(voxel_mm), np.inf)
    for k, center in enumerate(np.asarray(centers_mm, dtype=float)):
        distance = np.linalg.norm(voxel_mm - center, axis=1)
        take = (distance <= radius_mm) & (distance < nearest)
        if not np.any(distance <= radius_mm):
            raise ValueError(f"sphere {k} at {center} contains no voxel centre")
        labels[take] = k + 1
        nearest[take] = distance[take]
    return labels.reshape(shape)


def points_to_parcels(points_mm: np.ndarray, atlas: Atlas) -> list[str | None]:
    """Atlas parcel label at each point (nearest voxel); None outside the parcels.

    Parameters
    ----------
    points_mm : np.ndarray
        (n_points, 3) world coordinates in mm.
    atlas : Atlas
        Integer-labelled atlas.

    Returns
    -------
    list of str or None
        One entry per point.
    """
    img = nib.load(atlas.maps)
    data = np.asarray(img.dataobj).astype(int)
    ijk = np.rint(
        nib.affines.apply_affine(np.linalg.inv(img.affine), points_mm)
    ).astype(int)
    parcels: list[str | None] = []
    for i, j, k in ijk:
        inside = all(0 <= c < n for c, n in zip((i, j, k), data.shape, strict=True))
        value = data[i, j, k] if inside else 0
        parcels.append(atlas.labels[value] if value > 0 else None)
    return parcels


def seed_to_voxel_fc(
    bold_data: np.ndarray, mask: np.ndarray, seed: np.ndarray
) -> np.ndarray:
    """Fisher-z correlation of a seed timeseries with every voxel inside ``mask``.

    Parameters
    ----------
    bold_data : np.ndarray
        4D BOLD data (x, y, z, time).
    mask : np.ndarray
        3D boolean brain mask on the same grid.
    seed : np.ndarray
        Seed timeseries, one value per volume.

    Returns
    -------
    np.ndarray
        z values of the in-mask voxels, in ``bold_data[mask]`` order. Voxels
        with a flat timeseries get NaN.

    Raises
    ------
    ValueError
        If the mask or the seed does not match the BOLD data.
    """
    if mask.shape != bold_data.shape[:3]:
        raise ValueError(f"mask {mask.shape} does not match BOLD {bold_data.shape[:3]}")
    if len(seed) != bold_data.shape[3]:
        raise ValueError(f"seed has {len(seed)} volumes, BOLD has {bold_data.shape[3]}")
    voxels = bold_data[mask].astype(np.float64)
    voxels -= voxels.mean(axis=1, keepdims=True)
    seed_centered = np.asarray(seed, dtype=np.float64) - np.mean(seed)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (
            voxels
            @ seed_centered
            / (np.linalg.norm(voxels, axis=1) * np.linalg.norm(seed_centered))
        )
    return np.arctanh(np.clip(r, -1 + 1e-7, 1 - 1e-7))


# E6 (docs/decisions/014): ventral and dorsal thalamic nuclei, two atlases.
# Saranathan et al. (2021), MNI MaxProb maps, one file per hemisphere; label
# values from CustomAtlas.ctbl (VPM, CL, LD are not in the MNI maps).
SARANATHAN_LABELS = {
    "AV": 2, "VA": 4, "VLa": 5, "VLP": 6, "VPL": 7, "Pul": 8, "LGN": 9,
    "MGN": 10, "CM": 11, "MD": 12, "Hb": 13, "MTT": 14,
}  # fmt: skip
SARANATHAN_GROUPS = {"vTHA": ["VA", "VLa", "VLP", "VPL"], "dTHA": ["AV", "MD", "Pul"]}
SARANATHAN_FILE = (
    "Atlas-Thalamus_space-MNI_hemi-{hemi}_label-AllNuclei_desc-MaxProb.nii.gz"
)
# Tian et al. (2020) subcortex S3, as used by Girn et al. (2026) for the
# thalamus: ventral parcels are THA-V*, dorsal parcels THA-D*.
TIAN_GROUP_PREFIXES = {"vTHA": "THA-V", "dTHA": "THA-D"}


def saranathan_group_masks(atlas_dir: Path | str) -> dict[str, nib.Nifti1Image]:
    """Bilateral ventral (vTHA) and dorsal (dTHA) thalamus masks, Saranathan atlas.

    Parameters
    ----------
    atlas_dir : Path or str
        Folder with the left and right MNI MaxProb files (``SARANATHAN_FILE``).

    Returns
    -------
    dict
        ``"vTHA"`` and ``"dTHA"`` -> binary image in the atlas space (0.5 mm).
    """
    atlas_dir = Path(atlas_dir)
    hemis = [
        nib.load(atlas_dir / SARANATHAN_FILE.format(hemi=h)) for h in ("left", "right")
    ]
    masks = {}
    for group, nuclei in SARANATHAN_GROUPS.items():
        values = [SARANATHAN_LABELS[n] for n in nuclei]
        data = np.zeros(hemis[0].shape, dtype=np.int8)
        for img in hemis:
            data |= np.isin(np.asarray(img.dataobj), values).astype(np.int8)
        masks[group] = nib.Nifti1Image(data, hemis[0].affine)
    return masks


def tian_group_masks(
    atlas_path: Path | str, label_path: Path | str
) -> dict[str, nib.Nifti1Image]:
    """Bilateral ventral (vTHA) and dorsal (dTHA) thalamus masks, Tian S3 atlas.

    ``label_path`` lists one parcel name per line; line k is label value k.
    """
    img = nib.load(atlas_path)
    labels = Path(label_path).read_text().split()
    data = np.asarray(img.dataobj)
    masks = {}
    for group, prefix in TIAN_GROUP_PREFIXES.items():
        values = [
            k for k, name in enumerate(labels, start=1) if name.startswith(prefix)
        ]
        if not values:
            raise ValueError(f"no {prefix}* parcels in {label_path}")
        masks[group] = nib.Nifti1Image(
            np.isin(data, values).astype(np.int8), img.affine
        )
    return masks


def masks_on_grid(
    masks: dict[str, nib.Nifti1Image],
    reference_img: nib.Nifti1Image,
    min_fraction: float = 0.5,
) -> np.ndarray:
    """Integer labels of several masks on a coarser grid (value k + 1 = mask k).

    Each binary mask is resampled with trilinear interpolation, i.e. sampled
    at the centre of every target voxel from the nearest source voxels; a
    voxel goes to the mask with the highest interpolated value, if that value
    is at least ``min_fraction``. This is not an average over the target
    voxel's volume: from a 0.5 mm atlas to the 3 mm BOLD grid it behaves
    almost like nearest-neighbour sampling. Checked for the Saranathan groups
    (2026-10-31): vTHA 155 / dTHA 263 voxels, against 151 / 237 when each
    voxel's true coverage (block average) is thresholded at 0.5; 93-97 % of
    the voxels are shared.
    """
    fractions = np.stack(
        [
            np.asarray(
                image.resample_to_img(
                    image.math_img("img.astype('float32')", img=mask),
                    reference_img,
                    interpolation="linear",
                    force_resample=True,
                    copy_header=True,
                ).dataobj
            )
            for mask in masks.values()
        ]
    )
    labels = np.argmax(fractions, axis=0) + 1
    labels[fractions.max(axis=0) < min_fraction] = 0
    return labels.astype(int)
