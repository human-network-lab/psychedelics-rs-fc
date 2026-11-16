"""
E1 — Graph-theoretic measures (EXPLORATORY).

Measures per subject (src/psychedelics_rs_fc/graph.py): modularity Q of the
Louvain consensus partition (100 runs), weighted global efficiency (lengths
1/w), mean node strength, mean participation coefficient (a priori Yeo
17-network labels). Graphs (docs/decisions/014):
    primary      weighted, positive edges only (negatives and diagonal set to 0)
    sensitivity  the same graph thresholded to the strongest 10 % of edges

Statistics as for the confirmatory tests (ANCOVA with age, sex, mean FD;
permutation test; Cohen's d; JZS BF; TOST); two-tailed; FDR across the four
measures, separately for each graph. Exploratory: no confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/fc/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv

Outputs:
    outputs/exploratory/e1_graph/group_desc-e1_values.tsv
    outputs/exploratory/e1_graph/group_desc-e1_stats.tsv            (primary graph)
    outputs/exploratory/e1_graph/group_desc-e1density10_stats.tsv   (10 % density)

Usage
-----
    python 50_e1_graph_theory.py

See: preregistration_amendment.md §4.5 E1; docs/decisions/014
"""

from pathlib import Path

import numpy as np
import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.graph import (
    graph_metrics,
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
N_LOUVAIN_RUNS = 100
MEASURES = ["modularity", "global_efficiency", "mean_strength", "participation"]


def compute_e1_values(
    subjects: list[str], outputs_dir: Path, seed: int
) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        fc = read_fc(outputs_dir, sub_id, ATLAS)
        networks = np.array([parse_network(label) for label in fc.columns])
        w = positive_weights(fc)
        graphs = {"": w, "density10": proportional_threshold(w, DENSITY)}
        row = {"sub": sub_id}
        for suffix, graph in graphs.items():
            metrics = graph_metrics(graph, networks, n_runs=N_LOUVAIN_RUNS, seed=seed)
            row.update({f"{name}{suffix}": value for name, value in metrics.items()})
        rows.append(row)
        print(f"{sub_id}: Q={row['modularity']:.3f}, E={row['global_efficiency']:.3f}")
    return pd.DataFrame(rows)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e1_graph"
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    values = compute_e1_values(
        cohort["sub"].tolist(), outputs_dir, config["statistics"]["random_seed"]
    )
    write_table(values, out_dir, index=False, desc="e1", suffix="values")
    data = cohort.merge(values, on="sub")

    results = []
    for suffix in ["", "density10"]:
        family = compare_family(
            data,
            [f"{m}{suffix}" for m in MEASURES],
            COVARIATES,
            **stats_settings(config),
        )
        write_table(family, out_dir, desc=f"e1{suffix}", suffix="stats")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
