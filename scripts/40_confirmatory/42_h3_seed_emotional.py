"""
H3 — Seed-based FC of emotional-processing regions (CQUJR-preregistered).

Seeds: bilateral amygdala (HO combined), dACC (SalVentAttn parcels), DLPFC (CON parcels),
       mPFC (DN_A parcels), PCC (DN_A parcels) — definitions in src/psychedelics_rs_fc/seeds.py.

Tests:
    H3-primary: per seed, mean Fisher-z FC to the Harvard-Oxford target regions
                (ACC, frontal medial cortex, frontal pole, MFG, amygdala, fusiform,
                parahippocampal), with the seed's voxels removed from the targets
                (docs/decisions/010). The amygdala seed has no amygdala target (identical
                regions). FDR across the 5 seeds. Two-tailed.
    H3-sensitivity: the same with targets as in the atlas (overlap included);
                    its own FDR family.
    H3-supplementary (seed-to-voxel maps, FSL randomise, descriptive only) is not
    implemented here.

Reports: Cohen's d, 95% CI, BF (JZS), TOST (SESOI d=0.5).
Primary test: ANCOVA (age, sex, mean FD); permutation test (10,000) as sensitivity.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/seed_fc/sub-*_task-rest_seed-{amygdala,dACC,DLPFC,mPFC,PCC}_atlas-{atlas}_metric-pearson_seedfc.tsv

Outputs:
    outputs/confirmatory/h3_seed_emotional/group_desc-h3_values.tsv
    outputs/confirmatory/h3_seed_emotional/group_seed-{label}_desc-roi_stats.tsv
    outputs/confirmatory/h3_seed_emotional/group_desc-h3overlap_stats.tsv   (sensitivity)

Usage
-----
    python 42_h3_seed_emotional.py
    python 42_h3_seed_emotional.py --n-parcels 400   # Schaefer 400 robustness (§4.2)
    python 42_h3_seed_emotional.py --power264        # Power 264 robustness (§4.2)

See: preregistration_amendment.md §3 H3, docs/decisions/010
"""

import argparse
from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_seed_fc, write_table
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES, FOLDERS, H3_SEEDS
from psychedelics_rs_fc.seeds import (
    H3_CORTICAL_TARGETS,
    H3_SUBCORTICAL_TARGETS,
    mean_seed_fc,
)
from psychedelics_rs_fc.stats import compare_family

H3_TARGETS = list(H3_CORTICAL_TARGETS) + H3_SUBCORTICAL_TARGETS
TARGET_SET_PRIMARY = "harvardoxford-exclusive"
TARGET_SET_SENSITIVITY = "harvardoxford"
SENSITIVITY_SUFFIX = "overlap"
POWER_ATLAS = "power264"


def targets_for(seed: str) -> list[str]:
    return [target for target in H3_TARGETS if target != seed]


def compute_h3_values(
    subjects: list[str], outputs_dir: Path, atlas_name: str
) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        row = {"sub": sub_id}
        for seed in H3_SEEDS:
            seed_fc = read_seed_fc(outputs_dir, sub_id, seed, atlas_name)
            row[seed] = mean_seed_fc(seed_fc, targets_for(seed), TARGET_SET_PRIMARY)
            row[f"{seed}{SENSITIVITY_SUFFIX}"] = mean_seed_fc(
                seed_fc, targets_for(seed), TARGET_SET_SENSITIVITY
            )
        rows.append(row)
    return pd.DataFrame(rows)


def run(config: dict, n_parcels: int | None = None, power264: bool = False) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    primary_parcels = config["parcellation"]["n_parcels_primary"]
    atlas_name = load_schaefer_atlas(
        n_rois=n_parcels or primary_parcels, yeo_networks=17
    ).name
    if power264:
        atlas_name = POWER_ATLAS
    out_dir = outputs_dir / "confirmatory" / FOLDERS["h3"]
    if power264 or (n_parcels and n_parcels != primary_parcels):
        out_dir = out_dir / "robustness" / atlas_name
    print(f"cortical seeds from {atlas_name}; outputs in {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    for seed in H3_SEEDS:
        print(
            f"{seed}: {len(targets_for(seed))} targets — {', '.join(targets_for(seed))}"
        )

    values = compute_h3_values(cohort["sub"].tolist(), outputs_dir, atlas_name)
    write_table(values, out_dir, index=False, desc="h3", suffix="values")
    data = cohort.merge(values, on="sub")
    settings = stats_settings(config)

    primary = compare_family(data, H3_SEEDS, COVARIATES, **settings)
    for seed in H3_SEEDS:
        write_table(primary.loc[[seed]], out_dir, seed=seed, desc="roi", suffix="stats")

    overlap = [f"{seed}{SENSITIVITY_SUFFIX}" for seed in H3_SEEDS]
    sensitivity = compare_family(data, overlap, COVARIATES, **settings)
    write_table(sensitivity, out_dir, desc="h3overlap", suffix="stats")

    print(primary.T.to_string())
    print("\noverlap included (sensitivity):")
    print(sensitivity.T.to_string())


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--n-parcels",
        type=int,
        help="Schaefer parcel count (default: primary from config); "
        "a non-primary atlas writes to <out_dir>/robustness/<atlas>/",
    )
    parser.add_argument(
        "--power264",
        action="store_true",
        help="Power 264 spheres instead of Schaefer parcels (robustness, §4.2); "
        "run 22_seed_timeseries.py --power264 first",
    )
    args = parser.parse_args()

    run(load_config(), args.n_parcels, args.power264)


if __name__ == "__main__":
    main()
