"""
H2 — DMN-anchored between-network FC (CQUJR-preregistered).

Tests:
    H2a: mean FC between DMN and CON (Yeo 7-network Schaefer labels)
    H2b: mean FC between DMN and SN  (Yeo 7-network Schaefer labels)

FDR correction across {H2a, H2b}. Two-tailed.
Reports: Cohen's d, 95% CI, BF (JZS), TOST (SESOI d=0.5).
Primary test: ANCOVA (age, sex, mean FD); permutation test (10,000) as sensitivity.
Note: CQUJR "CEN" maps onto CON (Cont) in Yeo 7-network; SN = SalVentAttn.

7-network membership of the 200 parcels, two ways (they disagree for 31 parcels,
see src/psychedelics_rs_fc/network.py):
    primary      — label of the same parcel in the Schaefer 200 7-network atlas
                   (H2 wording: "Yeo 7-network Schaefer labels")
    sensitivity  — 17-network names collapsed to 7 (§4.2 wording: "derived by
                   collapsing"); its own FDR family
Edges are the 17-network FC matrices from 21_fc_matrix.py (same parcels).

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/fc/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv

Outputs:
    outputs/confirmatory/h2_dmn_between/group_desc-h2_values.tsv   (per-subject, both labelings)
    outputs/confirmatory/h2_dmn_between/group_desc-h2a_stats.tsv
    outputs/confirmatory/h2_dmn_between/group_desc-h2b_stats.tsv
    outputs/confirmatory/h2_dmn_between/group_desc-h2collapse_stats.tsv   (sensitivity family)

Usage
-----
    python 41_h2_dmn_between_network.py

See: preregistration_amendment.md §3 H2, §4.2
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_fc, write_table
from psychedelics_rs_fc.network import (
    between_network_fc,
    collapse_to_7networks,
    match_parcels,
    parcels_by_network,
    parse_network,
)
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES, FAMILIES
from psychedelics_rs_fc.stats import compare_family

FOLDER, OUTCOMES = FAMILIES["h2"]  # h2_dmn_between; h2a, h2b
DMN, CON, SN = "Default", "Cont", "SalVentAttn"


def network_sets(networks: pd.Series) -> dict[str, list[str]]:
    return {name: parcels_by_network(networks, name) for name in (DMN, CON, SN)}


def compute_h2_values(
    subjects: list[str],
    outputs_dir: Path,
    atlas_name: str,
    labelings: dict[str, pd.Series],
) -> pd.DataFrame:
    sets = {suffix: network_sets(networks) for suffix, networks in labelings.items()}
    for suffix, parcels in sets.items():
        sizes = ", ".join(f"{name} {len(p)}" for name, p in parcels.items())
        print(f"labeling {suffix or 'schaefer7'}: {sizes} parcels")

    rows = []
    for sub_id in subjects:
        fc = read_fc(outputs_dir, sub_id, atlas_name)
        row = {"sub": sub_id}
        for suffix, parcels in sets.items():
            row[f"h2a{suffix}"] = between_network_fc(fc, parcels[DMN], parcels[CON])
            row[f"h2b{suffix}"] = between_network_fc(fc, parcels[DMN], parcels[SN])
        rows.append(row)
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / FOLDER
    out_dir.mkdir(parents=True, exist_ok=True)
    n_parcels = config["parcellation"]["n_parcels_primary"]

    cohort = load_cohort(config)
    atlas17 = load_schaefer_atlas(n_rois=n_parcels, yeo_networks=17)
    atlas7 = load_schaefer_atlas(n_rois=n_parcels, yeo_networks=7)
    labelings = {
        "": match_parcels(atlas17, atlas7).map(parse_network),
        "collapse": collapse_to_7networks(atlas17.labels[1:]),
    }
    n_disagree = int((labelings[""] != labelings["collapse"]).sum())
    print(f"7-network labelings disagree for {n_disagree} of {n_parcels} parcels")

    values = compute_h2_values(
        cohort["sub"].tolist(), outputs_dir, atlas17.name, labelings
    )
    write_table(values, out_dir, index=False, desc="h2", suffix="values")
    data = cohort.merge(values, on="sub")
    settings = stats_settings(config)

    primary = compare_family(data, OUTCOMES, COVARIATES, **settings)
    for outcome in primary.index:
        write_table(primary.loc[[outcome]], out_dir, desc=outcome, suffix="stats")

    collapsed = [f"{outcome}collapse" for outcome in OUTCOMES]
    sensitivity = compare_family(data, collapsed, COVARIATES, **settings)
    write_table(sensitivity, out_dir, desc="h2collapse", suffix="stats")

    print(pd.concat([primary, sensitivity]).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
