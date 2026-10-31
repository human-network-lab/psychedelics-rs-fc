"""
H3 supplementary — seed-to-voxel group maps (descriptive only, not confirmatory).

Preregistration §3 H3 / §4.3-4.4: seed-to-voxel maps (6 mm FWHM smoothing), group
contrast with permutation inference and TFCE (5,000 permutations). The
preregistration names FSL randomise; this uses nilearn's
`non_parametric_inference` (permuted OLS with TFCE), the same model in Python.

Per subject and seed: Fisher-z correlation of the seed timeseries (from
22_seed_timeseries.py, Schaefer 200 seeds) with every voxel in the group mask
(intersection of the cohort's fMRIPrep brain masks). Group model: users vs
non-users with age, sex and mean FD as covariates (same as the ROI-level ANCOVA),
two-sided; maps smoothed with 6 mm FWHM before the group model.

Inputs:
    outputs/cleaned/sub-*_task-rest_desc-cleaned_bold.nii.gz
    outputs/seed_timeseries/sub-*_task-rest_atlas-schaefer200-17networks_desc-seeds_timeseries.tsv
    fMRIPrep brain masks (paths.fmriprep)

Outputs:
    outputs/seed_voxel/sub-*_task-rest_seed-{label}_metric-pearson_desc-voxel_seedfc.nii.gz
    outputs/confirmatory/h3_seed_emotional/wholebrain/
        group_desc-brainmask_mask.nii.gz
        group_seed-{label}_desc-wholebrain_tstat.nii.gz       (group t, users > non-users)
        group_seed-{label}_desc-wholebrain_tfce.nii.gz
        group_seed-{label}_desc-wholebrain_logpfwe.nii.gz     (-log10 FWE p, TFCE)
        group_desc-wholebrain_summary.tsv

Usage
-----
    python 44_h3_wholebrain.py                 # 5,000 permutations
    python 44_h3_wholebrain.py --n-perm 100    # quick check

See: preregistration_amendment.md §3 H3 (supplementary)
"""

import argparse
import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from nilearn.glm.second_level import non_parametric_inference

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import MASK_SUFFIX, make_filename
from psychedelics_rs_fc.participants import build_analysis_cohort
from psychedelics_rs_fc.seeds import seed_to_voxel_fc
from psychedelics_rs_fc.stats import build_design_matrix

COVARIATES = ["age", "sex", "mean_fd"]
SEEDS = ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]
SEED_ATLAS = "schaefer200-17networks"
SMOOTHING_FWHM_MM = 6.0
N_PERM_PREREGISTERED = 5000
FWE_ALPHA = 0.05


def group_brain_mask(fmriprep_dir: Path, subjects: list[str]) -> nib.Nifti1Image:
    masks = [
        nib.load(fmriprep_dir / sub_id / "func" / f"{sub_id}_{MASK_SUFFIX}")
        for sub_id in subjects
    ]
    data = np.logical_and.reduce([np.asarray(m.dataobj) > 0 for m in masks])
    return nib.Nifti1Image(data.astype(np.uint8), masks[0].affine)


def write_subject_maps(
    subjects: list[str], outputs_dir: Path, mask_img: nib.Nifti1Image, out_dir: Path
) -> None:
    mask = np.asarray(mask_img.dataobj).astype(bool)
    for sub_id in subjects:
        paths = {
            seed: out_dir
            / make_filename(
                sub=sub_id,
                seed=seed,
                metric="pearson",
                desc="voxel",
                suffix="seedfc",
                ext="nii.gz",
            )
            for seed in SEEDS
        }
        if all(path.exists() for path in paths.values()):
            continue
        bold_img = nib.load(
            outputs_dir
            / "cleaned"
            / make_filename(sub=sub_id, desc="cleaned", suffix="bold", ext="nii.gz")
        )
        if not np.allclose(bold_img.affine, mask_img.affine):
            raise ValueError(f"{sub_id}: BOLD grid differs from the brain mask")
        bold = bold_img.get_fdata(dtype=np.float32)
        seeds_ts = pd.read_csv(
            outputs_dir
            / "seed_timeseries"
            / make_filename(
                sub=sub_id, atlas=SEED_ATLAS, desc="seeds", suffix="timeseries"
            ),
            sep="\t",
        )
        for seed, path in paths.items():
            z_map = np.zeros(mask.shape, dtype=np.float32)
            z_map[mask] = seed_to_voxel_fc(bold, mask, seeds_ts[seed].to_numpy())
            nib.save(nib.Nifti1Image(z_map, mask_img.affine), path)
        print(f"{sub_id}: wrote {len(paths)} seed-to-voxel maps")


