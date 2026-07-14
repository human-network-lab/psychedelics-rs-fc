"""Diagnostic plots for visual QC of preprocessing (fMRIPrep + denoising)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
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
