"""
E3 — Brain-behaviour associations within users (EXPLORATORY).

Pre-specified FC inputs (registered; per-subject values written by 40-43):
    within-DN_A FC (h1a), DMN-CON FC (h2a), DMN-SN FC (h2b),
    caudate-SMN_B FC (h4a), putamen-SMN_B FC (h4b), thalamus-SMN_B FC (h4c).

Behaviour (Orłowski et al., 2026, OSF 46gmu; docs/decisions/014):
    lifetime_psychedelics   lifetime number of psychedelic experiences
    piq_amp, piq_gap        Psychological Insight Questionnaire subscales
    meditation_hours        lifetime meditation in hours

Spearman's rho (registered) and partial Spearman's rho controlling for age, sex
and mean FD; FDR across all 6 x 4 pairs. Exploratory: no confirmatory inference.

Two further families, each with its own FDR (docs/decisions/016):
    e3plan  FC inputs of the analysis plan that the registered list omits
            (h1b, the five H3 seeds, e5) x the same behaviour: 7 x 4 pairs
    e3pers  the five H3 seeds x PERS-S positive and negative reactivity
            (added, not in the registration or the plan): 5 x 2 pairs

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv, subjects.behaviour_csv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h3_seed_emotional,
        h4_subcortical}/group_desc-h*_values.tsv
    outputs/exploratory/e5_transmodal/group_desc-e5_values.tsv

Outputs:
    outputs/exploratory/e3_bb_users/group_desc-e3_stats.tsv
    outputs/exploratory/e3_bb_users/group_desc-e3plan_stats.tsv
    outputs/exploratory/e3_bb_users/group_desc-e3pers_stats.tsv

Usage
-----
    python 52_e3_bb_users.py

See: preregistration_amendment.md §4.5 E3; docs/decisions/014, 016
"""

from pathlib import Path

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import write_table
from psychedelics_rs_fc.participants import load_cohort_values
from psychedelics_rs_fc.registered import COVARIATES, H3_SEEDS
from psychedelics_rs_fc.stats import correlate_family

# FC inputs: folder under outputs/ -> columns of its values file (also E4, script 53)
FC_INPUTS = {
    "confirmatory/h1_within_dmn": ["h1a"],
    "confirmatory/h2_dmn_between": ["h2a", "h2b"],
    "confirmatory/h4_subcortical": ["h4a", "h4b", "h4c"],
}
# Inputs of the analysis plan missing from the registered list (decision 016)
PLAN_INPUTS = {
    "confirmatory/h1_within_dmn": ["h1b"],
    "confirmatory/h3_seed_emotional": H3_SEEDS,
    "exploratory/e5_transmodal": ["e5"],
}
FC_COLUMNS = [column for columns in FC_INPUTS.values() for column in columns]
PLAN_COLUMNS = [column for columns in PLAN_INPUTS.values() for column in columns]
BEHAVIOUR = ["lifetime_psychedelics", "piq_amp", "piq_gap", "meditation_hours"]
PERS = ["pers_pos", "pers_neg"]
GROUP = "users"


def run(config: dict) -> None:
    out_dir = Path(config["paths"]["outputs"]) / "exploratory" / "e3_bb_users"
    out_dir.mkdir(parents=True, exist_ok=True)

    data = load_cohort_values(config, FC_INPUTS)
    data = data[data["group"] == GROUP]
    print(f"{GROUP}: N={len(data)}")
    family = correlate_family(data, FC_COLUMNS, BEHAVIOUR, COVARIATES)
    write_table(family, out_dir, index=False, desc="e3", suffix="stats")
    print(family.round(3).to_string(index=False))

    plan = load_cohort_values(config, PLAN_INPUTS)
    plan = plan[plan["group"] == GROUP]
    print(f"{GROUP}, plan inputs and PERS-S: N={len(plan)}")
    family = correlate_family(plan, PLAN_COLUMNS, BEHAVIOUR, COVARIATES)
    write_table(family, out_dir, index=False, desc="e3plan", suffix="stats")
    print(family.round(3).to_string(index=False))
    family = correlate_family(plan, H3_SEEDS, PERS, COVARIATES)
    write_table(family, out_dir, index=False, desc="e3pers", suffix="stats")
    print(family.round(3).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
