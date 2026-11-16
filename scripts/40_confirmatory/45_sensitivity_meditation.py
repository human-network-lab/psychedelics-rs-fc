"""
H1-H4 sensitivity model: meditation hours as an additional covariate (§3, §4.4).

The registered amendment: "Sensitivity model adds meditation hours as an
additional covariate." Every confirmatory family is re-tested with the same
outcomes, tails and FDR families as scripts 40-43, with covariates age, sex,
mean FD and lifetime meditation hours (Orłowski et al., 2026; `Meditation_index`
in subjects.behaviour_csv, docs/decisions/014), entered untransformed.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv, subjects.behaviour_csv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h3_seed_emotional,
                          h4_subcortical}/group_desc-h*_values.tsv

Outputs:
    outputs/confirmatory/sensitivity_meditation/group_desc-h{1,2,3,4}meditation_stats.tsv

Usage
-----
    python 45_sensitivity_meditation.py

See: preregistration_amendment.md §3, §4.4
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config, stats_settings
from psychedelics_rs_fc.io import read_values, write_table
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import COVARIATES as REGISTERED_COVARIATES
from psychedelics_rs_fc.registered import FAMILIES, ONE_TAILED
from psychedelics_rs_fc.stats import compare_family

COVARIATES = [*REGISTERED_COVARIATES, "meditation_hours"]


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "sensitivity_meditation"
    out_dir.mkdir(parents=True, exist_ok=True)

    cohort = load_cohort(config, behaviour=True)
    print(
        f"N={len(cohort)}; meditation hours median {cohort['meditation_hours'].median():.1f}"
    )

    results = []
    for desc, (folder, outcomes) in FAMILIES.items():
        values = read_values(outputs_dir / "confirmatory" / folder, desc)
        family = compare_family(
            cohort.merge(values[["sub", *outcomes]], on="sub"),
            outcomes,
            COVARIATES,
            alternatives=ONE_TAILED,
            **stats_settings(config),
        )
        write_table(family, out_dir, desc=f"{desc}meditation", suffix="stats")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
