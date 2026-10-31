import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.denoise import clean_bold

N_SCANS = 50


@pytest.fixture
def fake_bold(tmp_path):
    path = (
        tmp_path / "sub-01_task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz"
    )
    img = nib.Nifti1Image(
        np.random.rand(4, 4, 4, N_SCANS).astype("float32"), affine=np.eye(4)
    )
    nib.save(img, path)
    return path


def test_clean_bold_preserves_shape(fake_bold):
    rng = np.random.default_rng(0)
    confounds = pd.DataFrame(
        {"a": rng.standard_normal(N_SCANS), "b": rng.standard_normal(N_SCANS)}
    )

    cleaned = clean_bold(fake_bold, confounds, low_pass=0.1, t_r=1.2)

    assert cleaned.shape == (4, 4, 4, N_SCANS)
    assert not np.isnan(cleaned.get_fdata()).any()
