"""
Largest studentised ANCOVA residual per confirmatory outcome (SI table of
influential observations, Results).

Script 46 applies the registered rule, |internally studentised residual| > 3.5,
and reruns the tests without flagged participants. This script writes the
residual the rule looks at: for each of the 12 confirmatory outcomes the
largest residual in magnitude (signed) and the participant it belongs to, from
the primary ANCOVA (age, sex, mean FD; `stats.studentised_residuals`). The
number of flagged participants stays in the files of script 46.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h3_seed_emotional,
                          h4_subcortical}/group_desc-h*_values.tsv
    outputs/confirmatory/sensitivity_influential/group_desc-h*influential_stats.tsv
        (the registered outcomes of each family)

Outputs:
    outputs/reporting/influential_residuals.tsv
        outcome, sub, residual, n

Usage
-----
    python 64_influential_residuals.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.report import CONFIRMATORY_FOLDERS, load_cohort
from psychedelics_rs_fc.stats import studentised_residuals

COVARIATES = ["age", "sex", "mean_fd"]


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    confirmatory = outputs_dir / "confirmatory"
    cohort = load_cohort(config)
    rows = []
    for family, folder in CONFIRMATORY_FOLDERS.items():
        registered = (
            confirmatory
            / "sensitivity_influential"
            / make_filename(task=None, desc=f"{family}influential", suffix="stats")
        )
        outcomes = pd.read_csv(registered, sep="\t")["outcome"]
        values = pd.read_csv(
            confirmatory
            / folder
            / make_filename(task=None, desc=family, suffix="values"),
            sep="\t",
        )
        data = cohort.merge(values, on="sub")
        for outcome in outcomes:
            residuals = studentised_residuals(data, outcome, COVARIATES)
            largest = residuals.abs().idxmax()
            rows.append(
                {
                    "outcome": outcome,
                    "sub": largest,
                    "residual": residuals[largest],
                    "n": len(residuals),
                }
            )
    table = pd.DataFrame(rows)
    out_path = outputs_dir / "reporting" / "influential_residuals.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(table.round(2).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
