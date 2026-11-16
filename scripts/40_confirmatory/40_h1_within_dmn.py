"""
H1 — Within-DMN functional connectivity (CQUJR-preregistered).

Tests:
    H1a: mean within-DN_A FC (Schaefer 200, 17-network)
    H1b: Fisher-z FC between mPFC and PCC seeds — each the mean signal of the
         DN_A parcels in that region (DefaultA_PFCm, DefaultA_pCunPCC)

FDR correction across {H1a, H1b}. Two-tailed.
Reports: Cohen's d, 95% CI, BF (JZS, r in {0.3, 0.5, sqrt(2)/2, 1.0}), TOST (SESOI d=0.5).
Primary test: ANCOVA (age, sex, mean FD); permutation test (10,000) as sensitivity.
Cohort: participants with at most 30% flagged volumes at the config FD threshold,
minus config subjects.exclude (N=64 in the primary run; docs/decisions/011).

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/fc/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv
    outputs/timeseries/sub-*_task-rest_atlas-schaefer200-17networks_timeseries.tsv

Outputs:
    outputs/confirmatory/h1_within_dmn/group_desc-h1_values.tsv   (per-subject H1a, H1b)
    outputs/confirmatory/h1_within_dmn/group_desc-h1a_stats.tsv
    outputs/confirmatory/h1_within_dmn/group_desc-h1b_stats.tsv

Usage
-----
    python 40_h1_within_dmn.py

See: preregistration_amendment.md §3 H1
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.network import seed_pair_fc, select_parcels, within_network_fc
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
DMN_NETWORK = "DefaultA"
MPFC_REGION = "PFCm"
PCC_REGION = "pCunPCC"


def compute_h1_values(
    subjects: list[str], outputs_dir: Path, atlas_name: str, labels: list[str]
) -> pd.DataFrame:
    dmn = select_parcels(labels, DMN_NETWORK)
    mpfc = select_parcels(labels, DMN_NETWORK, MPFC_REGION)
    pcc = select_parcels(labels, DMN_NETWORK, PCC_REGION)

    rows = []
    for sub_id in subjects:
        fc = pd.read_csv(
            outputs_dir
            / "fc"
            / make_filename(
                sub=sub_id, atlas=atlas_name, metric="pearson", suffix="fc"
            ),
            sep="\t",
            index_col=0,
        )
        timeseries = pd.read_csv(
            outputs_dir
            / "timeseries"
            / make_filename(sub=sub_id, atlas=atlas_name, suffix="timeseries"),
            sep="\t",
        )
        rows.append(
            {
                "sub": sub_id,
                "h1a": within_network_fc(fc, dmn),
                "h1b": seed_pair_fc(timeseries, mpfc, pcc),
            }
        )
    print(f"DN_A: {len(dmn)} parcels; mPFC seed: {len(mpfc)}; PCC seed: {len(pcc)}")
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "h1_within_dmn"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    atlas = load_schaefer_atlas(
        n_rois=config["parcellation"]["n_parcels_primary"], yeo_networks=17
    )

    values = compute_h1_values(
        cohort["sub"].tolist(), outputs_dir, atlas.name, atlas.labels[1:]
    )
    values.to_csv(
        out_dir / make_filename(task=None, desc="h1", suffix="values"),
        sep="\t",
        index=False,
    )

    family = compare_family(
        cohort.merge(values, on="sub"),
        ["h1a", "h1b"],
        COVARIATES,
        stats_config["bf_prior_r"],
        stats_config["sesoi_d"],
        stats_config["n_permutations"],
        random_seed=stats_config["random_seed"],
    )
    for outcome in family.index:
        out_path = out_dir / make_filename(task=None, desc=outcome, suffix="stats")
        family.loc[[outcome]].to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")

    print(family.T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
