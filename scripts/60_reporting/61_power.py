"""
Power of the group comparison for the sample sizes of the study (Methods).

Two-tailed two-sample t-test at alpha 0.05: power for d = 0.5 (the smallest
effect size of interest) and d = 0.7, and the smallest d detectable with 80%
power, for all scanned participants (N = 67, the size fixed by the dataset)
and for the primary cohort.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv

Outputs:
    outputs/reporting/power.tsv

Usage
-----
    python 61_power.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.report import load_cohort, repo_root
from psychedelics_rs_fc.stats import detectable_effect, power_two_sample

EFFECTS = (0.5, 0.7)
TARGET_POWER = 0.8


def run(config: dict) -> None:
    participants = pd.read_csv(repo_root() / config["subjects"]["file"], sep="\t")
    samples = {"scanned": participants, "primary": load_cohort(config)}
    rows = []
    for sample, data in samples.items():
        n_users = int((data["group"] == "users").sum())
        n_nonusers = int((data["group"] == "nonusers").sum())
        base = {"sample": sample, "n_users": n_users, "n_nonusers": n_nonusers}
        for d in EFFECTS:
            rows.append(
                {
                    **base,
                    "quantity": "power",
                    "d": d,
                    "power": power_two_sample(d, n_users, n_nonusers),
                }
            )
        rows.append(
            {
                **base,
                "quantity": "detectable_d",
                "power": TARGET_POWER,
                "d": detectable_effect(n_users, n_nonusers, TARGET_POWER),
            }
        )
    table = pd.DataFrame(rows)[
        ["sample", "n_users", "n_nonusers", "quantity", "d", "power"]
    ]
    out_path = Path(config["paths"]["outputs"]) / "reporting" / "power.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(table.round(4).to_string(index=False))


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
