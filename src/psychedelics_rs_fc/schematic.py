"""Brain schematics of the tested networks and regions (manuscript Figure 1).

Cortical regions (Schaefer 200 networks and parcel sets, Harvard-Oxford H3
targets) are projected to the fsaverage5 left hemisphere and drawn on the
inflated surface; subcortical regions (Harvard-Oxford) are drawn on MNI152
slices. Region definitions are the analysis ones (`seeds.py`, `network.py`),
so the figure shows exactly what was tested.
"""

from __future__ import annotations

import contextlib
import io

import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from nilearn import datasets, image, plotting, surface

from psychedelics_rs_fc.network import parse_network, parse_region

# Networks in the Yeo/Schaefer convention (colour lookup tables of the Schaefer
# 2018 atlas), so readers recognise them; seeds and subcortical regions take
# validated categorical colours outside that set.
REGION_COLORS = {
    "DN_A": "#ffff00",  # 17-network DefaultA
    "DMN": "#cd3e4e",  # 7-network Default
    "CON": "#e69422",  # 7-network Cont
    "SN": "#c43afa",  # 7-network SalVentAttn
    "SMN_B": "#2acca4",  # 17-network SomMotB
    "mPFC": "#e34948",
    "PCC": "#6250d6",
    "dACC": "#1baf7a",
    "DLPFC": "#008300",
    "amygdala": "#e87ba4",
    "caudate": "#e34948",
    "putamen": "#eda100",
    "thalamus": "#6250d6",
    "H3 targets": "#8f8e88",
}
SURFACE_BG = "#f2f1ee"


def parcel_mask(label_img: nib.Nifti1Image, label_values: list[int]) -> nib.Nifti1Image:
    """Binary image of the voxels carrying any of ``label_values``."""
    data = np.isin(np.asarray(label_img.dataobj), label_values).astype(np.int16)
    return nib.Nifti1Image(data, label_img.affine)


def regions_to_label_image(masks: list[nib.Nifti1Image]) -> nib.Nifti1Image:
    """One integer label image from binary masks; later masks draw over earlier ones.

    Raises
    ------
    ValueError
        If no mask is given.
    """
    if not masks:
        raise ValueError("no masks given")
    reference = masks[0]
    labels = np.zeros(reference.shape, dtype=np.int16)
    for value, mask in enumerate(masks, start=1):
        mask = image.resample_to_img(mask, reference, interpolation="nearest")
        labels[np.asarray(mask.dataobj) > 0] = value
    return nib.Nifti1Image(labels, reference.affine)


def schaefer_regions(
    atlas_img: nib.Nifti1Image, labels: list[str], selectors: dict[str, list[tuple]]
) -> dict[str, nib.Nifti1Image]:
    """Masks of Schaefer parcel sets.

    ``selectors`` maps a region name to (network, region) pairs; ``region``
    None takes the whole network (e.g. ``{"DMN": [("Default", None)]}``).
    """
    masks = {}
    for name, pairs in selectors.items():
        values = [
            index + 1
            for index, label in enumerate(labels)
            if any(
                parse_network(label) == network
                and (region is None or parse_region(label) == region)
                for network, region in pairs
            )
        ]
        masks[name] = parcel_mask(atlas_img, values)
    return masks


def plot_surface_regions(
    regions: dict[str, nib.Nifti1Image],
    axes: list,
    fsaverage=None,
    views: tuple[str, ...] = ("lateral", "medial"),
) -> None:
    """Draw regions on the left inflated surface, one 3-D axis per view.

    Regions are drawn in dict order; later ones cover earlier ones. The
    background is a light two-tone sulcal map.
    """
    fsaverage = fsaverage or datasets.load_fsaverage("fsaverage5")
    # each region is sampled across the cortical ribbon (white to pial) and kept
    # where it covers at least 10 % of the samples; later regions win
    n_vertices = fsaverage["pial"].parts["left"].n_vertices
    texture = np.zeros(n_vertices, dtype=int)
    for value, mask in enumerate(regions.values(), start=1):
        coverage = surface.vol_to_surf(
            image.math_img("(img > 0).astype('float32')", img=mask),
            fsaverage["pial"].parts["left"],
            inner_mesh=fsaverage["white_matter"].parts["left"],
            interpolation="linear",
        )
        texture[np.nan_to_num(coverage) >= 0.1] = value
    colors = [REGION_COLORS[name] for name in regions]
    cmap = ListedColormap(colors)
    sulc = datasets.load_fsaverage_data(mesh="fsaverage5", data_type="sulcal")
    sulc_left = np.asarray(sulc.data.parts["left"], dtype=float)
    # values in [0, 1] are used as-is on nilearn's grey_r map: 0.24 sulci, 0.10 gyri
    light_bg = np.where(sulc_left > 0, 0.24, 0.10)
    for ax, view in zip(axes, views, strict=True):
        plotting.plot_surf_roi(
            fsaverage["inflated"],
            roi_map=np.where(texture > 0, texture, np.nan).astype(
                float
            ),  # NaN = no region
            hemi="left",
            view=view,
            cmap=cmap,
            vmin=1,
            vmax=len(colors) + 1,
            bg_map=light_bg,
            bg_on_data=False,
            axes=ax,
            colorbar=False,
        )


