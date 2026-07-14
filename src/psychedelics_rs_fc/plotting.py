"""Diagnostic plots for visual QC of preprocessing (fMRIPrep + denoising)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from nilearn.plotting import plot_carpet


def plot_denoising_diagnostics(
    raw_bold_path: Path | str,
    cleaned_bold_path: Path | str,
    mask_path: Path | str,
    framewise_displacement,
    t_r: float,
    fd_threshold: float = 0.5,
    title: str | None = None,
) -> Figure:
    """Carpet plots (raw vs. cleaned) with an FD trace on top, for visual QC.

    A successful denoising run should show the flagged-volume bands (red,
    top panel) lining up with visibly disrupted stripes in the raw carpet
    plot (middle) that are largely gone in the cleaned carpet plot (bottom).
    """
    fd = np.asarray(framewise_displacement)
    time = np.arange(len(fd)) * t_r

    fig, axes = plt.subplots(
        3, 1, figsize=(12, 8), gridspec_kw={"height_ratios": [1, 3, 3]}
    )

    ax_fd = axes[0]
    ax_fd.plot(time, fd, color="black", linewidth=0.8)
    ax_fd.axhline(
        fd_threshold, color="red", linestyle="--", linewidth=0.8,
        label=f"FD > {fd_threshold} mm",
    )
    for t in time[fd > fd_threshold]:
        ax_fd.axvspan(t, t + t_r, color="red", alpha=0.15)
    ax_fd.set_xlim(0, time[-1] if len(time) else 1)
    ax_fd.set_ylabel("FD (mm)")
    ax_fd.legend(loc="upper right", fontsize=8)
    if title:
        ax_fd.set_title(title)

    plot_carpet(
        str(raw_bold_path), mask_img=str(mask_path), t_r=t_r,
        axes=axes[1], title="raw preprocessed",
    )
    plot_carpet(
        str(cleaned_bold_path), mask_img=str(mask_path), t_r=t_r,
        axes=axes[2], title="cleaned (confound-regressed + bandpass)",
    )

    fig.tight_layout()
    return fig


def plot_qcfc_diagnostics(
    qcfc: pd.DataFrame,
    distance: pd.DataFrame,
    frac_significant: float,
    alpha: float = 0.05,
    title: str | None = None,
) -> Figure:
    """QC-FC distribution and QC-FC-vs-distance plots (§4.1 Motion QC items 1 & 3).

    Left: histogram of the QC-FC correlation across all edges — for
    well-cleaned data this should center near zero. Right: QC-FC vs.
    inter-parcel distance (hexbin, since there are too many edges for a
    readable scatter) with a linear trend line — a negative slope indicates
    residual distance-dependent motion contamination (Parkes et al., 2018).
    """
    labels = qcfc.columns
    n = len(labels)
    iu = np.triu_indices(n, k=1)
    qcfc_edges = qcfc.to_numpy()[iu]
    distance_edges = distance.loc[labels, labels].to_numpy()[iu]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    ax_hist = axes[0]
    ax_hist.hist(qcfc_edges, bins=50, color="gray", edgecolor="black")
    ax_hist.axvline(0, color="red", linestyle="--", linewidth=1)
    ax_hist.set_xlabel("QC-FC correlation (Spearman r)")
    ax_hist.set_ylabel("number of edges")
    ax_hist.set_title(f"QC-FC distribution\n{frac_significant:.1%} of edges significant (alpha={alpha})")

    ax_scatter = axes[1]
    hb = ax_scatter.hexbin(distance_edges, qcfc_edges, gridsize=40, cmap="viridis", mincnt=1)
    coeffs = np.polyfit(distance_edges, qcfc_edges, 1)
    trend_x = np.array([distance_edges.min(), distance_edges.max()])
    ax_scatter.plot(trend_x, coeffs[0] * trend_x + coeffs[1], color="red", linewidth=2)
    ax_scatter.axhline(0, color="black", linewidth=0.5)
    ax_scatter.set_xlabel("inter-parcel distance (mm)")
    ax_scatter.set_ylabel("QC-FC correlation")
    r = np.corrcoef(distance_edges, qcfc_edges)[0, 1]
    ax_scatter.set_title(f"QC-FC vs. distance\nr = {r:.3f}")
    fig.colorbar(hb, ax=ax_scatter, label="edge count")

    if title:
        fig.suptitle(title)
    fig.tight_layout()
    return fig
