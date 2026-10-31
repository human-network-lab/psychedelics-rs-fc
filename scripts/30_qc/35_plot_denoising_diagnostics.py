"""
Generate visual QC diagnostics for denoising (preregistration §4.1).

For each subject, plots the FD trace (0.5 mm threshold + flagged volumes
highlighted) alongside carpet plots of the raw preprocessed and cleaned BOLD
data, so denoising can be checked visually rather than just trusting the
pipeline ran without errors. Depends on 10_confound_regression.py and
11_scrub_and_bandpass.py having already produced their outputs for a subject
(subjects excluded by 11 for >30% flagged volumes have no cleaned BOLD and
are skipped here).

Usage
-----
    python 35_plot_denoising_diagnostics.py                  # all subjects
    python 35_plot_denoising_diagnostics.py --subject sub-01  # single subject
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.plotting import plot_denoising_diagnostics

BOLD_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
MASK_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-brain_mask.nii.gz"
RAW_CONFOUNDS_SUFFIX = "task-rest_desc-confounds_timeseries.tsv"


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def run(config: dict, subject: str | None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    t_r = config["preprocessing"]["tr_seconds"]
    fd_threshold = config["preprocessing"]["fd_threshold"]

    cleaned_dir = outputs_dir / "cleaned"
    qc_plots_dir = outputs_dir / "qc_plots"
    qc_plots_dir.mkdir(parents=True, exist_ok=True)

    for sub_dir in find_subjects(fmriprep_dir, subject):
        sub_id = sub_dir.name
        raw_bold_path = sub_dir / "func" / f"{sub_id}_{BOLD_SUFFIX}"
        mask_path = sub_dir / "func" / f"{sub_id}_{MASK_SUFFIX}"
        raw_confounds_path = sub_dir / "func" / f"{sub_id}_{RAW_CONFOUNDS_SUFFIX}"
        cleaned_bold_path = cleaned_dir / make_filename(
            sub=sub_id, desc="cleaned", suffix="bold", ext="nii.gz"
        )

        required = (raw_bold_path, mask_path, raw_confounds_path, cleaned_bold_path)
        missing = [p for p in required if not p.exists()]
        if missing:
            print(
                f"[WARN] {sub_id}: missing {[p.name for p in missing]} — skipping "
                "(run 10/11 first, or subject may have been excluded by 11)"
            )
            continue

        fd = pd.read_csv(raw_confounds_path, sep="\t")["framewise_displacement"].fillna(0)

        fig = plot_denoising_diagnostics(
            raw_bold_path,
            cleaned_bold_path,
            mask_path,
            fd,
            t_r=t_r,
            fd_threshold=fd_threshold,
            title=f"{sub_id} denoising QC",
        )
        out_path = qc_plots_dir / make_filename(sub=sub_id, desc="denoising", suffix="qc", ext="png")
        fig.savefig(out_path, dpi=120)
        plt.close(fig)
        print(f"{sub_id}: wrote {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--subject", metavar="sub-XX", help="Process a single subject only")
    args = parser.parse_args()

    run(load_config(), args.subject)


if __name__ == "__main__":
    main()
