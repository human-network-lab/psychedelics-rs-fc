"""
Per-subject motion summary (preregistration §4.1, "Motion QC" section).

Combines mean and peak framewise displacement (computed here from
fMRIPrep's raw confounds) with the flagged-volume counts already produced by
11_scrub_and_bandpass.py, into a single motion summary table. This feeds
32_motion_match_groups.py's between-group Welch's t-test on mean FD, and is
the source for the "mean number of flagged volumes per group" tDOF-loss
report (§4.1 item 3) once group labels exist.

Also flags subjects with peak FD >= fd_threshold_peak or mean FD >=
fd_threshold_mean_max (post-hoc criteria, not in the preregistration — see
docs/decisions/008-009). This table always keeps every subject and every
flag column, for transparency and plotting — the actual analysis-cohort
exclusion is applied downstream (31, 32, ...) via config.yaml's
subjects.exclude list, not by dropping rows here.

Depends on 11_scrub_and_bandpass.py having already produced
outputs/confounds/scrub_summary.tsv.

Usage
-----
    python 30_motion_summary.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import RAW_CONFOUNDS_SUFFIX, find_subjects
from psychedelics_rs_fc.qc import (
    max_framewise_displacement,
    mean_framewise_displacement,
)


def run(config: dict) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    confounds_dir = outputs_dir / "confounds"
    fd_threshold_peak = config["preprocessing"]["fd_threshold_peak"]
    fd_threshold_mean_max = config["preprocessing"]["fd_threshold_mean_max"]
    manually_excluded_subs = set(config["subjects"]["exclude"])

    scrub_summary_path = confounds_dir / "scrub_summary.tsv"
    if not scrub_summary_path.exists():
        sys.exit(f"{scrub_summary_path} not found — run 11_scrub_and_bandpass.py first")

    scrub_summary = pd.read_csv(scrub_summary_path, sep="\t", index_col="sub")

    mean_fd = {}
    max_fd = {}
    for sub_dir in find_subjects(fmriprep_dir):
        sub_id = sub_dir.name
        raw_confounds_path = sub_dir / "func" / f"{sub_id}_{RAW_CONFOUNDS_SUFFIX}"
        if not raw_confounds_path.exists():
            continue
        fd = pd.read_csv(raw_confounds_path, sep="\t")["framewise_displacement"]
        mean_fd[sub_id] = mean_framewise_displacement(fd)
        max_fd[sub_id] = max_framewise_displacement(fd)

    summary = scrub_summary.copy()
    summary["mean_fd"] = pd.Series(mean_fd)
    summary["max_fd"] = pd.Series(max_fd)
    summary["high_peak_motion"] = summary["max_fd"] >= fd_threshold_peak
    summary["high_mean_motion"] = summary["mean_fd"] >= fd_threshold_mean_max
    summary["excluded_cohort"] = summary.index.isin(manually_excluded_subs)
    summary = summary[
        [
            "mean_fd",
            "max_fd",
            "high_peak_motion",
            "high_mean_motion",
            "excluded_cohort",
            "n_volumes",
            "n_flagged",
            "pct_flagged",
            "excluded",
        ]
    ]
    summary = summary.sort_index()

    out_path = outputs_dir / "qc" / "motion_summary.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_path, sep="\t")

    print(f"wrote {out_path} ({len(summary)} subjects)")
    print(
        summary[["mean_fd", "max_fd", "pct_flagged"]]
        .describe()
        .loc[["mean", "std", "min", "max"]]
    )

    for label, col, threshold_desc in [
        ("peak FD", "high_peak_motion", f">= {fd_threshold_peak}mm"),
        ("mean FD", "high_mean_motion", f">= {fd_threshold_mean_max}mm"),
    ]:
        flagged = summary[summary[col]]
        if flagged.empty:
            print(f"No subjects flagged for {label} {threshold_desc}.")
        else:
            print(
                f"[FLAG] {len(flagged)} subject(s) flagged for {label} {threshold_desc}: {list(flagged.index)}"
            )

    if manually_excluded_subs:
        print(
            f"[COHORT] {len(manually_excluded_subs)} subject(s) excluded via config subjects.exclude: "
            f"{sorted(manually_excluded_subs)}"
        )


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
