"""
E6 — Thalamic nuclei specificity (EXPLORATORY).

Seed-to-parcel FC from the ventral (vTHA) and dorsal (dTHA) thalamus to the
SMN_B parcels, as for H4c but with nucleus groups instead of the whole thalamus
(motivated by Girn et al., 2026). Two atlases (docs/decisions/014):
    primary      Saranathan et al. (2021), as registered; vTHA = VA, VLa, VLP,
                 VPL; dTHA = AV, MD, Pul (bilateral)
    sensitivity  Tian et al. (2020) subcortex S3, the parcellation Girn et al.
                 used; vTHA = THA-V* parcels, dTHA = THA-D* parcels
Each group's mean signal is correlated with every SMN_B parcel (Schaefer 200,
17 networks) and the Fisher-z values are averaged, as in H4. Nucleus masks are
resampled to the BOLD grid by trilinear interpolation, threshold 0.5
(seeds.masks_on_grid; close to nearest-neighbour sampling, decision 014).

Statistics as for the confirmatory tests (ANCOVA with age, sex, mean FD;
permutation; Cohen's d; JZS BF; TOST); two-tailed; FDR over {vTHA, dTHA}
within each atlas. Exploratory: no confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/cleaned/sub-*_task-rest_desc-cleaned_bold.nii.gz
    outputs/timeseries/sub-*_task-rest_atlas-schaefer200-17networks_timeseries.tsv
    paths.atlases/saranathan2021/ (MNI MaxProb maps), paths.atlases/tian2020/ (S3, 2009cAsym)

Outputs:
    outputs/exploratory/e6_thalamic_nuclei/group_desc-e6_values.tsv
    outputs/exploratory/e6_thalamic_nuclei/group_desc-e6saranathan_stats.tsv
    outputs/exploratory/e6_thalamic_nuclei/group_desc-e6tian_stats.tsv

Usage
-----
    python 55_e6_thalamic_nuclei.py

See: preregistration/osf_28mjc_registered.md (E6); docs/decisions/014
"""

import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.network import select_parcels
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.seeds import (
    masks_on_grid,
    region_mean_timeseries,
    saranathan_group_masks,
    seed_to_targets_fc,
    tian_group_masks,
)
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
ATLAS = "schaefer200-17networks"
TARGET_NETWORK = "SomMotB"
TIAN_FILES = ("Tian_Subcortex_S3_3T_2009cAsym.nii.gz", "Tian_Subcortex_S3_3T_label.txt")


def thalamic_atlases(atlas_dir: Path) -> dict[str, dict[str, nib.Nifti1Image]]:
    """Ventral and dorsal thalamus masks of both atlases, keyed by atlas suffix."""
    tian_dir = atlas_dir / "tian2020"
    return {
        "saranathan": saranathan_group_masks(atlas_dir / "saranathan2021"),
        "tian": tian_group_masks(tian_dir / TIAN_FILES[0], tian_dir / TIAN_FILES[1]),
    }


def compute_e6_values(
    subjects: list[str], outputs_dir: Path, atlas_dir: Path
) -> pd.DataFrame:
    atlases = thalamic_atlases(atlas_dir)
    labels = None
    rows = []
    for sub_id in subjects:
        bold_img = nib.load(
            outputs_dir
            / "cleaned"
            / make_filename(sub=sub_id, desc="cleaned", suffix="bold", ext="nii.gz")
        )
        if labels is None:
            reference = bold_img.slicer[..., 0]
            labels = {
                name: masks_on_grid(masks, reference) for name, masks in atlases.items()
            }
            for name, lab in labels.items():
                counts = {
                    g: int((lab == k).sum()) for k, g in enumerate(atlases[name], 1)
                }
                print(f"{name}: voxels {counts}")
        parcel_ts = pd.read_csv(
            outputs_dir
            / "timeseries"
            / make_filename(sub=sub_id, atlas=ATLAS, suffix="timeseries"),
            sep="\t",
        )
        smnb = parcel_ts[select_parcels(parcel_ts.columns.tolist(), TARGET_NETWORK)]
        bold = bold_img.get_fdata(dtype=np.float32)
        row = {"sub": sub_id}
        for name, lab in labels.items():
            groups = region_mean_timeseries(bold, lab, list(atlases[name]))
            for group in groups:
                z = seed_to_targets_fc(groups[group], smnb)
                row[f"e6{group.lower()}{'' if name == 'saranathan' else name}"] = float(
                    z.mean()
                )
        rows.append(row)
        print(
            f"{sub_id}: "
            + ", ".join(f"{k}={v:.3f}" for k, v in row.items() if k != "sub")
        )
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e6_thalamic_nuclei"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    values = compute_e6_values(
        cohort["sub"].tolist(), outputs_dir, Path(config["paths"]["atlases"])
    )
    values.to_csv(
        out_dir / make_filename(task=None, desc="e6", suffix="values"),
        sep="\t",
        index=False,
    )
    data = cohort.merge(values, on="sub")

    results = []
    for desc, outcomes in {
        "e6saranathan": ["e6vtha", "e6dtha"],
        "e6tian": ["e6vthatian", "e6dthatian"],
    }.items():
        family = compare_family(
            data,
            outcomes,
            COVARIATES,
            stats_config["bf_prior_r"],
            stats_config["sesoi_d"],
            stats_config["n_permutations"],
            random_seed=stats_config["random_seed"],
        )
        out_path = out_dir / make_filename(task=None, desc=desc, suffix="stats")
        family.to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
