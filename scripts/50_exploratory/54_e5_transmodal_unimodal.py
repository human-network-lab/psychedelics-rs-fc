"""
E5 — Transmodal-unimodal between-network FC (EXPLORATORY).

Motivated by Girn et al. (2026); exploratory because Girn 2026 was not available
when CQUJR was registered. Networks are Schaefer 200, 17-network (Yeo) labels;
Girn's names map as DN_A = DefaultA, FPN_A = ContA, VIS_B = VisPeri,
SMN_B = SomMotB (VIS_A = VisCent, SMN_A = SomMotA, DAN = DorsAttnA/B).

Outcomes (mean Fisher-z between two parcel sets):
    e5          mean of the three a priori pairs DN_A-VIS_B, DN_A-SMN_B, FPN_A-SMN_B
    e5pair*     each of the three pairs; one FDR family
    e5broad     mean over transmodal {DN_A, DN_B, FPN_A, FPN_B} x unimodal
                {VIS_A, VIS_B, SMN_A, SMN_B} network pairs
    e5broaddan  as e5broad, with DAN_A and DAN_B among the unimodal/sensorimotor
                networks (Girn 2026 group them there); e5broad*: one FDR family

Statistics as for the confirmatory tests (ANCOVA with age, sex, mean FD;
permutation test; Cohen's d; JZS BF; TOST); two-tailed. Exploratory: no
confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/fc/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv

Outputs:
    outputs/exploratory/e5_transmodal/group_desc-e5_values.tsv
    outputs/exploratory/e5_transmodal/group_desc-e5_stats.tsv
    outputs/exploratory/e5_transmodal/group_desc-e5pairs_stats.tsv
    outputs/exploratory/e5_transmodal/group_desc-e5broad_stats.tsv

Usage
-----
    python 54_e5_transmodal_unimodal.py

See: preregistration_amendment.md §4.5 E5; docs/decisions/014
"""

from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_fc, write_table
from psychedelics_rs_fc.network import between_network_fc, select_parcels
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES
from psychedelics_rs_fc.stats import compare_family

ATLAS = "schaefer200-17networks"
GIRN_PAIRS = {
    "e5pairdnavisb": ("DefaultA", "VisPeri"),
    "e5pairdnasmnb": ("DefaultA", "SomMotB"),
    "e5pairfpnasmnb": ("ContA", "SomMotB"),
}
TRANSMODAL = ["DefaultA", "DefaultB", "ContA", "ContB"]
UNIMODAL = ["VisCent", "VisPeri", "SomMotA", "SomMotB"]
DAN = ["DorsAttnA", "DorsAttnB"]


def mean_between(fc: pd.DataFrame, sets: dict, pairs: list[tuple[str, str]]) -> float:
    return float(np.mean([between_network_fc(fc, sets[a], sets[b]) for a, b in pairs]))


def compute_e5_values(subjects: list[str], outputs_dir: Path) -> pd.DataFrame:
    rows, sets = [], None
    for sub_id in subjects:
        fc = read_fc(outputs_dir, sub_id, ATLAS)
        if sets is None:
            labels = fc.columns.tolist()
            networks = set(TRANSMODAL + UNIMODAL + DAN)
            sets = {n: select_parcels(labels, n) for n in networks}
            print(", ".join(f"{n} {len(sets[n])}" for n in sorted(sets)))
        row = {"sub": sub_id}
        for outcome, (a, b) in GIRN_PAIRS.items():
            row[outcome] = between_network_fc(fc, sets[a], sets[b])
        row["e5"] = float(np.mean([row[o] for o in GIRN_PAIRS]))
        row["e5broad"] = mean_between(fc, sets, list(product(TRANSMODAL, UNIMODAL)))
        row["e5broaddan"] = mean_between(
            fc, sets, list(product(TRANSMODAL, UNIMODAL + DAN))
        )
        rows.append(row)
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e5_transmodal"
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    values = compute_e5_values(cohort["sub"].tolist(), outputs_dir)
    write_table(values, out_dir, index=False, desc="e5", suffix="values")
    data = cohort.merge(values, on="sub")

    families = {
        "e5": ["e5"],
        "e5pairs": list(GIRN_PAIRS),
        "e5broad": ["e5broad", "e5broaddan"],
    }
    results = []
    for desc, outcomes in families.items():
        family = compare_family(
            data,
            outcomes,
            COVARIATES,
            **stats_settings(config),
        )
        write_table(family, out_dir, desc=desc, suffix="stats")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
