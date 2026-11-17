"""
Overlap of the confirmatory regions between the two template spaces of the atlases.

The Schaefer and Harvard-Oxford atlases come from nilearn in FSL's
MNI152NLin6Asym; the BOLD data are in MNI152NLin2009cAsym. TemplateFlow has the
same atlases in MNI152NLin2009cAsym (docs/decisions/019). For every unit that
enters a confirmatory test, both versions are resampled to the BOLD grid
(nearest neighbour, as in 20 and 22) and compared:

    containment       share of the unit's voxels in the current (nilearn) version
                      that lie in the same unit in the 2009cAsym version
    dice              Dice coefficient of the two versions (descriptive)
    shift_reference   containment of the current unit in itself shifted by one
                      voxel, mean over the six axis directions

Rule of decision 019, fixed before this script was first run: if any unit has a
containment below its shift_reference, the confirmatory analysis moves to the
2009cAsym atlases. No group data are read; one cleaned BOLD image gives the grid.

Inputs:
    outputs/cleaned/sub-*_task-rest_desc-cleaned_bold.nii.gz   (grid of the first file)
    <paths.atlases>/templateflow/                               (decision 019)

Outputs:
    outputs/qc/atlas_space_overlap.tsv   (unit, used_in, n_voxels_current,
        n_voxels_2009c, containment, dice, shift_reference, below_reference)

Usage
-----
    python 39_atlas_space_overlap.py
"""

import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.network import select_parcels
from psychedelics_rs_fc.parcellation import (
    NILEARN_SPACE,
    TEMPLATEFLOW_SPACE,
    Atlas,
    containment,
    dice,
    load_schaefer_atlas,
    shift_containment,
)
from psychedelics_rs_fc.seeds import (
    CORTICAL_SEEDS,
    H3_CORTICAL_TARGETS,
    HO_CORTICAL,
    HO_SUBCORTICAL,
    SUBCORTICAL_SEEDS,
    bilateral,
    cortical_seed_parcels,
    load_harvard_oxford_regions,
    resample_labels_to_grid,
)

# unit -> the tests it enters, in table order
USED_IN = {
    "DN_A": "H1a",
    "mPFC": "H1b; H3 seed",
    "PCC": "H1b; H3 seed",
    "DMN": "H2a, H2b",
    "CON": "H2a",
    "SN": "H2b",
    "dACC": "H3 seed",
    "DLPFC": "H3 seed",
    "amygdala": "H3 seed and target",
    "ACC": "H3 target",
    "FMC": "H3 target",
    "frontalpole": "H3 target",
    "MFG": "H3 target",
    "fusiform": "H3 target",
    "parahippocampal": "H3 target",
    "caudate": "H4a seed",
    "putamen": "H4b seed",
    "thalamus": "H4c seed",
    "SMN_B": "H4 target",
}

# H2 networks in the Yeo 7-network labels
NETWORKS_7 = {"DMN": "Default", "CON": "Cont", "SN": "SalVentAttn"}


def parcel_mask(grid: np.ndarray, atlas: Atlas, parcels: list[str]) -> np.ndarray:
    """Voxels of the grid that belong to any of ``parcels``."""
    return np.isin(grid, [atlas.labels.index(parcel) for parcel in parcels])


def unit_masks(reference_img: nib.Nifti1Image, source: dict) -> dict[str, np.ndarray]:
    """Mask of every confirmatory unit on the BOLD grid, from the atlases in one space."""
    atlas17 = load_schaefer_atlas(n_rois=200, yeo_networks=17, **source)
    atlas7 = load_schaefer_atlas(n_rois=200, yeo_networks=7, **source)
    grid17 = resample_labels_to_grid(nib.load(atlas17.maps), reference_img)
    grid7 = resample_labels_to_grid(nib.load(atlas7.maps), reference_img)
    labels17, labels7 = atlas17.labels[1:], atlas7.labels[1:]

    masks = {"DN_A": parcel_mask(grid17, atlas17, select_parcels(labels17, "DefaultA"))}
    for seed, parcels in cortical_seed_parcels(labels17, CORTICAL_SEEDS).items():
        masks[seed] = parcel_mask(grid17, atlas17, parcels)
    for unit, network in NETWORKS_7.items():
        masks[unit] = parcel_mask(grid7, atlas7, select_parcels(labels7, network))
    masks["SMN_B"] = parcel_mask(grid17, atlas17, select_parcels(labels17, "SomMotB"))

    subcortical = resample_labels_to_grid(
        load_harvard_oxford_regions(
            HO_SUBCORTICAL, bilateral(SUBCORTICAL_SEEDS), **source
        ),
        reference_img,
    )
    for value, seed in enumerate(SUBCORTICAL_SEEDS, start=1):
        masks[seed] = subcortical == value
    targets = resample_labels_to_grid(
        load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS, **source),
        reference_img,
    )
    for value, target in enumerate(H3_CORTICAL_TARGETS, start=1):
        masks[target] = targets == value
    return masks


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    bold_paths = sorted(
        (outputs_dir / "cleaned").glob("sub-*_task-rest_desc-cleaned_bold.nii.gz")
    )
    if not bold_paths:
        sys.exit("no cleaned BOLD found — run 11_scrub_and_bandpass.py first")
    reference_img = nib.load(bold_paths[0]).slicer[..., 0]

    current = unit_masks(reference_img, {"space": NILEARN_SPACE})
    data_space = unit_masks(
        reference_img,
        {"space": TEMPLATEFLOW_SPACE, "atlas_dir": config["paths"]["atlases"]},
    )

    rows = []
    for unit, used_in in USED_IN.items():
        mask, other = current[unit], data_space[unit]
        share, reference = containment(mask, other), shift_containment(mask)
        rows.append(
            {
                "unit": unit,
                "used_in": used_in,
                "n_voxels_current": int(mask.sum()),
                "n_voxels_2009c": int(other.sum()),
                "containment": share,
                "dice": dice(mask, other),
                "shift_reference": reference,
                "below_reference": share < reference,
            }
        )
    table = pd.DataFrame(rows)

    out_path = outputs_dir / "qc" / "atlas_space_overlap.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False, float_format="%.4f")
    print(table.to_string(index=False, float_format="%.3f"))
    print(f"wrote {out_path}")
    if table["below_reference"].any():
        below = ", ".join(table.loc[table["below_reference"], "unit"])
        print(f"rule (decision 019): below the reference: {below} — the primary")
        print("  analysis moves to the MNI152NLin2009cAsym atlases")
    else:
        print("rule (decision 019): every unit at or above its reference — the primary")
        print("  analysis stays; MNI152NLin2009cAsym runs as a sensitivity variant")


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
