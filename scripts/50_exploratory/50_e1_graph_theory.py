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

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.graph import (
    graph_metrics,
    positive_weights,
    proportional_threshold,
)
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.network import parse_network
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd"]
ATLAS = "schaefer200-17networks"
DENSITY = 0.10
N_LOUVAIN_RUNS = 100
MEASURES = ["modularity", "global_efficiency", "mean_strength", "participation"]


def compute_e1_values(
    subjects: list[str], outputs_dir: Path, seed: int
) -> pd.DataFrame:
    rows = []
    for sub_id in subjects:
        fc = pd.read_csv(
            outputs_dir
            / "fc"
            / make_filename(sub=sub_id, atlas=ATLAS, metric="pearson", suffix="fc"),
            sep="\t",
            index_col=0,
        )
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
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    values = compute_e1_values(
        cohort["sub"].tolist(), outputs_dir, stats_config["random_seed"]
    )
    values.to_csv(
        out_dir / make_filename(task=None, desc="e1", suffix="values"),
        sep="\t",
        index=False,
    )
    data = cohort.merge(values, on="sub")

    results = []
    for suffix in ["", "density10"]:
        family = compare_family(
            data,
            [f"{m}{suffix}" for m in MEASURES],
            COVARIATES,
            stats_config["bf_prior_r"],
            stats_config["sesoi_d"],
            stats_config["n_permutations"],
            random_seed=stats_config["random_seed"],
        )
        out_path = out_dir / make_filename(
            task=None, desc=f"e1{suffix}", suffix="stats"
        )
        family.to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
