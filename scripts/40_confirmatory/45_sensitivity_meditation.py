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

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.participants import build_analysis_cohort, load_behaviour
from psychedelics_rs_fc.stats import compare_family

COVARIATES = ["age", "sex", "mean_fd", "meditation_hours"]
FAMILIES = {
    "h1": ("h1_within_dmn", ["h1a", "h1b"]),
    "h2": ("h2_dmn_between", ["h2a", "h2b"]),
    "h3": ("h3_seed_emotional", ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]),
    "h4": ("h4_subcortical", ["h4a", "h4b", "h4c"]),
}
PREREGISTERED_ALTERNATIVES = {"h4a": "greater", "h4b": "greater"}


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "confirmatory" / "sensitivity_meditation"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    behaviour = load_behaviour(pd.read_csv(config["subjects"]["behaviour_csv"]))
    cohort = cohort.merge(behaviour[["sub", "meditation_hours"]], on="sub")
    print(
        f"N={len(cohort)}; meditation hours median {cohort['meditation_hours'].median():.1f}"
    )

    results = []
    for desc, (folder, outcomes) in FAMILIES.items():
        values = pd.read_csv(
            outputs_dir
            / "confirmatory"
            / folder
            / make_filename(task=None, desc=desc, suffix="values"),
            sep="\t",
        )
        family = compare_family(
            cohort.merge(values[["sub", *outcomes]], on="sub"),
            outcomes,
            COVARIATES,
            stats_config["bf_prior_r"],
            stats_config["sesoi_d"],
            stats_config["n_permutations"],
            PREREGISTERED_ALTERNATIVES,
            stats_config["random_seed"],
        )
        out_path = out_dir / make_filename(
            task=None, desc=f"{desc}meditation", suffix="stats"
        )
        family.to_csv(out_path, sep="\t")
        print(f"wrote {out_path}")
        results.append(family)

    print(pd.concat(results).T.to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
