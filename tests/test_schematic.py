import nibabel as nib
import numpy as np
import pytest

from psychedelics_rs_fc.schematic import (
    REGION_COLORS,
    effect_colors,
    legend_handles,
    parcel_mask,
    regions_to_label_image,
    schaefer_regions,
)


def label_image():
    data = np.zeros((4, 4, 4), dtype=np.int16)
    data[0, :, :] = 1
    data[1, :, :] = 2
    data[2, :2, :] = 3
    return nib.Nifti1Image(data, np.eye(4))


def test_parcel_mask_selects_label_values():
    mask = np.asarray(parcel_mask(label_image(), [1, 3]).dataobj)
    assert mask.sum() == 16 + 8
    assert set(np.unique(mask)) == {0, 1}


def test_regions_to_label_image_later_masks_win():
    img = label_image()
    first, second = parcel_mask(img, [1, 2]), parcel_mask(img, [2])
    labels = np.asarray(regions_to_label_image([first, second]).dataobj)
    assert (labels[0] == 1).all() and (labels[1] == 2).all() and (labels[3] == 0).all()


def test_regions_to_label_image_needs_masks():
    with pytest.raises(ValueError):
        regions_to_label_image([])


def test_schaefer_regions_by_network_and_region():
    labels = [
        "17Networks_LH_DefaultA_PFCm_1",
        "17Networks_LH_DefaultA_pCunPCC_1",
        "17Networks_LH_ContA_PFCl_1",
    ]
    masks = schaefer_regions(
        label_image(),
        labels,
        {"DN_A": [("DefaultA", None)], "mPFC": [("DefaultA", "PFCm")]},
    )
    assert np.asarray(masks["DN_A"].dataobj).sum() == 32
    assert np.asarray(masks["mPFC"].dataobj).sum() == 16


def test_legend_handles_use_region_colours():
    handles = legend_handles(["DMN", "amygdala"])
    assert [h.get_label() for h in handles] == ["DMN", "amygdala"]
    assert all(name in REGION_COLORS for name in ["DN_A", "SMN_B", "H3 targets"])


def test_effect_colors_follow_the_scale_and_clip():
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("test", ["#0000ff", "#ff0000"])
    low, high, beyond = effect_colors([-0.8, 0.8, 2.0], cmap, -0.8, 0.8)
    assert (low, high) == ("#0000ff", "#ff0000")
    assert beyond == high
