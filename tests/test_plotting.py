import matplotlib

matplotlib.use("Agg")

import nibabel as nib
import numpy as np
import pandas as pd
import pytest
from matplotlib.figure import Figure

from psychedelics_rs_fc.plotting import plot_denoising_diagnostics, plot_qcfc_diagnostics

N_SCANS = 20


@pytest.fixture
def fake_run(tmp_path):
    shape = (4, 4, 4, N_SCANS)
    raw = nib.Nifti1Image(np.random.rand(*shape).astype("float32"), affine=np.eye(4))
    cleaned = nib.Nifti1Image(np.random.rand(*shape).astype("float32"), affine=np.eye(4))
    mask = nib.Nifti1Image(np.ones(shape[:3], dtype="uint8"), affine=np.eye(4))

    raw_path = tmp_path / "raw.nii.gz"
    cleaned_path = tmp_path / "cleaned.nii.gz"
    mask_path = tmp_path / "mask.nii.gz"
    nib.save(raw, raw_path)
    nib.save(cleaned, cleaned_path)
    nib.save(mask, mask_path)

    fd = np.abs(np.random.default_rng(0).standard_normal(N_SCANS)) * 0.3
    return raw_path, cleaned_path, mask_path, fd


def test_plot_denoising_diagnostics_returns_figure(fake_run):
    raw_path, cleaned_path, mask_path, fd = fake_run

    fig = plot_denoising_diagnostics(
        raw_path, cleaned_path, mask_path, fd, t_r=1.2, fd_threshold=0.5, title="sub-test"
    )

    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 3


def test_plot_qcfc_diagnostics_returns_figure():
    labels = [f"p{i}" for i in range(10)]
    n = len(labels)
    rng = np.random.default_rng(0)

    qcfc_data = rng.uniform(-1, 1, size=(n, n))
    np.fill_diagonal(qcfc_data, np.nan)
    qcfc = pd.DataFrame(qcfc_data, index=labels, columns=labels)

    distance_data = rng.uniform(10, 150, size=(n, n))
    np.fill_diagonal(distance_data, 0.0)
    distance = pd.DataFrame(distance_data, index=labels, columns=labels)

    fig = plot_qcfc_diagnostics(qcfc, distance, frac_significant=0.14, alpha=0.05, title="test")

    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 2
