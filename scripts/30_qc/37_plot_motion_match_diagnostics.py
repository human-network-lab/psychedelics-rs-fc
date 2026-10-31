"""
Visual diagnostics for the between-group motion check (preregistration §4.1,
"Motion QC" item 2).

Plots each subject's mean FD by group alongside the motion-matching
iteration trajectory from 32_motion_match_groups.py's outputs, so the
between-group motion comparison can be checked visually rather than just
from the printed t/p values.

Depends on 30_motion_summary.py and 32_motion_match_groups.py having already
produced their outputs. Subjects in config.yaml's subjects.exclude are
dropped before plotting, matching what 22 actually computed (see
docs/decisions/009).

Usage
-----
    python 37_plot_motion_match_diagnostics.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.plotting import plot_motion_match_diagnostics


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_dir = outputs_dir / "qc"
    alpha = config["statistics"]["alpha"]

    participants_path = Path(config["subjects"]["file"])
    motion_summary_path = qc_dir / "motion_summary.tsv"
    log_path = qc_dir / "motion_match_log.tsv"
    for p in (participants_path, motion_summary_path, log_path):
        if not p.exists():
            sys.exit(f"{p} not found — run 01_make_participants_tsv.py / 20 / 22 first")

    participants = pd.read_csv(participants_path, sep="\t", index_col="sub")
    motion_summary = pd.read_csv(motion_summary_path, sep="\t", index_col="sub")
    log = pd.read_csv(log_path, sep="\t")

    merged = participants.join(motion_summary, how="inner")
    excluded_subs = set(config["subjects"]["exclude"])
    merged = merged.drop(index=excluded_subs, errors="ignore")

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
