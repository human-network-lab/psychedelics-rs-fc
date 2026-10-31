"""
E4 — Brain-behaviour associations across the full sample (EXPLORATORY).

Same FC inputs as E3 (h1a, h2a, h2b, h4a, h4b, h4c), users and non-users
together. Behaviour available for both groups (docs/decisions/014):
    lifetime_psychedelics   0 for non-users
    meditation_hours
The PIQ subscales exist only for users and are in E3.

Spearman's rho (registered) and partial Spearman's rho controlling for age, sex
and mean FD; FDR across all 6 x 2 pairs. Exploratory: no confirmatory inference.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv, subjects.behaviour_csv
    outputs/confirmatory/{h1_within_dmn,h2_dmn_between,h4_subcortical}/group_desc-h*_values.tsv

Outputs:
    outputs/exploratory/e4_bb_full/group_desc-e4_stats.tsv

Usage
-----
    python 53_e4_bb_full.py

See: preregistration_amendment.md §4.5 E4; docs/decisions/014
"""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.stats import correlate_family

BEHAVIOUR = ["lifetime_psychedelics", "meditation_hours"]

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
    family = correlate_family(data, e3.FC_COLUMNS, BEHAVIOUR, e3.COVARIATES)
    out_path = out_dir / make_filename(task=None, desc="e4", suffix="stats")
    family.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(family.round(3).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
