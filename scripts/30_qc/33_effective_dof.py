"""
Effective temporal degrees of freedom per subject (descriptive QC, not registered).

The registered tDOF-loss measure is the mean number of flagged volumes per
group (§4.1 Motion QC item 3; notebook 01, Table 1). This adds a direct
estimate of what is left after denoising: white noise cleaned with each
subject's confound matrix (motion, aCompCor, cosine drifts, spike
regressors) and the low-pass filter, exactly as the BOLD data, gives the
variance of null Fisher-z correlations and hence the effective degrees of
freedom (`qc.effective_temporal_dof`). Reported for transparency next to
the flagged-volume counts; it does not exclude anyone.

Inputs:
    outputs/confounds/sub-*_task-rest_desc-confounds_regressors.tsv   (from 11)
    outputs/qc/motion_summary.tsv                                      (from 30)

Outputs:
    outputs/qc/effective_dof.tsv   (sub, n_regressors, n_flagged, dof_eff)

Usage
-----
    python 33_effective_dof.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.qc import effective_temporal_dof

SPIKE_PREFIX = "motion_outlier_"


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    preprocessing = config["preprocessing"]
    motion = pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t")

    rows = []
    for sub_id in motion["sub"]:
        regressors = pd.read_csv(
            outputs_dir
            / "confounds"
            / make_filename(sub=sub_id, desc="confounds", suffix="regressors"),
            sep="\t",
        )
        rows.append(
            {
                "sub": sub_id,
                "n_regressors": regressors.shape[1],
                "n_flagged": int(regressors.columns.str.startswith(SPIKE_PREFIX).sum()),
                "dof_eff": effective_temporal_dof(
                    regressors,
                    low_pass=preprocessing["bandpass_high"],
                    t_r=preprocessing["tr_seconds"],
                    seed=config["statistics"]["random_seed"],
                ),
            }
        )
    table = pd.DataFrame(rows)
    out_path = outputs_dir / "qc" / "effective_dof.tsv"
    table.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {out_path}")
    print(table["dof_eff"].describe().round(1).to_string())


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
