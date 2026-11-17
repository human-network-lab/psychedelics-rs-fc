"""
QC-FC criterion and distance-dependence (preregistration §4.1, "Motion QC"
items 1 and 3).

For every edge in the connectome, correlates that edge's FC value across all
subjects with subjects' mean FD (Spearman), producing the "QC-FC vector".
Reports the fraction of edges with a significant (uncorrected) QC-FC
correlation as the basis for the "if significant, tighten FD threshold"
decision. Also correlates (Pearson) that same QC-FC vector against inter-parcel Euclidean
distance (item 3; Parkes et al., 2018), to check for residual
distance-dependent motion contamination after cleaning. The literal §4.1
wording of item 1 (Spearman correlation between each participant's mean FC
and mean FD) is reported alongside (docs/decisions/003).

Depends on 30_motion_summary.py (mean FD) and 21_fc_matrix.py (FC matrices)
having already run. Computed over the analysis cohort (`participants.load_cohort`:
subjects.exclude and the flagged-volume rule applied, docs/decisions/009, 011).

Usage
-----
    python 31_qcfc_correlation.py
"""

from pathlib import Path

import pandas as pd

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename, read_fc
from psychedelics_rs_fc.parcellation import (
    atlas_source,
    load_schaefer_atlas,
    parcel_centroids,
    parcel_distance_matrix,
)
from psychedelics_rs_fc.participants import load_cohort
from psychedelics_rs_fc.qc import (
    compute_qcfc,
    mean_fc_fd_correlation,
    mean_fc_per_subject,
    qcfc_distance_correlation,
    qcfc_significant_fraction,
)


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_dir = outputs_dir / "qc"
    qc_dir.mkdir(parents=True, exist_ok=True)
    alpha = config["statistics"]["alpha"]

    mean_fd = load_cohort(config).set_index("sub")["mean_fd"]

    atlas = load_schaefer_atlas(
        n_rois=config["parcellation"]["n_parcels_primary"],
        yeo_networks=17,
        **atlas_source(config),
    )
    atlas_name = atlas.name

    fc_matrices = {}
    for sub_id in mean_fd.index:
        try:
            fc_matrices[sub_id] = read_fc(outputs_dir, sub_id, atlas_name)
        except FileNotFoundError:
            print(f"[WARN] no FC matrix — skipping {sub_id} (run 20/21 first)")

    n_subjects = len(fc_matrices)
    print(f"QC-FC over {n_subjects} subjects with both FC and motion data")

    qcfc = compute_qcfc(fc_matrices, mean_fd)
    frac_significant = qcfc_significant_fraction(
        qcfc, n_subjects=n_subjects, alpha=alpha
    )

    centroids = parcel_centroids(atlas)
    distance = parcel_distance_matrix(centroids)
    distance_r, distance_p = qcfc_distance_correlation(qcfc, distance)

    mean_fc_rho, mean_fc_p = mean_fc_fd_correlation(
        mean_fc_per_subject(fc_matrices), mean_fd
    )

    out_path = qc_dir / make_filename(sub=None, task=None, desc="qcfc", suffix="matrix")
    qcfc.to_csv(out_path, sep="\t")

    summary_path = qc_dir / "qcfc_summary.tsv"
    pd.DataFrame(
        [
            {
                "n_subjects": n_subjects,
                "alpha": alpha,
                "frac_significant": round(frac_significant, 4),
                "distance_r": round(distance_r, 4),
                "distance_p": round(distance_p, 6),
                "mean_fc_fd_rho": round(mean_fc_rho, 4),
                "mean_fc_fd_p": round(mean_fc_p, 6),
            }
        ]
    ).to_csv(summary_path, sep="\t", index=False)

    print(f"wrote {out_path}")
    print(f"wrote {summary_path}")
    print(
        f"fraction of edges with significant (uncorrected, alpha={alpha}) QC-FC correlation: "
        f"{frac_significant:.2%}"
    )
    print(
        "If this fraction looks high relative to what's typically reported in the literature "
        "(Parkes et al., 2018), consider tightening the FD threshold."
    )
    print(
        f"QC-FC vs. inter-parcel distance: r={distance_r:.4f}, p={distance_p:.6f} "
        "(nonzero indicates residual distance-dependent motion contamination)"
    )
    print(
        f"Literal §4.1 item 1 — Spearman(mean FC, mean FD) across subjects: rho={mean_fc_rho:.4f}, "
        f"p={mean_fc_p:.4f} (reported alongside, see docs/decisions/003)"
    )


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
