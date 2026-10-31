"""
Scrub and bandpass-filter resting-state BOLD data (preregistration §4.1).

Depends on 10_confound_regression.py having already run for each subject —
this script reads that script's regressors output and finalizes it by adding
one nuisance spike regressor per flagged volume: FD > 0.5 mm, plus the volume
immediately after it (Power et al., 2014; no DVARS). Participants with more
than 30% flagged volumes are excluded (not cleaned). For included subjects,
confound regression and low-pass filtering (0.1 Hz) are applied to the BOLD
image in a single nilearn call — the high-pass side of the 0.008-0.1 Hz band
is already in the confound matrix via the cosine drift regressors built in
10_confound_regression.py, so passing a separate numeric high-pass here would
filter the same band twice.

Usage
-----
    python 11_scrub_and_bandpass.py                  # all subjects in fmriprep_dir
    python 11_scrub_and_bandpass.py --subject sub-01  # single subject
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.confounds import build_spike_regressors, flagged_fraction
from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.denoise import clean_bold
from psychedelics_rs_fc.io import make_filename

BOLD_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
RAW_CONFOUNDS_SUFFIX = "task-rest_desc-confounds_timeseries.tsv"


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def update_scrub_summary(summary_path: Path, sub_id: str, row: dict) -> None:
    if summary_path.exists():
        summary = pd.read_csv(summary_path, sep="\t", index_col="sub")
        summary.loc[sub_id] = row
    else:
        summary = pd.DataFrame([row], index=pd.Index([sub_id], name="sub"))
    summary.sort_index().to_csv(summary_path, sep="\t")


def run(config: dict, subject: str | None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    fd_threshold = config["preprocessing"]["fd_threshold"]
    max_censored_fraction = config["preprocessing"]["max_censored_fraction"]
    bandpass_high = config["preprocessing"]["bandpass_high"]
    t_r = config["preprocessing"]["tr_seconds"]

    confounds_dir = outputs_dir / "confounds"
    cleaned_dir = outputs_dir / "cleaned"
    cleaned_dir.mkdir(parents=True, exist_ok=True)
    summary_path = confounds_dir / "scrub_summary.tsv"

    for sub_dir in find_subjects(fmriprep_dir, subject):
        sub_id = sub_dir.name
        bold_path = sub_dir / "func" / f"{sub_id}_{BOLD_SUFFIX}"
        raw_confounds_path = sub_dir / "func" / f"{sub_id}_{RAW_CONFOUNDS_SUFFIX}"
        regressors_path = confounds_dir / make_filename(
            sub=sub_id, desc="confounds", suffix="regressors"
        )

        if not bold_path.exists() or not raw_confounds_path.exists():
            print(f"[WARN] missing BOLD/confounds for {sub_id} — skipping")
            continue
        if not regressors_path.exists():
            print(
                f"[WARN] {regressors_path} not found — "
                f"run 10_confound_regression.py first for {sub_id}, skipping"
            )
            continue

        regressors = pd.read_csv(regressors_path, sep="\t")
        # Drop any spike columns from a previous run of this script, so re-running
        # it (without re-running 10_confound_regression.py first) stays idempotent.
        regressors = regressors.loc[:, ~regressors.columns.str.startswith("motion_outlier_")]
        fd = pd.read_csv(raw_confounds_path, sep="\t")["framewise_displacement"]
        spikes = build_spike_regressors(fd, fd_threshold=fd_threshold)

        n_volumes = len(regressors)
        pct_flagged = flagged_fraction(spikes, n_volumes)
        excluded = pct_flagged > max_censored_fraction

        full_regressors = pd.concat([regressors, spikes], axis=1)
        full_regressors.to_csv(regressors_path, sep="\t", index=False)

        update_scrub_summary(
            summary_path,
            sub_id,
            {
                "n_volumes": n_volumes,
                "n_flagged": spikes.shape[1],
                "pct_flagged": round(pct_flagged, 4),
                "excluded": excluded,
            },
        )

        if excluded:
            print(
                f"[EXCLUDE] {sub_id}: {pct_flagged:.1%} volumes flagged "
                f"(> {max_censored_fraction:.0%}) — skipping cleaning"
            )
            continue

        cleaned_img = clean_bold(bold_path, full_regressors, low_pass=bandpass_high, t_r=t_r)
        out_path = cleaned_dir / make_filename(
            sub=sub_id, desc="cleaned", suffix="bold", ext="nii.gz"
        )
        cleaned_img.to_filename(out_path)
        print(
            f"{sub_id}: {spikes.shape[1]} volumes flagged ({pct_flagged:.1%}) — wrote {out_path}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--subject", metavar="sub-XX", help="Process a single subject only")
    args = parser.parse_args()

    run(load_config(), args.subject)


if __name__ == "__main__":
    main()
