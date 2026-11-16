"""
E4 — Brain-behaviour associations across the full sample (EXPLORATORY).

Same FC inputs as E3 (h1a, h2a, h2b, h4a, h4b, h4c), users and non-users
together. Behaviour available for both groups (docs/decisions/014):
    lifetime_psychedelics   0 for non-users
    meditation_hours
The PIQ subscales exist only for users and are in E3.

Spearman's rho (registered) and partial Spearman's rho controlling for age, sex
and mean FD; FDR across all 6 x 2 pairs. Exploratory: no confirmatory inference.

Two further families, each with its own FDR, as in E3 (docs/decisions/016):
    e4plan  h1b, the five H3 seeds, e5 x lifetime meditation hours: 7 pairs;
            lifetime use is left out, being 0 for every non-user (the
            dose-dependence test is e3plan, within users)
    e4pers  the five H3 seeds x PERS-S positive and negative reactivity: 5 x 2
            pairs; group is not a covariate, as in E4

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv, subjects.behaviour_csv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h3_seed_emotional,
        h4_subcortical}/group_desc-h*_values.tsv
    outputs/exploratory/e5_transmodal/group_desc-e5_values.tsv

Outputs:
    outputs/exploratory/e4_bb_full/group_desc-e4_stats.tsv
    outputs/exploratory/e4_bb_full/group_desc-e4plan_stats.tsv
    outputs/exploratory/e4_bb_full/group_desc-e4pers_stats.tsv

Usage
-----
    python 53_e4_bb_full.py

See: preregistration_amendment.md §4.5 E4; docs/decisions/014, 016
"""

from pathlib import Path

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import write_table
from psychedelics_rs_fc.participants import load_cohort_values
from psychedelics_rs_fc.registered import COVARIATES, H3_SEEDS
from psychedelics_rs_fc.stats import correlate_family

# The FC inputs are those of E3 (script 52), restated here so that this file
# reads on its own: folder under outputs/ -> columns of its values file.
FC_INPUTS = {
    "confirmatory/h1_within_dmn": ["h1a"],
    "confirmatory/h2_dmn_between": ["h2a", "h2b"],
    "confirmatory/h4_subcortical": ["h4a", "h4b", "h4c"],
}
PLAN_INPUTS = {  # decision 016
    "confirmatory/h1_within_dmn": ["h1b"],
    "confirmatory/h3_seed_emotional": H3_SEEDS,
    "exploratory/e5_transmodal": ["e5"],
}
FC_COLUMNS = [column for columns in FC_INPUTS.values() for column in columns]
PLAN_COLUMNS = [column for columns in PLAN_INPUTS.values() for column in columns]
BEHAVIOUR = ["lifetime_psychedelics", "meditation_hours"]
PLAN_BEHAVIOUR = ["meditation_hours"]  # decision 016, addendum
PERS = ["pers_pos", "pers_neg"]


def run(config: dict) -> None:
    out_dir = Path(config["paths"]["outputs"]) / "exploratory" / "e4_bb_full"
    out_dir.mkdir(parents=True, exist_ok=True)

    data = load_cohort_values(config, FC_INPUTS)
    print(f"full sample: N={len(data)}")
    family = correlate_family(data, FC_COLUMNS, BEHAVIOUR, COVARIATES)
    write_table(family, out_dir, index=False, desc="e4", suffix="stats")
    print(family.round(3).to_string(index=False))

    plan = load_cohort_values(config, PLAN_INPUTS)
    print(f"full sample, plan inputs and PERS-S: N={len(plan)}")
    family = correlate_family(plan, PLAN_COLUMNS, PLAN_BEHAVIOUR, COVARIATES)
    write_table(family, out_dir, index=False, desc="e4plan", suffix="stats")
    print(family.round(3).to_string(index=False))
    family = correlate_family(plan, H3_SEEDS, PERS, COVARIATES)
    write_table(family, out_dir, index=False, desc="e4pers", suffix="stats")
    print(family.round(3).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
