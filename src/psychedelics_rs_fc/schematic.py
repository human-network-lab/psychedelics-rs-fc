"""Brain schematics of the tested networks and regions (manuscript Figure 1)
and the H3 effect sizes per target on the brain (Figure 3b).

Cortical networks and seeds (Schaefer 200 parcel sets) are projected to the
full-resolution fsaverage left hemisphere and drawn on the pial surface with
sulcal shading; subcortical seeds are drawn on whole-brain MNI152 slices. Region definitions are the analysis ones (`seeds.py`,
`network.py`), so the figure shows exactly what was tested. The fsaverage mesh
is downloaded once by nilearn (~33 MB, ~/nilearn_data/fsaverage).
"""

from __future__ import annotations

import contextlib
import io

import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
from matplotlib.colors import Colormap, ListedColormap, Normalize, to_hex
from matplotlib.patches import Patch
from nilearn import datasets, image, plotting, surface

from psychedelics_rs_fc.network import parse_network, parse_region

# Networks in the Yeo/Schaefer convention (colour lookup tables of the Schaefer
# 2018 atlas), so readers recognise them. Every seed has its own colour, used
# nowhere else in the figure; within a panel colours are >= 15 OKLab units apart.
REGION_COLORS = {
    "DN_A": "#f0c400",  # 17-network DefaultA (#ffff00), deepened to read on grey
    "DMN": "#cd3e4e",  # 7-network Default
    "CON": "#e69422",  # 7-network Cont
    "SN": "#c43afa",  # 7-network SalVentAttn
    "SMN_B": "#2acca4",  # 17-network SomMotB
    "mPFC": "#1f4e9c",
    "PCC": "#56b4e9",
    "dACC": "#117733",
    "DLPFC": "#8c510a",
    "amygdala": "#c51b7d",
    "caudate": "#004949",
    "putamen": "#6b6ecf",
    "thalamus": "#882255",
    "H3 targets": "#f4bfd1",  # light pink fill under the H3 seeds
}
TARGET_FILL = "#d9d6cc"
SEED_FILL = "#3d3c39"  # H3 effect maps: the seed, kept apart from the diverging scale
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


def render_tight(draw, size: float = 4.0, dpi: int = 400) -> np.ndarray:
    """Render ``draw(fig)`` off-screen and crop the image to its non-white content.

    Returns an RGBA array; used so every brain image in a figure can be placed
    with exactly the same spacing, whatever margins the plotting function leaves.

    Raises
    ------
    ValueError
        If the content touches the canvas edge, i.e. the drawing was clipped.
    """
    fig = plt.figure(figsize=(size, size), dpi=dpi)
    draw(fig)
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba()).copy()
    plt.close(fig)
    content = (rgba[..., :3] < 250).any(axis=2) & (rgba[..., 3] > 0)
    rows, cols = (
        np.flatnonzero(content.any(axis=1)),
        np.flatnonzero(content.any(axis=0)),
    )
    last_row, last_col = content.shape[0] - 1, content.shape[1] - 1
    if rows[0] == 0 or cols[0] == 0 or rows[-1] == last_row or cols[-1] == last_col:
        raise ValueError("drawing touches the canvas edge (clipped)")
    return rgba[rows[0] : rows[-1] + 1, cols[0] : cols[-1] + 1]


