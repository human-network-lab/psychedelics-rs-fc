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

Outputs:
    outputs/reporting/influential_residuals.tsv
        outcome, sub, residual, n

Usage
-----
    python 64_influential_residuals.py
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import read_values
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES, FAMILIES
from psychedelics_rs_fc.stats import studentised_residuals


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    cohort = load_cohort(config)
    rows = []
    for family, (folder, outcomes) in FAMILIES.items():
        values = read_values(outputs_dir / "confirmatory" / folder, family)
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
