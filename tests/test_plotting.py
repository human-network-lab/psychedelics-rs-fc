import matplotlib

matplotlib.use("Agg")

import nibabel as nib
import numpy as np
import pandas as pd
import pytest
from matplotlib.figure import Figure

from psychedelics_rs_fc.plotting import (
    plot_denoising_diagnostics,
    plot_motion_match_diagnostics,
    plot_qcfc_diagnostics,
)

N_SCANS = 20


@pytest.fixture
def fake_run(tmp_path):
    shape = (4, 4, 4, N_SCANS)
    raw = nib.Nifti1Image(np.random.rand(*shape).astype("float32"), affine=np.eye(4))
    cleaned = nib.Nifti1Image(
        np.random.rand(*shape).astype("float32"), affine=np.eye(4)
    )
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
        raw_path,
        cleaned_path,
        mask_path,
        fd,
        t_r=1.2,
        fd_threshold=0.5,
        title="sub-test",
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

    fig = plot_qcfc_diagnostics(
        qcfc, distance, frac_significant=0.14, alpha=0.05, title="test"
    )

    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 2


def test_plot_motion_match_diagnostics_no_drops():
    subs = [f"sub-{i:02d}" for i in range(10)]
    mean_fd = pd.Series(
        [0.10, 0.11, 0.09, 0.10, 0.12, 0.11, 0.09, 0.10, 0.11, 0.10], index=subs
    )
    groups = pd.Series(["users"] * 5 + ["nonusers"] * 5, index=subs)
    log = pd.DataFrame(
        [
            {
                "iteration": 0,
                "n_a": 5,
                "n_b": 5,
                "mean_fd_a": 0.104,
                "mean_fd_b": 0.102,
                "t": 0.05,
                "p": 0.96,
                "dropped_sub": None,
            }
        ]
    )

    fig = plot_motion_match_diagnostics(mean_fd, groups, log, alpha=0.05, title="test")

    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 2


def test_plot_motion_match_diagnostics_with_drops():
    subs = [f"sub-{i:02d}" for i in range(10)]
    mean_fd = pd.Series(
        [0.30, 0.11, 0.09, 0.10, 0.25, 0.11, 0.09, 0.10, 0.11, 0.10], index=subs
    )
    groups = pd.Series(["users"] * 5 + ["nonusers"] * 5, index=subs)
    log = pd.DataFrame(
        [
            {
                "iteration": 0,
                "n_a": 5,
                "n_b": 5,
                "mean_fd_a": 0.17,
                "mean_fd_b": 0.102,
                "t": 3.1,
                "p": 0.02,
                "dropped_sub": "sub-00",
            },
            {
                "iteration": 1,
                "n_a": 4,
                "n_b": 5,
                "mean_fd_a": 0.14,
                "mean_fd_b": 0.102,
                "t": 1.2,
                "p": 0.08,
                "dropped_sub": None,
            },
        ]
    )

    fig = plot_motion_match_diagnostics(mean_fd, groups, log, alpha=0.05, title="test")

    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 2
