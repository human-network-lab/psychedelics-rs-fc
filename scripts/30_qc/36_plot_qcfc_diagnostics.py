"""
Visual QC-FC diagnostics (preregistration §4.1, "Motion QC" items 1 and 3).

Plots the QC-FC correlation distribution and QC-FC-vs-distance relationship
from 31_qcfc_correlation.py's outputs, so the motion QC criteria can be
checked visually rather than just from the summary numbers.

Depends on 31_qcfc_correlation.py having already produced
outputs/qc/group_desc-qcfc_matrix.tsv and outputs/qc/qcfc_summary.tsv.

Usage
-----
    python 36_plot_qcfc_diagnostics.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.parcellation import (
    load_schaefer_atlas,
    parcel_centroids,
    parcel_distance_matrix,
)
from psychedelics_rs_fc.plotting import plot_qcfc_diagnostics


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_dir = outputs_dir / "qc"

    qcfc_matrix_path = qc_dir / "group_desc-qcfc_matrix.tsv"
    summary_path = qc_dir / "qcfc_summary.tsv"
    if not qcfc_matrix_path.exists() or not summary_path.exists():
        sys.exit(
            f"{qcfc_matrix_path} / {summary_path} not found — run 31_qcfc_correlation.py first"
        )

    qcfc = pd.read_csv(qcfc_matrix_path, sep="\t", index_col=0)
    summary = pd.read_csv(summary_path, sep="\t").iloc[0]

    atlas = load_schaefer_atlas(
        n_rois=config["parcellation"]["n_parcels_primary"], yeo_networks=17
    )
    distance = parcel_distance_matrix(parcel_centroids(atlas))

    fig = plot_qcfc_diagnostics(
        qcfc,
        distance,
        frac_significant=summary["frac_significant"],
        alpha=summary["alpha"],
        title=f"QC-FC diagnostics (n={int(summary['n_subjects'])} subjects)",
    )

    out_path = qc_dir / "qcfc_diagnostics.png"
    fig.savefig(out_path, dpi=120)
    print(f"wrote {out_path}")


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
