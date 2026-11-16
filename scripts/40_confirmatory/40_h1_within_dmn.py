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

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_fc, read_timeseries, write_table
from psychedelics_rs_fc.network import seed_pair_fc, select_parcels, within_network_fc
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES, FAMILIES
from psychedelics_rs_fc.stats import compare_family

FOLDER, OUTCOMES = FAMILIES["h1"]  # h1_within_dmn; h1a, h1b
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
        fc = read_fc(outputs_dir, sub_id, atlas_name)
        timeseries = read_timeseries(outputs_dir, sub_id, atlas_name)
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
    out_dir = outputs_dir / "confirmatory" / FOLDER
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    atlas = load_schaefer_atlas(
        n_rois=config["parcellation"]["n_parcels_primary"], yeo_networks=17
    )

    values = compute_h1_values(
        cohort["sub"].tolist(), outputs_dir, atlas.name, atlas.labels[1:]
    )
    write_table(values, out_dir, index=False, desc="h1", suffix="values")

    family = compare_family(
        cohort.merge(values, on="sub"), OUTCOMES, COVARIATES, **stats_settings(config)
    )
    for outcome in family.index:
        write_table(family.loc[[outcome]], out_dir, desc=outcome, suffix="stats")

    print(family.T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
