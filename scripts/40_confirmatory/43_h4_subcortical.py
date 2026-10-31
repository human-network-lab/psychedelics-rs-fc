"""
H4 — Subcortical seed-based FC: caudate, putamen, thalamus (NEW — this amendment).

Motivation: Girn et al. (2026) mega-analysis. No GSR pipeline (see decision 001).

Tests (outcome = mean seed-to-parcel Fisher-z over SMN_B parcels):
    H4a (caudate -> SMN_B):  one-tailed, users > non-users (preregistered)
    H4b (putamen -> SMN_B):  one-tailed, users > non-users (preregistered)
    H4c (thalamus -> SMN_B): two-tailed null-replication test; primary quantity BF01

Seeds: bilateral caudate / putamen / whole-thalamus (Harvard-Oxford, 50% threshold).
Target: SMN_B parcels (Schaefer 200, 17-network; 15 parcels).
FDR correction across {H4a, H4b, H4c}.
Primary test: ANCOVA (age, sex, mean FD); permutation test (10,000) as sensitivity.
Also written: the same family with H4a/b two-tailed (group_desc-h4twotailed_stats.tsv),
as a sensitivity result (decision 005: one-tailed, as registered on OSF 28mjc).

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/seed_fc/sub-*_task-rest_seed-{caudate,putamen,thalamus}_atlas-{atlas}_metric-pearson_seedfc.tsv

Outputs:
    outputs/confirmatory/h4_subcortical/group_desc-h4_values.tsv
    outputs/confirmatory/h4_subcortical/group_seed-caudate_desc-smnb_stats.tsv
    outputs/confirmatory/h4_subcortical/group_seed-putamen_desc-smnb_stats.tsv
    outputs/confirmatory/h4_subcortical/group_seed-thalamus_desc-smnb_stats.tsv
    outputs/confirmatory/h4_subcortical/group_desc-h4twotailed_stats.tsv

Usage
-----
    python 43_h4_subcortical.py
    python 43_h4_subcortical.py --n-parcels 400   # Schaefer 400 robustness (§4.2)
    python 43_h4_subcortical.py --power264        # Power 264 robustness (§4.2)

See: preregistration_amendment.md §3 H4
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.network import parse_network, select_parcels
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.seeds import mean_seed_fc
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
TARGET_NETWORK = "SomMotB"
SEEDS = {"h4a": "caudate", "h4b": "putamen", "h4c": "thalamus"}
PREREGISTERED_ALTERNATIVES = {"h4a": "greater", "h4b": "greater"}
POWER_ATLAS = "power264"


def compute_h4_values(
    subjects: list[str], seed_fc_dir: Path, atlas_name: str, smnb: list[str]
) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        row = {"sub": sub_id}
        for outcome, seed in SEEDS.items():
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
            row[outcome] = mean_seed_fc(seed_fc, smnb, atlas_name)
        rows.append(row)
    return pd.DataFrame(rows)


def power_spheres_in_network(timeseries_dir: Path, network: str) -> list[str]:
    """Power spheres whose centre lies in a Schaefer 200 parcel of ``network``."""
    assignment = pd.read_csv(
        timeseries_dir
        / make_filename(
            task=None, atlas=POWER_ATLAS, desc="schaefer200", suffix="assignment"
        ),
        sep="\t",
    ).dropna(subset=["parcel"])
    in_network = assignment["parcel"].map(parse_network) == network
    return assignment.loc[in_network, "roi"].tolist()


def run(config: dict, n_parcels: int | None = None, power264: bool = False) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    primary_parcels = config["parcellation"]["n_parcels_primary"]
    atlas = load_schaefer_atlas(n_rois=n_parcels or primary_parcels, yeo_networks=17)
    atlas_name = POWER_ATLAS if power264 else atlas.name
    out_dir = outputs_dir / "confirmatory" / "h4_subcortical"
    if power264 or (n_parcels and n_parcels != primary_parcels):
        out_dir = out_dir / "robustness" / atlas_name
    print(f"SMN_B from {atlas_name}; outputs in {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    if power264:
        smnb = power_spheres_in_network(outputs_dir / "timeseries", TARGET_NETWORK)
    else:
        smnb = select_parcels(atlas.labels[1:], TARGET_NETWORK)
    print(f"SMN_B: {len(smnb)} {atlas_name} ROIs")

    values = compute_h4_values(
        cohort["sub"].tolist(), outputs_dir / "seed_fc", atlas_name, smnb
    )
    values.to_csv(
        out_dir / make_filename(task=None, desc="h4", suffix="values"),
        sep="\t",
        index=False,
    )
    data = cohort.merge(values, on="sub")

    def family(alternatives: dict[str, str]) -> pd.DataFrame:
        result = compare_family(
            data,
            list(SEEDS),
            COVARIATES,
            stats_config["bf_prior_r"],
            stats_config["sesoi_d"],
            stats_config["n_permutations"],
            alternatives,
            stats_config["random_seed"],
        )
        bf10_columns = [c for c in result.columns if c.startswith("bf10_")]
        for column in bf10_columns:
            result[column.replace("bf10_", "bf01_")] = 1 / result[column]
        return result

    primary = family(PREREGISTERED_ALTERNATIVES)
    for outcome, seed in SEEDS.items():
        out_path = out_dir / make_filename(
            task=None, seed=seed, desc="smnb", suffix="stats"
        )
        primary.loc[[outcome]].to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")

    two_tailed = family({})
    out_path = out_dir / make_filename(task=None, desc="h4twotailed", suffix="stats")
    two_tailed.to_csv(out_path, sep="\t")
    print(f"wrote {out_path}")

    print(primary.T.to_string())
    print("\ntwo-tailed H4a/b:")
    print(two_tailed.loc[["h4a", "h4b"]].T.to_string())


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
