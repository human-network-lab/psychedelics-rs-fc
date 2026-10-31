"""
Build confound regressor matrices for resting-state denoising (preregistration §4.1).

Per subject: 24 head motion parameters + top-N WM/CSF anatomical CompCor
components + cosine high-pass drift regressors, read from fMRIPrep's
confounds output (see src/psychedelics_rs_fc/confounds.py). No global signal
regression, no DVARS. FD-based spike regressors and the low-pass filter are
added in 11_scrub_and_bandpass.py, applied together with these regressors in
one nilearn call.

Usage
-----
    python 10_confound_regression.py                  # all subjects in fmriprep_dir
    python 10_confound_regression.py --subject sub-01  # single subject
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.confounds import build_confound_regressors
from psychedelics_rs_fc.io import make_filename

BOLD_SUFFIX = "task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def run(config: dict, subject: str | None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    n_compcor_wm = config["preprocessing"]["n_acompcor_wm"]
    n_compcor_csf = config["preprocessing"]["n_acompcor_csf"]
    if n_compcor_wm != n_compcor_csf:
        sys.exit(
            "n_acompcor_wm and n_acompcor_csf must be equal — nilearn's anat_separated "
            "compcor strategy applies a single n_compcor to both WM and CSF masks"
        )

    confounds_dir = outputs_dir / "confounds"
    confounds_dir.mkdir(parents=True, exist_ok=True)

    for sub_dir in find_subjects(fmriprep_dir, subject):
        sub_id = sub_dir.name
        bold_path = sub_dir / "func" / f"{sub_id}_{BOLD_SUFFIX}"

        if not bold_path.exists():
            print(f"[WARN] {bold_path} not found — skipping {sub_id}")
            continue

        confounds = build_confound_regressors(bold_path, n_compcor=n_compcor_wm)

        out_name = make_filename(sub=sub_id, desc="confounds", suffix="regressors")
        out_path = confounds_dir / out_name
        confounds.to_csv(out_path, sep="\t", index=False)
        print(
            f"{sub_id}: wrote {out_path} "
            f"({confounds.shape[0]} volumes x {confounds.shape[1]} regressors)"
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
