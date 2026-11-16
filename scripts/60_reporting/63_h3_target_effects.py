"""
Descriptive Cohen's d per H3 seed and target (Fig. 3b, SI table, Results).

Each H3 outcome is the mean FC of a seed with its Harvard-Oxford targets,
voxels shared by seed and target assigned to the seed (target set
``harvardoxford-exclusive``, decision 010). This script breaks the five
outcomes down by target: the unadjusted Cohen's d (users - non-users, pooled
SD) with its 95% CI, from the same function as the confirmatory tests
(`stats.cohens_d_ci`); no inference. The amygdala seed has no amygdala target.

Inputs:
    config/participants.tsv, outputs/qc/motion_summary.tsv
    outputs/seed_fc/sub-*_task-rest_seed-{seed}_atlas-{primary atlas}_metric-pearson_seedfc.tsv
        (scripts/20_fc/22_seed_timeseries.py)

Outputs:
    outputs/reporting/h3_target_effects.tsv
        seed, target, n_users, n_nonusers, mean_users, mean_nonusers,
        cohens_d, d_ci_low, d_ci_high

Usage
-----
    python 63_h3_target_effects.py
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import read_seed_fc
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.registered import H3_SEEDS
from psychedelics_rs_fc.stats import cohens_d_ci

TARGET_SET = "harvardoxford-exclusive"


def read_target_fc(
    outputs_dir: Path, cohort: pd.DataFrame, seed: str, atlas: str
) -> pd.DataFrame:
    """Seed FC to each target per subject, with the subject's group."""
    frames = []
    for sub in cohort["sub"]:
        table = read_seed_fc(outputs_dir, sub, seed, atlas).reset_index()
        frames.append(table[table["target_set"] == TARGET_SET].assign(sub=sub))
    return pd.concat(frames).merge(cohort[["sub", "group"]], on="sub")


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    atlas = config["parcellation"]["primary_atlas"]
    cohort = load_cohort(config)
    rows = []
    for seed in H3_SEEDS:
        fc = read_target_fc(outputs_dir, cohort, seed, atlas)
        for target, values in fc.groupby("target", sort=False):
            users = values.loc[values["group"] == "users", "z"].to_numpy()
            nonusers = values.loc[values["group"] == "nonusers", "z"].to_numpy()
            rows.append(
                {
                    "seed": seed,
                    "target": target,
                    "n_users": len(users),
                    "n_nonusers": len(nonusers),
                    "mean_users": users.mean(),
                    "mean_nonusers": nonusers.mean(),
                    **cohens_d_ci(users, nonusers),
                }
            )
    table = pd.DataFrame(rows)
    out_path = outputs_dir / "reporting" / "h3_target_effects.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path} ({len(cohort)} participants)")
    grid = table.pivot(index="seed", columns="target", values="cohens_d")
    print(grid.loc[H3_SEEDS].round(2).to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