def surface_images(
    regions: dict[str, nib.Nifti1Image],
    fsaverage,
    shading: np.ndarray,
    surface_name: str = "pial",
    outlined: dict[str, nib.Nifti1Image] | None = None,
    views: tuple[str, ...] = ("lateral", "medial"),
    colors: list[str] | None = None,
) -> list[np.ndarray]:
    """Left-hemisphere images of ``regions``, one per view (later regions on top).

    ``outlined`` regions get a light fill under the others and a contour on top.
    ``colors`` (one per region) replaces the region colours.
    """
    colors = colors or [REGION_COLORS[name] for name in regions]
    if outlined:
        regions = outlined | regions
        colors = [TARGET_FILL] * len(outlined) + colors
    texture = surface_texture(regions, fsaverage)
    outline = surface_texture(outlined, fsaverage) if outlined else None
    roi_map = np.where(texture > 0, texture, np.nan).astype(float)

    def draw_view(view: str):
        def draw(fig):
            ax = fig.add_axes([0.05, 0.05, 0.9, 0.9], projection="3d")
            plotting.plot_surf_roi(
                fsaverage[surface_name],
                roi_map=roi_map,
                hemi="left",
                view=view,
                cmap=ListedColormap(colors),
                vmin=1,
                vmax=len(regions) + 1,
                bg_map=shading,
                bg_on_data=False,
                axes=ax,
                colorbar=False,
            )
            if outline is not None:
                plotting.plot_surf_contours(
                    fsaverage[surface_name],
                    np.where(outline > 0, 1, 0),
                    hemi="left",
                    levels=[1],
                    colors=[REGION_COLORS[next(iter(outlined))]],
                    axes=ax,
                    figure=fig,
                )
            ax.set_box_aspect(None, zoom=1.2)  # large, with a margin to the canvas

        return draw

    return [render_tight(draw_view(view)) for view in views]


def slice_image(
    regions: dict[str, nib.Nifti1Image],
    display_mode: str,
    cut: float,
    extent: tuple[float, float, float, float] | None = None,
    rotate: bool = False,
    colors: list[str] | None = None,
) -> np.ndarray:
    """One MNI152 slice with ``regions`` drawn on it.

    ``rotate`` turns the image 90 degrees anticlockwise, so an axial slice lies
    horizontally with anterior on the left, as in a lateral view of the left
    hemisphere. ``extent`` (x0, x1, y0, y1 in mm, in the slice's own axes) crops the
    slice to the structures; None keeps the whole brain. ``colors`` (one per
    region) replaces the region colours.
    """
    label_img = regions_to_label_image(list(regions.values()))
    colors = colors or [REGION_COLORS[name] for name in regions]

    def draw(fig):
        display = plotting.plot_roi(
            label_img,
            bg_img=datasets.load_mni152_template(resolution=1),
            display_mode=display_mode,
            cut_coords=[cut],
            cmap=ListedColormap(colors),
            vmin=0.5,
            vmax=len(regions) + 0.5,
            axes=fig.add_subplot(),
            annotate=False,
            draw_cross=False,
            black_bg=False,
            alpha=0.95,
            colorbar=False,
        )
        if extent is not None:
            for slice_axes in display.axes.values():
                slice_axes.ax.set_xlim(extent[0], extent[1])
                slice_axes.ax.set_ylim(extent[2], extent[3])

    image_rgba = render_tight(draw)
    return np.rot90(image_rgba).copy() if rotate else image_rgba


def legend_handles(names: list[str], outlined: tuple[str, ...] = ()) -> list[Patch]:
    """Legend patches in the region colours; ``outlined`` names get an outline patch."""
    return [
        Patch(facecolor=TARGET_FILL, edgecolor=REGION_COLORS[n], linewidth=1.2, label=n)
        if n in outlined
        else Patch(facecolor=REGION_COLORS[n], edgecolor="none", label=n)
        for n in names
    ]


