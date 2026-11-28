import json

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.confounds import (
    build_confound_regressors,
    build_spike_regressors,
    flagged_fraction,
)

N_SCANS = 20
MOTION_BASES = ["trans_x", "trans_y", "trans_z", "rot_x", "rot_y", "rot_z"]


@pytest.fixture
def fake_fmriprep_func(tmp_path):
    func_dir = tmp_path / "sub-01" / "func"
    func_dir.mkdir(parents=True)

    bold_path = (
        func_dir / "sub-01_task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
    )
    img = nib.Nifti1Image(
        np.random.rand(4, 4, 4, N_SCANS).astype("float32"), affine=np.eye(4)
    )
    nib.save(img, bold_path)

    rng = np.random.default_rng(0)
    cols = {}
    for base in MOTION_BASES:
        cols[base] = rng.standard_normal(N_SCANS)
        cols[f"{base}_derivative1"] = rng.standard_normal(N_SCANS)
        cols[f"{base}_power2"] = rng.standard_normal(N_SCANS)
        cols[f"{base}_derivative1_power2"] = rng.standard_normal(N_SCANS)
    for i in range(8):
        cols[f"w_comp_cor_{i:02d}"] = rng.standard_normal(N_SCANS)
    for i in range(8):
        cols[f"c_comp_cor_{i:02d}"] = rng.standard_normal(N_SCANS)
    for i in range(4):
        cols[f"a_comp_cor_{i:02d}"] = rng.standard_normal(N_SCANS)
    for i in range(3):
        cols[f"cosine{i:02d}"] = rng.standard_normal(N_SCANS)
    cols["framewise_displacement"] = np.abs(rng.standard_normal(N_SCANS)) * 0.1

    confounds_df = pd.DataFrame(cols)
    confounds_df.to_csv(
        func_dir / "sub-01_task-rest_desc-confounds_timeseries.tsv",
        sep="\t",
        index=False,
    )

    meta = {
        c: {"Method": "aCompCor", "Mask": "WM"}
        for c in cols
        if c.startswith("w_comp_cor")
    }
    meta.update(
        {
            c: {"Method": "aCompCor", "Mask": "CSF"}
            for c in cols
            if c.startswith("c_comp_cor")
        }
    )
    meta.update(
        {
            c: {"Method": "aCompCor", "Mask": "combined"}
            for c in cols
            if c.startswith("a_comp_cor")
        }
    )
    (func_dir / "sub-01_task-rest_desc-confounds_timeseries.json").write_text(
        json.dumps(meta)
    )

    return bold_path


def test_non_steady_state_volumes_get_one_regressor_each(fake_fmriprep_func):
    tsv = fake_fmriprep_func.parent / "sub-01_task-rest_desc-confounds_timeseries.tsv"
    table = pd.read_csv(tsv, sep="\t")
    for i in range(2):
        table[f"non_steady_state_outlier{i:02d}"] = (np.arange(N_SCANS) == i).astype(
            float
        )
    table.to_csv(tsv, sep="\t", index=False)

    default = build_confound_regressors(fake_fmriprep_func, n_compcor=5)
    variant = build_confound_regressors(
        fake_fmriprep_func, n_compcor=5, non_steady_state=True
    )

    assert not any(c.startswith("non_steady_state") for c in default.columns)
    added = [c for c in variant.columns if c.startswith("non_steady_state")]
    assert added == ["non_steady_state_000", "non_steady_state_001"]
    assert variant["non_steady_state_001"].tolist() == [0.0, 1.0] + [0.0] * (
        N_SCANS - 2
    )


def test_build_confound_regressors_selects_expected_columns(fake_fmriprep_func):
    confounds = build_confound_regressors(fake_fmriprep_func, n_compcor=5)

    assert len(confounds) == N_SCANS

    motion_cols = [
        f"{base}{suffix}"
        for base in MOTION_BASES
        for suffix in ("", "_derivative1", "_power2", "_derivative1_power2")
    ]
    assert set(motion_cols).issubset(confounds.columns)

    assert {f"w_comp_cor_{i:02d}" for i in range(5)}.issubset(confounds.columns)
    assert {f"c_comp_cor_{i:02d}" for i in range(5)}.issubset(confounds.columns)
    assert not any(
        c.startswith("w_comp_cor_0") and int(c[-2:]) >= 5 for c in confounds.columns
    )

    assert not any(c.startswith("a_comp_cor") for c in confounds.columns)
    assert not any(
        c in ("framewise_displacement", "std_dvars", "dvars") for c in confounds.columns
    )

    assert any(c.startswith("cosine") for c in confounds.columns)

    assert confounds.isna().sum().sum() == 0


def test_spike_regressors_flags_fd_and_subsequent_volume():
    fd = pd.Series([np.nan, 0.1, 0.6, 0.2, 0.7, 0.1, 0.1, 0.1, 0.1, 0.1])

    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    assert spikes.shape == (10, 4)
    flagged_volumes = {
        int(np.flatnonzero(spikes[col].to_numpy())[0]) for col in spikes.columns
    }
    assert flagged_volumes == {2, 3, 4, 5}
    assert (spikes.sum(axis=0) == 1).all()


def test_spike_regressors_dedupes_overlapping_flags():
    fd = pd.Series([np.nan, 0.6, 0.6, 0.1, 0.1])

    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    flagged_volumes = {
        int(np.flatnonzero(spikes[col].to_numpy())[0]) for col in spikes.columns
    }
    assert flagged_volumes == {1, 2, 3}
    assert spikes.shape[1] == 3


def test_spike_regressors_last_volume_flagged_no_out_of_range():
    fd = pd.Series([np.nan, 0.1, 0.1, 0.6])

    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    assert spikes.shape == (4, 1)
    assert spikes.iloc[3, 0] == 1


def test_spike_regressors_no_flags_below_threshold():
    fd = pd.Series([np.nan, 0.1, 0.2, 0.3])

    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    assert spikes.shape == (4, 0)


def test_flagged_fraction():
    fd = pd.Series([np.nan, 0.1, 0.6, 0.2, 0.7, 0.1, 0.1, 0.1, 0.1, 0.1])
    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    assert flagged_fraction(spikes, n_volumes=10) == 0.4


def test_flagged_fraction_no_spikes():
    fd = pd.Series([np.nan, 0.1, 0.2, 0.3])
    spikes = build_spike_regressors(fd, fd_threshold=0.5)

    assert flagged_fraction(spikes, n_volumes=4) == 0.0
