"""Confound regressor construction for resting-state denoising (preregistration §4.1).

Builds 24 head motion parameters + top-N WM/CSF anatomical CompCor components +
cosine high-pass drift regressors, read directly from fMRIPrep's confounds
output via nilearn. No global signal regression (docs/decisions/001) and no
DVARS-based scrubbing here — FD-based spike regressors and the low-pass filter
are added downstream in scripts/10_preprocessing/11_scrub_and_bandpass.py, applied
together with these regressors in a single nilearn call so that bandpass
filtering and confound regression happen simultaneously (§4.1).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from nilearn.interfaces.fmriprep import load_confounds


def build_confound_regressors(
    bold_path: Path | str, n_compcor: int = 5, non_steady_state: bool = False
) -> pd.DataFrame:
    """Build the confound regressor matrix for one subject's rest-run BOLD file.

    Parameters
    ----------
    bold_path : path to the fMRIPrep preprocessed BOLD file (the sibling
        desc-confounds_timeseries.tsv/json are located automatically by nilearn).
    n_compcor : number of aCompCor components to keep per mask (WM and CSF each).
    non_steady_state : add one regressor per initial volume that fMRIPrep marks as
        non-steady-state, which removes it from the fit like a spike regressor
        (sensitivity variant, docs/decisions/020). The registered model has none.
    """
    confounds, sample_mask = load_confounds(
        str(bold_path),
        strategy=("motion", "compcor", "high_pass"),
        motion="full",
        compcor="anat_separated",
        n_compcor=n_compcor,
    )
    if non_steady_state and sample_mask is not None:
        dropped = sorted(set(range(len(confounds))) - set(int(i) for i in sample_mask))
        for i in dropped:
            spike = np.zeros(len(confounds))
            spike[i] = 1.0
            confounds[f"non_steady_state_{i:03d}"] = spike
    return confounds


def build_spike_regressors(
    framewise_displacement: pd.Series, fd_threshold: float = 0.5
) -> pd.DataFrame:
    """One nuisance spike regressor per flagged volume (Power et al., 2014; §4.1).

    A volume is flagged if its FD exceeds fd_threshold, or if it is the volume
    immediately following a flagged volume. Each flagged volume gets its own
    one-hot column — not a single combined censoring column, and not DVARS-based.
    """
    n = len(framewise_displacement)
    fd = framewise_displacement.to_numpy()

    flagged = set(np.flatnonzero(fd > fd_threshold).tolist())
    flagged |= {i + 1 for i in flagged if i + 1 < n}
    flagged = sorted(flagged)

    columns = {
        f"motion_outlier_{col_idx:03d}": (np.arange(n) == vol_idx).astype(int)
        for col_idx, vol_idx in enumerate(flagged)
    }
    return pd.DataFrame(columns, index=framewise_displacement.index)


def flagged_fraction(spike_regressors: pd.DataFrame, n_volumes: int) -> float:
    """Fraction of volumes flagged as motion spikes (one column per flagged volume)."""
    return spike_regressors.shape[1] / n_volumes
