"""
Visual diagnostics for the between-group motion check (preregistration §4.1,
"Motion QC" item 2).

Plots each subject's mean FD by group alongside the motion-matching
iteration trajectory from 32_motion_match_groups.py's outputs, so the
between-group motion comparison can be checked visually rather than just
from the printed t/p values.

Depends on 30_motion_summary.py and 32_motion_match_groups.py having already
produced their outputs. Plots the analysis cohort 32 computed on
(`participants.load_cohort`: subjects.exclude and the flagged-volume rule
applied, docs/decisions/009, 011).

Usage
-----
    python 37_plot_motion_match_diagnostics.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import pandas as pd

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.plotting import plot_motion_match_diagnostics


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_dir = outputs_dir / "qc"
    alpha = config["statistics"]["alpha"]

    log_path = qc_dir / "motion_match_log.tsv"
    if not log_path.exists():
        sys.exit(f"{log_path} not found — run 32_motion_match_groups.py first")
    log = pd.read_csv(log_path, sep="\t")
    merged = load_cohort(config).set_index("sub")

    fig = plot_motion_match_diagnostics(
        merged["mean_fd"],
        merged["group"],
        log,
        alpha=alpha,
        title=f"Between-group motion check (n={len(merged)})",
    )

    out_path = qc_dir / "motion_match_diagnostics.png"
    fig.savefig(out_path, dpi=120)
    print(f"wrote {out_path}")


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