def plot_design_figure(surface_name: str = "pial") -> plt.Figure:
    """Figure 1: the networks and regions of H1-H4.

    Rows: H1 (DN_A with the mPFC and PCC seeds of H1b), H2 (Yeo 7-network
    DMN, CON, SN), H3 (cortical seeds over the light pink Harvard-Oxford
    targets on the surface, amygdala seed on a coronal slice),
    H4 (SMN_B on the lateral surface, it has no medial parcels; caudate,
    putamen and thalamus on an axial slice).
    ``plot_surface_regions(outlined=...)`` can still outline the H3 targets.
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
        targets = load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS)
        subcortical = load_harvard_oxford_regions(
            HO_SUBCORTICAL, bilateral(SUBCORTICAL_SEEDS)
        )
        fsaverage = datasets.load_fsaverage(MESH)
        shading = sulcal_shading()
    img17, img7 = nib.load(atlas17.maps), nib.load(atlas7.maps)
    sub = {
        name: parcel_mask(subcortical, [value])
        for value, name in enumerate(SUBCORTICAL_SEEDS, start=1)
    }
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
            "H1: Within-DMN connectivity",
            {"DN_A": net17["DN_A"], "mPFC": seeds["mPFC"], "PCC": seeds["PCC"]},
            None,
            None,
        ),
        ("b", "H2: DMN between-network connectivity", net7, None, None),
        (
            "c",
            "H3: Emotional-processing seeds and their targets",
            {
                "H3 targets": parcel_mask(
                    targets, list(range(1, len(H3_CORTICAL_TARGETS) + 1))
                )
            }
            | {s: seeds[s] for s in ("mPFC", "PCC", "dACC", "DLPFC")},
            None,
            ({"amygdala": sub["amygdala"]}, "y", -4, None),
        ),
        (
            "d",
            "H4: Subcortical–sensorimotor connectivity",
            {"SMN_B": net17["SMN_B"]},
            None,
            (
                {s: sub[s] for s in ("caudate", "putamen", "thalamus")},
                "z",
                6,
                None,
                True,
            ),
        ),
    ]
    # layout in inches: a 2 x 2 grid of equal panels, one per hypothesis; all
    # images share one scale (the largest that fits the widest panel), sit
    # centred with equal gaps, and the legend runs horizontally underneath
    width, gap, margin = 7.2, 0.14, 0.1
    slice_ratio, max_surface_h = 0.95, 1.0  # slices nearly as tall as the brains
    title_h, legend_h, panel_gap, row_gap = 0.28, 0.4, 0.2, 0.08
    panel_w = (width - panel_gap) / 2

    panels = []
    for letter, title, surf_regions, outlined, slice_spec in rows:
        # SMN_B has no medial parcels, so H4 shows the lateral view only
        views = ("lateral",) if letter == "d" else ("lateral", "medial")
        images = [
            (img, 1.0)
            for img in surface_images(
                surf_regions,
                fsaverage,
                shading,
                surface_name,
                outlined=outlined,
                views=views,
            )
        ]
        if slice_spec:
            images.append((slice_image(*slice_spec), slice_ratio))
        names = list(surf_regions) + (list(slice_spec[0]) if slice_spec else [])
        names += list(outlined or {})
        # background regions (the H3 targets) close the legend
        names = [n for n in names if n != "H3 targets"] + [
            n for n in names if n == "H3 targets"
        ]
        panels.append((letter, title, images, names, tuple(outlined or {})))

    def row_width(images, surface_h: float) -> float:
        widths = [surface_h * r * img.shape[1] / img.shape[0] for img, r in images]
        return sum(widths) + gap * (len(images) - 1)

    widest = max(
        row_width(images, 1.0) - gap * (len(images) - 1)
        for _, _, images, _, _ in panels
    )
    most_gaps = max(gap * (len(images) - 1) for _, _, images, _, _ in panels)
    surface_h = min(max_surface_h, (panel_w - 2 * margin - most_gaps) / widest)
    panel_h = title_h + surface_h + legend_h
    height = 2 * panel_h + row_gap
    fig = plt.figure(figsize=(width, height))

    for index, (letter, title, images, names, outlined_names) in enumerate(panels):
        x0 = (index % 2) * (panel_w + panel_gap)
        top = height - (index // 2) * (panel_h + row_gap)
        y_center = top - title_h - surface_h / 2
        x = x0 + (panel_w - row_width(images, surface_h)) / 2
        for img, ratio in images:
            h = surface_h * ratio
            w = h * img.shape[1] / img.shape[0]
            ax = fig.add_axes(
                [x / width, (y_center - h / 2) / height, w / width, h / height]
            )
            ax.imshow(img, interpolation="lanczos")
            ax.axis("off")
            x += w + gap
        fig.legend(
            handles=legend_handles(names, outlined=outlined_names),
            loc="upper center",
            bbox_to_anchor=(
                (x0 + panel_w / 2) / width,
                (top - title_h - surface_h - 0.04) / height,
            ),
            ncol=len(names),
            fontsize=7.5,
            frameon=False,
            handlelength=1.0,
            columnspacing=0.8,
            handletextpad=0.4,
        )
        fig.text(
            (x0 + margin) / width,
            (top - 0.02) / height,
            letter,
            fontsize=10,
            fontweight="bold",
            va="top",
        )
        fig.text(
            (x0 + margin + 0.2) / width,
            (top - 0.02) / height,
            title,
            fontsize=9,
            va="top",
        )
    return fig


def effect_colors(
    values: list[float], cmap: Colormap, vmin: float, vmax: float
) -> list[str]:
    """Hex colours of ``values`` on ``cmap`` between ``vmin`` and ``vmax`` (clipped)."""
    norm = Normalize(vmin=vmin, vmax=vmax, clip=True)
    return [to_hex(cmap(norm(value))) for value in values]


def h3_effect_images(
    effects, cmap: Colormap, vmin: float = -0.8, vmax: float = 0.8
) -> dict[str, list[np.ndarray]]:
    """Figure 3b: for each H3 seed, its targets coloured by Cohen's d.

    ``effects`` holds d per seed (rows) and target (columns, the keys of
    ``H3_CORTICAL_TARGETS`` and "amygdala"). Each seed gets the lateral and
    medial left pial surface (cortical targets) and a coronal slice at y = -4
    (amygdala target); the seed itself is drawn on top in ``SEED_FILL``, as in
    the analysis, where voxels shared by a seed and a target belong to the seed.
    """
    from psychedelics_rs_fc.parcellation import load_schaefer_atlas
    from psychedelics_rs_fc.seeds import (
        CORTICAL_SEEDS,
        H3_CORTICAL_TARGETS,
        HO_CORTICAL,
        HO_SUBCORTICAL,
        bilateral,
        load_harvard_oxford_regions,
    )

    with contextlib.redirect_stdout(io.StringIO()):
        atlas17 = load_schaefer_atlas(n_rois=200, yeo_networks=17)
        target_img = load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS)
        amygdala_img = load_harvard_oxford_regions(
            HO_SUBCORTICAL, bilateral({"amygdala": "Amygdala"})
        )
        fsaverage = datasets.load_fsaverage(MESH)
        shading = sulcal_shading()
    seeds = schaefer_regions(nib.load(atlas17.maps), atlas17.labels[1:], CORTICAL_SEEDS)
    targets = {
        name: parcel_mask(target_img, [value])
        for value, name in enumerate(H3_CORTICAL_TARGETS, start=1)
    }
    amygdala = {"amygdala": parcel_mask(amygdala_img, [1])}

    images = {}
    for seed in effects.index:
        regions = dict(targets)
        colors = effect_colors(
            [effects.loc[seed, t] for t in targets], cmap, vmin, vmax
        )
        if seed in seeds:
            regions[seed] = seeds[seed]
            colors.append(SEED_FILL)
            slice_colors = effect_colors(
                [effects.loc[seed, "amygdala"]], cmap, vmin, vmax
            )
        else:  # the amygdala seed has no amygdala target
            slice_colors = [SEED_FILL]
        images[seed] = surface_images(regions, fsaverage, shading, colors=colors) + [
            slice_image(amygdala, "y", -4, colors=slice_colors)
        ]
    return images
