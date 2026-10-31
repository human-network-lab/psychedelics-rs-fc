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

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.network import (
    between_network_fc,
    collapse_to_7networks,
    match_parcels,
    parcels_by_network,
    parse_network,
)
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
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
        fc = pd.read_csv(
            outputs_dir
            / "fc"
            / make_filename(
                sub=sub_id, atlas=atlas_name, metric="pearson", suffix="fc"
            ),
            sep="\t",
            index_col=0,
        )
        row = {"sub": sub_id}
        for suffix, parcels in sets.items():
            row[f"h2a{suffix}"] = between_network_fc(fc, parcels[DMN], parcels[CON])
            row[f"h2b{suffix}"] = between_network_fc(fc, parcels[DMN], parcels[SN])
        rows.append(row)
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "h2_dmn_between"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]
    n_parcels = config["parcellation"]["n_parcels_primary"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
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
    values.to_csv(
        out_dir / make_filename(task=None, desc="h2", suffix="values"),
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

    primary = family(["h2a", "h2b"])
    for outcome in primary.index:
        out_path = out_dir / make_filename(task=None, desc=outcome, suffix="stats")
        primary.loc[[outcome]].to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")

    sensitivity = family(["h2acollapse", "h2bcollapse"])
    out_path = out_dir / make_filename(task=None, desc="h2collapse", suffix="stats")
    sensitivity.to_csv(out_path, sep="\t")
    print(f"wrote {out_path}")

    print(pd.concat([primary, sensitivity]).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
