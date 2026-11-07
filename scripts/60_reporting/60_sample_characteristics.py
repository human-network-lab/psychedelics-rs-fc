"""
Sample characteristics of the primary cohort by group (manuscript Table 1).

Means and SDs, medians and interquartile ranges, sex counts and the group
tests of Table 1, unrounded; the manuscript and notebook 01 only format them.
Welch's t-test for age and motion, chi-square for sex, Mann-Whitney U for
meditation hours, PERS-S and the effective temporal degrees of freedom; psychedelic use (0 for non-users by design) and
PIQ (users only) have no test.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv,
    outputs/qc/effective_dof.tsv (scripts/30_qc/33_effective_dof.py),
    subjects.behaviour_csv (OSF 46gmu)

Outputs:
    outputs/reporting/sample_characteristics.tsv

Usage
-----
    python 60_sample_characteristics.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.participants import sample_characteristics
from psychedelics_rs_fc.report import load_cohort


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    motion = pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t")
    motion["flagged_pct"] = 100 * motion["pct_flagged"]  # the column holds a fraction
    dof = pd.read_csv(outputs_dir / "qc" / "effective_dof.tsv", sep="\t")
    data = (
        load_cohort(config, behaviour=True)
        .merge(motion[["sub", "n_flagged", "flagged_pct"]], on="sub")
        .merge(dof[["sub", "dof_eff"]], on="sub")
    )
    table = sample_characteristics(data)
    out_path = outputs_dir / "reporting" / "sample_characteristics.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path} ({len(data)} participants)")


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
