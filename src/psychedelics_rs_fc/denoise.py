"""Apply confound regression + bandpass filtering to preprocessed BOLD (§4.1).

Bandpass filtering and confound regression are applied together in a single
nilearn call, per §4.1 ("Bandpass filtering ... applied simultaneously with
confound regression"). The high-pass side of the 0.008-0.1 Hz band is already
implemented by the cosine drift regressors in the confound matrix (see
confounds.build_confound_regressors) — only the low-pass cutoff is passed
here, to avoid filtering the same band twice.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from nilearn import image
from nibabel import Nifti1Image


def clean_bold(
    bold_path: Path | str, confounds: pd.DataFrame, low_pass: float, t_r: float
) -> Nifti1Image:
    """Confound-regress and low-pass filter a preprocessed BOLD image."""
    return image.clean_img(
        str(bold_path),
        confounds=confounds,
        low_pass=low_pass,
        t_r=t_r,
        detrend=True,
        standardize=None,
    )
