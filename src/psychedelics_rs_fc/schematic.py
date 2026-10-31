"""Brain schematics of the tested networks and regions (manuscript Figure 1).

Cortical networks and seeds (Schaefer 200 parcel sets) are projected to the
full-resolution fsaverage left hemisphere and drawn on the pial surface with
sulcal shading; subcortical seeds are drawn on cropped MNI152 slices. Region definitions are the analysis ones (`seeds.py`,
`network.py`), so the figure shows exactly what was tested. The fsaverage mesh
is downloaded once by nilearn (~33 MB, ~/nilearn_data/fsaverage).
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
MESH = "fsaverage"  # 163,842 vertices per hemisphere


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


def surface_texture(regions: dict[str, nib.Nifti1Image], fsaverage) -> np.ndarray:
    """Region index per left-hemisphere vertex (0 = none), later regions on top.

    Each region is sampled across the cortical ribbon (white to pial surface)
    and kept where it covers at least 10 % of the samples.
    """
    pial, white = (
        fsaverage["pial"].parts["left"],
        fsaverage["white_matter"].parts["left"],
    )
    texture = np.zeros(pial.n_vertices, dtype=int)
    for value, mask in enumerate(regions.values(), start=1):
        coverage = surface.vol_to_surf(
            image.math_img("(img > 0).astype('float32')", img=mask),
            pial,
            inner_mesh=white,
            interpolation="linear",
        )
        texture[np.nan_to_num(coverage) >= 0.1] = value
    return texture


def sulcal_shading(mesh: str = MESH) -> np.ndarray:
    """Light grey background per left-hemisphere vertex from sulcal depth.

    Values lie in [0.10, 0.50], which nilearn draws as-is on its reversed grey
    map: gyri light, sulci mid grey.
    """
    sulc = datasets.load_fsaverage_data(mesh=mesh, data_type="sulcal")
    depth = np.asarray(sulc.data.parts["left"], dtype=float)
    return 0.10 + 0.40 * (depth - depth.min()) / (depth.max() - depth.min())


def plot_surface_regions(
    regions: dict[str, nib.Nifti1Image],
    axes: list,
    fsaverage,
    shading: np.ndarray,
    surface_name: str = "pial",
    zoom: float = 1.45,
) -> None:
    """Draw regions on the left hemisphere, lateral and medial views.

    ``axes`` are two 3-D axes; regions are drawn in dict order (later on top).
    """
    texture = surface_texture(regions, fsaverage)
    cmap = ListedColormap([REGION_COLORS[name] for name in regions])
    for ax, view in zip(axes, ("lateral", "medial"), strict=True):
        plotting.plot_surf_roi(
            fsaverage[surface_name],
            roi_map=np.where(texture > 0, texture, np.nan).astype(float),
            hemi="left",
            view=view,
            cmap=cmap,
            vmin=1,
            vmax=len(regions) + 1,
            bg_map=shading,
            bg_on_data=False,
            axes=ax,
            colorbar=False,
        )
        ax.set_box_aspect(None, zoom=zoom)
        # the mesh has ~330k faces: store it as an image (savefig.dpi) in vector
        # files, keeping text and legends as vectors
        for collection in ax.collections:
            collection.set_rasterized(True)


def plot_slice_regions(
    regions: dict[str, nib.Nifti1Image],
    ax,
    display_mode: str,
    cut: float,
    extent: tuple[float, float, float, float],
) -> None:
    """Draw regions on one MNI152 slice, cropped to ``extent`` (mm: x0, x1, y0, y1)."""
    label_img = regions_to_label_image(list(regions.values()))
    display = plotting.plot_roi(
        label_img,
        bg_img=datasets.load_mni152_template(resolution=1),
        display_mode=display_mode,
        cut_coords=[cut],
        cmap=ListedColormap([REGION_COLORS[name] for name in regions]),
        vmin=0.5,
        vmax=len(regions) + 0.5,
        axes=ax,
        annotate=False,
        draw_cross=False,
        black_bg=False,
        alpha=0.95,
        colorbar=False,
    )
    for slice_axes in display.axes.values():
        slice_axes.ax.set_xlim(extent[0], extent[1])
        slice_axes.ax.set_ylim(extent[2], extent[3])


def legend_handles(names: list[str]) -> list[Patch]:
    """Legend patches in the region colours."""
    return [Patch(facecolor=REGION_COLORS[n], edgecolor="none", label=n) for n in names]


def plot_design_figure(surface_name: str = "pial") -> plt.Figure:
    """Figure 1: the networks and regions of H1-H4.

    Rows: H1 (DN_A with the mPFC and PCC seeds of H1b), H2 (Yeo 7-network
    DMN, CON, SN), H3 (cortical seeds and Harvard-Oxford targets on the
    surface; amygdala seed on a coronal slice), H4 (SMN_B on the surface;
    caudate, putamen and thalamus on an axial slice).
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
        subcortical = load_harvard_oxford_regions(
            HO_SUBCORTICAL, bilateral(SUBCORTICAL_SEEDS)
        )
        targets = load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS)
        fsaverage = datasets.load_fsaverage(MESH)
        shading = sulcal_shading()
    img17, img7 = nib.load(atlas17.maps), nib.load(atlas7.maps)
    sub = {
        name: parcel_mask(subcortical, [value])
        for value, name in enumerate(SUBCORTICAL_SEEDS, start=1)
    }
    target_mask = parcel_mask(targets, list(range(1, len(H3_CORTICAL_TARGETS) + 1)))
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
            "a",
            "H1  Within-DMN connectivity",
            {"DN_A": net17["DN_A"], "mPFC": seeds["mPFC"], "PCC": seeds["PCC"]},
            None,
        ),
        ("b", "H2  DMN between-network connectivity", net7, None),
        (
            "c",
            "H3  Seeds of emotional processing",
            {"H3 targets": target_mask}
            | {s: seeds[s] for s in ("mPFC", "PCC", "dACC", "DLPFC")},
            ({"amygdala": sub["amygdala"]}, "y", -4, (-40, 40, -40, 20)),
        ),
        (
            "d",
            "H4  Subcortical–sensorimotor connectivity",
            {"SMN_B": net17["SMN_B"]},
            (
                {s: sub[s] for s in ("caudate", "putamen", "thalamus")},
                "z",
                6,
                (-40, 40, -45, 35),
            ),
        ),
    ]
    fig = plt.figure(figsize=(7.4, 8.0))
    grid = fig.add_gridspec(
        len(rows), 4, width_ratios=[1, 1, 0.62, 0.9], hspace=0.1, wspace=0.02
    )
    for row, (letter, title, surf_regions, slice_spec) in enumerate(rows):
        axes = [fig.add_subplot(grid[row, c], projection="3d") for c in range(2)]
        plot_surface_regions(surf_regions, axes, fsaverage, shading, surface_name)
        names = [n for n in surf_regions if n != "H3 targets"]
        column = 2
        if slice_spec:
            slice_regions, mode, cut, extent = slice_spec
            plot_slice_regions(
                slice_regions, fig.add_subplot(grid[row, 2]), mode, cut, extent
            )
            names += list(slice_regions)
            column = 3
        names += ["H3 targets"] if "H3 targets" in surf_regions else []
        legend_ax = fig.add_subplot(grid[row, column])
        legend_ax.axis("off")
        legend_ax.legend(
            handles=legend_handles(names),
            loc="center left",
            fontsize=7.5,
            frameon=False,
            handlelength=1.2,
        )
        box = axes[0].get_position()
        fig.text(box.x0, box.y1, letter, fontsize=10, fontweight="bold", va="bottom")
        fig.text(box.x0 + 0.03, box.y1, title, fontsize=9, va="bottom")
    return fig