def plot_volume_regions(
    regions: dict[str, nib.Nifti1Image], ax, display_mode: str = "y", cut: float = -8
) -> None:
    """Draw subcortical regions on one MNI152 slice."""
    label_img = regions_to_label_image(list(regions.values()))
    cmap = ListedColormap([REGION_COLORS[name] for name in regions])
    plotting.plot_roi(
        label_img,
        bg_img=datasets.load_mni152_template(resolution=1),
        display_mode=display_mode,
        cut_coords=[cut],
        cmap=cmap,
        vmin=0.5,
        vmax=len(regions) + 0.5,
        axes=ax,
        annotate=False,
        draw_cross=False,
        black_bg=False,
        alpha=0.95,
        colorbar=False,
    )


def legend_handles(names: list[str]) -> list[Patch]:
    """Legend patches in the region colours."""
    return [Patch(facecolor=REGION_COLORS[n], edgecolor="none", label=n) for n in names]


def plot_design_figure() -> plt.Figure:
    """Figure 1: the networks and regions of H1-H4 (left hemisphere, MNI slices).

    Rows: H1 (DN_A with the mPFC and PCC seeds of H1b), H2 (Yeo 7-network
    DMN, CON, SN), H3 (cortical seeds and Harvard-Oxford targets on the
    surface, amygdala on a coronal slice), H4 (SMN_B and the subcortical
    seeds on an axial slice). Downloads nothing beyond the cached atlases.
    """
    from psychedelics_rs_fc.parcellation import load_schaefer_atlas
    from psychedelics_rs_fc.seeds import (
        CORTICAL_SEEDS,
        H3_CORTICAL_TARGETS,
        HO_CORTICAL,
        HO_SUBCORTICAL,
        SUBCORTICAL_SEEDS,
        bilateral,
        load_harvard_oxford_regions,
    )

    # nilearn's fetchers print the local data directory; keep it out of notebooks
    with contextlib.redirect_stdout(io.StringIO()):
        atlas17 = load_schaefer_atlas(n_rois=200, yeo_networks=17)
        atlas7 = load_schaefer_atlas(n_rois=200, yeo_networks=7)
        img17, img7 = nib.load(atlas17.maps), nib.load(atlas7.maps)
        subcortical = load_harvard_oxford_regions(
            HO_SUBCORTICAL, bilateral(SUBCORTICAL_SEEDS)
        )
        sub = {
            name: parcel_mask(subcortical, [value])
            for value, name in enumerate(SUBCORTICAL_SEEDS, start=1)
        }
        targets = parcel_mask(
            load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS),
            list(range(1, len(H3_CORTICAL_TARGETS) + 1)),
        )
    seeds = schaefer_regions(img17, atlas17.labels[1:], CORTICAL_SEEDS)
    net17 = schaefer_regions(
        img17,
        atlas17.labels[1:],
        {"DN_A": [("DefaultA", None)], "SMN_B": [("SomMotB", None)]},
    )
    net7 = schaefer_regions(
        img7,
        atlas7.labels[1:],
        {
            "DMN": [("Default", None)],
            "CON": [("Cont", None)],
            "SN": [("SalVentAttn", None)],
        },
    )
    rows = [
        (
            "a  H1 · within-DMN",
            {"DN_A": net17["DN_A"], "mPFC": seeds["mPFC"], "PCC": seeds["PCC"]},
            None,
        ),
        ("b  H2 · DMN between-network", net7, None),
        (
            "c  H3 · emotional-processing seeds",
            {"H3 targets": targets}
            | {s: seeds[s] for s in ("mPFC", "PCC", "dACC", "DLPFC")},
            {"amygdala": sub["amygdala"]},
        ),
        (
            "d  H4 · subcortical–sensorimotor",
            {"SMN_B": net17["SMN_B"]},
            {s: sub[s] for s in ("caudate", "putamen", "thalamus")},
        ),
    ]
    fsaverage = datasets.load_fsaverage("fsaverage5")
    fig = plt.figure(figsize=(7.4, 7.6))
    grid = fig.add_gridspec(
        len(rows), 5, width_ratios=[1, 1, 1, 0.85, 0.95], hspace=0.12, wspace=0.0
    )
    for row, (title, surf_regions, volume_regions) in enumerate(rows):
        views = (
            ("lateral", "medial", "ventral")
            if "H3 targets" in surf_regions
            else (
                "lateral",
                "medial",
            )
        )
        axes = [
            fig.add_subplot(grid[row, c], projection="3d") for c in range(len(views))
        ]
        plot_surface_regions(surf_regions, axes, fsaverage, views)
        column = len(views)
        if volume_regions:
            amygdala = "amygdala" in volume_regions
            plot_volume_regions(
                volume_regions,
                fig.add_subplot(grid[row, column]),
                display_mode="y" if amygdala else "z",
                cut=-4 if amygdala else 6,
            )
            column += 1
        legend_ax = fig.add_subplot(grid[row, column])
        legend_ax.axis("off")
        order = [n for n in surf_regions if n != "H3 targets"] + list(
            volume_regions or {}
        )
        order += ["H3 targets"] if "H3 targets" in surf_regions else []
        legend_ax.legend(
            handles=legend_handles(order),
            loc="center left",
            fontsize=7.5,
            frameon=False,
            handlelength=1.2,
        )
        box = axes[0].get_position()
        fig.text(
            box.x0, box.y1 - 0.005, title, fontsize=9, fontweight="bold", va="bottom"
        )
    return fig
