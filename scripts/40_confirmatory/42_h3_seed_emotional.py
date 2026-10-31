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
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.seeds import (
    H3_CORTICAL_TARGETS,
    H3_SUBCORTICAL_TARGETS,
    mean_seed_fc,
)
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
SEEDS = ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]
H3_TARGETS = list(H3_CORTICAL_TARGETS) + H3_SUBCORTICAL_TARGETS
TARGET_SET_PRIMARY = "harvardoxford-exclusive"
TARGET_SET_SENSITIVITY = "harvardoxford"
SENSITIVITY_SUFFIX = "overlap"
POWER_ATLAS = "power264"


def targets_for(seed: str) -> list[str]:
    return [target for target in H3_TARGETS if target != seed]


def compute_h3_values(
    subjects: list[str], seed_fc_dir: Path, atlas_name: str
) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        row = {"sub": sub_id}
        for seed in SEEDS:
            seed_fc = pd.read_csv(
                seed_fc_dir
                / make_filename(
                    sub=sub_id,
                    seed=seed,
                    atlas=atlas_name,
                    metric="pearson",
                    suffix="seedfc",
                ),
                sep="\t",
                index_col="target",
            )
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
    out_dir = outputs_dir / "confirmatory" / "h3_seed_emotional"
    if power264 or (n_parcels and n_parcels != primary_parcels):
        out_dir = out_dir / "robustness" / atlas_name
    print(f"cortical seeds from {atlas_name}; outputs in {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    for seed in SEEDS:
        print(
            f"{seed}: {len(targets_for(seed))} targets — {', '.join(targets_for(seed))}"
        )

    values = compute_h3_values(
        cohort["sub"].tolist(), outputs_dir / "seed_fc", atlas_name
    )
    values.to_csv(
        out_dir / make_filename(task=None, desc="h3", suffix="values"),
        sep="\t",
        index=False,
    )
    data = cohort.merge(values, on="sub")

    def family(outcomes: list[str]) -> pd.DataFrame:
        return compare_family(
            data,
            outcomes,
            COVARIATES,
            stats_config["bf_prior_r"],
            stats_config["sesoi_d"],
            stats_config["n_permutations"],
            random_seed=stats_config["random_seed"],
        )

    primary = family(SEEDS)
    for seed in SEEDS:
        out_path = out_dir / make_filename(
            task=None, seed=seed, desc="roi", suffix="stats"
        )
        primary.loc[[seed]].to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")

    sensitivity = family([f"{seed}{SENSITIVITY_SUFFIX}" for seed in SEEDS])
    out_path = out_dir / make_filename(task=None, desc="h3overlap", suffix="stats")
    sensitivity.to_csv(out_path, sep="\t")
    print(f"wrote {out_path}")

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