def peak_mni(stat_img: nib.Nifti1Image) -> tuple[float, float, float, float]:
    data = np.asarray(stat_img.dataobj)
    index = np.unravel_index(np.nanargmax(np.abs(data)), data.shape)
    x, y, z = nib.affines.apply_affine(stat_img.affine, index)
    return float(x), float(y), float(z), float(data[index])


def run(config: dict, n_perm: int) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    voxel_dir = outputs_dir / "seed_voxel"
    out_dir = outputs_dir / "confirmatory" / "h3_seed_emotional" / "wholebrain"
    voxel_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    stats_config = config["statistics"]

    cohort = build_analysis_cohort(
        pd.read_csv(config["subjects"]["file"], sep="\t"),
        pd.read_csv(outputs_dir / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    subjects = cohort["sub"].tolist()
    mask_img = group_brain_mask(fmriprep_dir, subjects)
    nib.save(
        mask_img,
        out_dir
        / make_filename(task=None, desc="brainmask", suffix="mask", ext="nii.gz"),
    )
    print(
        f"group mask: {int(np.asarray(mask_img.dataobj).sum())} voxels, {len(subjects)} subjects"
    )

    write_subject_maps(subjects, outputs_dir, mask_img, voxel_dir)

    design = (
        build_design_matrix(cohort, COVARIATES)
        .drop(columns="const")
        .reset_index(drop=True)
    )
    rows = []
    for seed in SEEDS:
        maps = [
            str(
                voxel_dir
                / make_filename(
                    sub=sub_id,
                    seed=seed,
                    metric="pearson",
                    desc="voxel",
                    suffix="seedfc",
                    ext="nii.gz",
                )
            )
            for sub_id in subjects
        ]
        result = non_parametric_inference(
            maps,
            design_matrix=design,
            second_level_contrast="group_users",
            mask=mask_img,
            smoothing_fwhm=SMOOTHING_FWHM_MM,
            model_intercept=True,
            n_perm=n_perm,
            two_sided_test=True,
            random_state=stats_config["random_seed"],
            n_jobs=6,
            tfce=True,
        )
        for key, desc in [
            ("t", "tstat"),
            ("tfce", "tfce"),
            ("logp_max_tfce", "logpfwe"),
        ]:
            nib.save(
                result[key],
                out_dir
                / make_filename(
                    task=None, seed=seed, desc="wholebrain", suffix=desc, ext="nii.gz"
                ),
            )
        logp = np.asarray(result["logp_max_tfce"].dataobj)
        x, y, z, t_peak = peak_mni(result["t"])
        rows.append(
            {
                "seed": seed,
                "n_perm": n_perm,
                "min_p_fwe_tfce": float(10 ** -np.nanmax(logp)),
                "n_voxels_p_fwe_below_05": int(np.sum(logp > -np.log10(FWE_ALPHA))),
                "peak_t": t_peak,
                "peak_x": x,
                "peak_y": y,
                "peak_z": z,
            }
        )
        print(rows[-1])

    summary_path = out_dir / make_filename(
        task=None, desc="wholebrain", suffix="summary"
    )
    pd.DataFrame(rows).to_csv(summary_path, sep="\t", index=False)
    print(f"wrote {summary_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--n-perm",
        type=int,
        default=N_PERM_PREREGISTERED,
        help=f"permutations (default {N_PERM_PREREGISTERED}, as preregistered)",
    )
    args = parser.parse_args()

    run(load_config(), args.n_perm)


if __name__ == "__main__":
    main()
