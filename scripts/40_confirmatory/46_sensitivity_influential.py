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

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.stats import compare_groups, fdr_correct, influential_subjects

COVARIATES = ["age", "sex", "mean_fd"]
THRESHOLD = 3.5
FAMILIES = {
    "h1": ("h1_within_dmn", ["h1a", "h1b"]),
    "h2": ("h2_dmn_between", ["h2a", "h2b"]),
    "h3": ("h3_seed_emotional", ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]),
    "h4": ("h4_subcortical", ["h4a", "h4b", "h4c"]),
}
PREREGISTERED_ALTERNATIVES = {"h4a": "greater", "h4b": "greater"}


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "sensitivity_influential"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )

    flagged_rows, results = [], []
    for desc, (folder, outcomes) in FAMILIES.items():
        values = pd.read_csv(
            outputs_dir
            / "confirmatory"
            / folder
            / make_filename(task=None, desc=desc, suffix="values"),
            sep="\t",
        )
        data = cohort.merge(values[["sub", *outcomes]], on="sub")
        rows = []
        for outcome in outcomes:
            flagged = influential_subjects(data, outcome, COVARIATES, THRESHOLD)
            flagged_rows += [{"outcome": outcome, "sub": sub} for sub in flagged]
            row = compare_groups(
                data[~data["sub"].isin(flagged)],
                outcome,
                COVARIATES,
                stats_config["bf_prior_r"],
                stats_config["sesoi_d"],
                stats_config["n_permutations"],
                PREREGISTERED_ALTERNATIVES.get(outcome, "two-sided"),
                stats_config["random_seed"],
            )
            row["n_influential"] = len(flagged)
            rows.append(row)
        family = pd.DataFrame(rows).set_index("outcome")
        family["ancova_p_fdr"] = fdr_correct(family["ancova_p"])
        family["perm_p_fdr"] = fdr_correct(family["perm_p"])
        out_path = out_dir / make_filename(
            task=None, desc=f"{desc}influential", suffix="stats"
        )
        family.to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")
        results.append(family)

    flagged_table = pd.DataFrame(flagged_rows, columns=["outcome", "sub"])
    flagged_table.to_csv(
        out_dir / make_filename(task=None, desc="influential", suffix="subjects"),
        sep="\t",
        index=False,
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
