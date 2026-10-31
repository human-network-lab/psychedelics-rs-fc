"""
E3 — Brain-behaviour associations within users (EXPLORATORY).

Pre-specified FC inputs (registered; per-subject values written by 40-43):
    within-DN_A FC (h1a), DMN-CON FC (h2a), DMN-SN FC (h2b),
    caudate-SMN_B FC (h4a), putamen-SMN_B FC (h4b), thalamus-SMN_B FC (h4c).

Behaviour (Orłowski et al., 2025, OSF 46gmu; docs/decisions/014):
    lifetime_psychedelics   lifetime number of psychedelic experiences
    piq_amp, piq_gap        Psychological Insight Questionnaire subscales
    meditation_hours        lifetime meditation in hours

Spearman's rho (registered) and partial Spearman's rho controlling for age, sex
and mean FD; FDR across all 6 x 4 pairs. Exploratory: no confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv, subjects.behaviour_csv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h4_subcortical}/group_desc-h*_values.tsv

Outputs:
    outputs/exploratory/e3_bb_users/group_desc-e3_stats.tsv

Usage
-----
    python 52_e3_bb_users.py

See: preregistration_amendment.md §4.5 E3; docs/decisions/014
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.participants import build_analysis_cohort, load_behaviour
from psychedelics_rs_fc.stats import correlate_family

COVARIATES = ["age", "sex", "mean_fd"]
FC_INPUTS = {
    "h1_within_dmn": ["h1a"],
    "h2_dmn_between": ["h2a", "h2b"],
    "h4_subcortical": ["h4a", "h4b", "h4c"],
}
FC_COLUMNS = [column for columns in FC_INPUTS.values() for column in columns]
BEHAVIOUR = ["lifetime_psychedelics", "piq_amp", "piq_gap", "meditation_hours"]
GROUP = "users"


def load_bb_data(config: dict, outputs_dir: Path) -> pd.DataFrame:
    data = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    ).merge(load_behaviour(pd.read_csv(config["subjects"]["behaviour_csv"])), on="sub")
    for folder, columns in FC_INPUTS.items():
        desc = folder.split("_")[0]
        values = pd.read_csv(
            outputs_dir
            / "confirmatory"
            / folder
            / make_filename(task=None, desc=desc, suffix="values"),
            sep="\t",
        )
        data = data.merge(values[["sub", *columns]], on="sub")
    return data


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    out_dir = outputs_dir / "exploratory" / "e3_bb_users"
    out_dir.mkdir(parents=True, exist_ok=True)

    data = load_bb_data(config, outputs_dir)
    data = data[data["group"] == GROUP]
    print(f"{GROUP}: N={len(data)}")
    family = correlate_family(data, FC_COLUMNS, BEHAVIOUR, COVARIATES)
    out_path = out_dir / make_filename(task=None, desc="e3", suffix="stats")
    family.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(family.round(3).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
