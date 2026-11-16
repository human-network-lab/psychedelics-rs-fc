"""
H1-H4 sensitivity check: influential observations (|standardised residual| > 3.5).

The registered rule (OSF 28mjc, "Data inclusion and exclusion"): no automatic
outlier exclusion; influential observations are identified by standardised
residuals from the ANCOVA (|z| > 3.5) and, if present, the analyses are rerun
without those participants and reported as a sensitivity check.

For every confirmatory outcome the primary ANCOVA (age, sex, mean FD) is fitted,
participants with |internally studentised residual| > 3.5 are listed, and the
outcome is re-tested without them (same tails); FDR across each family as in the
primary analysis. Outcomes without influential observations keep their primary
result.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h3_seed_emotional,
                          h4_subcortical}/group_desc-h*_values.tsv

Outputs:
    outputs/confirmatory/sensitivity_influential/group_desc-influential_subjects.tsv
    outputs/confirmatory/sensitivity_influential/group_desc-h{1,2,3,4}influential_stats.tsv

Usage
-----
    python 46_sensitivity_influential.py

See: preregistration/osf_28mjc_registered.md; docs/decisions/015
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_values, write_table
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES, FAMILIES, ONE_TAILED
from psychedelics_rs_fc.stats import compare_groups, fdr_correct, influential_subjects

THRESHOLD = 3.5


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "sensitivity_influential"
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config)
    settings = stats_settings(config)

    flagged_rows, results = [], []
    for desc, (folder, outcomes) in FAMILIES.items():
        values = read_values(outputs_dir / "confirmatory" / folder, desc)
        data = cohort.merge(values[["sub", *outcomes]], on="sub")
        rows = []
        for outcome in outcomes:
            flagged = influential_subjects(data, outcome, COVARIATES, THRESHOLD)
            flagged_rows += [{"outcome": outcome, "sub": sub} for sub in flagged]
            row = compare_groups(
                data[~data["sub"].isin(flagged)],
                outcome,
                COVARIATES,
                alternative=ONE_TAILED.get(outcome, "two-sided"),
                **settings,
            )
            row["n_influential"] = len(flagged)
            rows.append(row)
        family = pd.DataFrame(rows).set_index("outcome")
        family["ancova_p_fdr"] = fdr_correct(family["ancova_p"])
        family["perm_p_fdr"] = fdr_correct(family["perm_p"])
        write_table(family, out_dir, desc=f"{desc}influential", suffix="stats")
        results.append(family)

    flagged_table = pd.DataFrame(flagged_rows, columns=["outcome", "sub"])
    write_table(
        flagged_table, out_dir, index=False, desc="influential", suffix="subjects"
    )
    print(f"influential observations (|z| > {THRESHOLD}):")
    print(flagged_table.to_string(index=False) if len(flagged_table) else "none")
    summary = pd.concat(results)[
        [
            "n_influential",
            "n_users",
            "n_nonusers",
            "cohens_d",
            "ancova_p",
            "ancova_p_fdr",
        ]
    ]
    print(summary.round(3).to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
