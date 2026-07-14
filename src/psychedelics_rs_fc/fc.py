"""Functional connectivity matrix computation (preregistration §4.3)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_fc_matrix(timeseries: pd.DataFrame) -> pd.DataFrame:
    """Parcel-by-parcel Pearson correlation matrix, Fisher-z transformed.

    The diagonal (self-connections) is set to NaN, not 1.0/inf, so it can't
    be silently included in downstream edge averages.
    """
    corr = timeseries.corr(method="pearson").to_numpy(copy=True)
    np.fill_diagonal(corr, 0.0)  # avoid arctanh(1) = inf; overwritten with NaN below
    z = np.arctanh(corr)
    np.fill_diagonal(z, np.nan)
    return pd.DataFrame(z, index=timeseries.columns, columns=timeseries.columns)
