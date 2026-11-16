"""
E2 — Participation coefficient of DMN nodes (EXPLORATORY).

Participation coefficient per node (a priori Yeo 17-network labels; src/
psychedelics_rs_fc/graph.py), averaged over DMN parcels:
    e2dna      DN_A parcels (DefaultA; the DMN of H1a)
    e2default  all default-network parcels (DefaultA, DefaultB, DefaultC)
One FDR family. Graphs as in E1 (docs/decisions/014): weighted positive
(primary) and 10 % density (sensitivity, its own family).

Statistics as for the confirmatory tests; two-tailed. Exploratory: no
confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/fc/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv

Outputs:
    outputs/exploratory/e2_participation/group_desc-e2_values.tsv
    outputs/exploratory/e2_participation/group_desc-e2_stats.tsv
    outputs/exploratory/e2_participation/group_desc-e2density10_stats.tsv

Usage
-----
    python 51_e2_dmn_participation.py

See: preregistration_amendment.md §4.5 E2; docs/decisions/014
"""

from pathlib import Path

import numpy as np
import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.graph import (
    participation,
    positive_weights,
    proportional_threshold,
)
from psychedelics_rs_fc.io import read_fc, write_table
from psychedelics_rs_fc.network import parse_network
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES
from psychedelics_rs_fc.stats import compare_family

ATLAS = "schaefer200-17networks"
DENSITY = 0.10
DMN_SETS = {
    "e2dna": ["DefaultA"],
    "e2default": ["DefaultA", "DefaultB", "DefaultC"],
}


def compute_e2_values(subjects: list[str], outputs_dir: Path) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        fc = read_fc(outputs_dir, sub_id, ATLAS)
        networks = np.array([parse_network(label) for label in fc.columns])
        w = positive_weights(fc)
        graphs = {"": w, "density10": proportional_threshold(w, DENSITY)}
        row = {"sub": sub_id}
        for suffix, graph in graphs.items():
            pc = participation(graph, networks)
            for outcome, members in DMN_SETS.items():
                row[f"{outcome}{suffix}"] = float(
                    np.mean(pc[np.isin(networks, members)])
                )
        rows.append(row)
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e2_participation"
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    values = compute_e2_values(cohort["sub"].tolist(), outputs_dir)
    write_table(values, out_dir, index=False, desc="e2", suffix="values")
    data = cohort.merge(values, on="sub")

    results = []
    for suffix in ["", "density10"]:
        family = compare_family(
            data,
            [f"{outcome}{suffix}" for outcome in DMN_SETS],
            COVARIATES,
            **stats_settings(config),
        )
        write_table(family, out_dir, desc=f"e2{suffix}", suffix="stats")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
