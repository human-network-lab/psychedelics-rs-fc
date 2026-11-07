"""
Participants excluded by the flagged-volume rule along the FD threshold path.

The registered motion path starts at FD 0.5 mm and tightens the threshold
while mean connectivity correlates with mean FD; the rule excludes a
participant with more than 30% of volumes flagged (FD above the threshold and
the following volume). Methods report how many participants the rule removes
at each step down to 0.15 mm, where the path stopped being followed.

Inputs:
    fMRIPrep confounds (paths.fmriprep), config/participants.tsv

Outputs:
    outputs/reporting/motion_rule_path.tsv

Usage
-----
    python 62_motion_rule_path.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import RAW_CONFOUNDS_SUFFIX, find_subjects
from psychedelics_rs_fc.qc import motion_rule_exclusions
from psychedelics_rs_fc.report import repo_root

THRESHOLDS = (0.5, 0.3, 0.2, 0.15)  # mm


def run(config: dict) -> None:
    groups = pd.read_csv(repo_root() / config["subjects"]["file"], sep="\t").set_index(
        "sub"
    )["group"]
    fd = {}
    for sub_dir in find_subjects(Path(config["paths"]["fmriprep"])):
        path = sub_dir / "func" / f"{sub_dir.name}_{RAW_CONFOUNDS_SUFFIX}"
        if sub_dir.name in groups.index and path.exists():
            fd[sub_dir.name] = pd.read_csv(path, sep="\t")["framewise_displacement"]
    max_fraction = config["preprocessing"]["max_censored_fraction"]
    rows = []
    for threshold in THRESHOLDS:
        excluded = motion_rule_exclusions(fd, threshold, max_fraction)
        rows.append(
            {
                "fd_threshold": threshold,
                "n_excluded": len(excluded),
                "n_excluded_users": int((groups[excluded] == "users").sum()),
                "n_excluded_nonusers": int((groups[excluded] == "nonusers").sum()),
                "n_retained": len(fd) - len(excluded),
                "excluded": ",".join(excluded),
            }
        )
    table = pd.DataFrame(rows)
    out_path = Path(config["paths"]["outputs"]) / "reporting" / "motion_rule_path.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(table.drop(columns="excluded").to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
