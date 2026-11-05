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

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.stats import correlate_family

BEHAVIOUR = ["lifetime_psychedelics", "meditation_hours"]
PLAN_BEHAVIOUR = ["meditation_hours"]  # decision 016, addendum

# Inputs and covariates are those of E3 (same file loader).
_spec = importlib.util.spec_from_file_location(
    "e3", Path(__file__).with_name("52_e3_bb_users.py")
)
e3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e3)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e4_bb_full"
    out_dir.mkdir(parents=True, exist_ok=True)

    data = e3.load_bb_data(config, outputs_dir)
    print(f"full sample: N={len(data)}")
    e3.write_family(
        correlate_family(data, e3.FC_COLUMNS, BEHAVIOUR, e3.COVARIATES), out_dir, "e4"
    )

    plan = e3.load_bb_data(config, outputs_dir, e3.PLAN_INPUTS)
    print(f"full sample, plan inputs and PERS-S: N={len(plan)}")
    e3.write_family(
        correlate_family(plan, e3.PLAN_COLUMNS, PLAN_BEHAVIOUR, e3.COVARIATES),
        out_dir,
        "e4plan",
    )
    e3.write_family(
        correlate_family(plan, e3.H3_SEEDS, e3.PERS, e3.COVARIATES), out_dir, "e4pers"
    )


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
