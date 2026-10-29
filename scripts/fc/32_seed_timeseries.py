"""
Extract seed and H3-target timeseries and seed-based FC per subject (§4.2-4.3, H3-H4).

Seeds (definitions in src/psychedelics_rs_fc/seeds.py):
    cortical    — mPFC, PCC, dACC, DLPFC: mean of Schaefer 200 (17-network) parcel
                  timeseries from 30_parcel_timeseries.py
    subcortical — amygdala, caudate, putamen, thalamus: Harvard-Oxford subcortical,
                  50% threshold, left+right merged, extracted from the cleaned BOLD
H3 targets: ACC, FMC, frontal pole, MFG, fusiform, parahippocampal (Harvard-Oxford
cortical, 50% threshold) + amygdala.

All atlases are resampled once to the BOLD grid (nearest neighbour; identical for
every subject, checked). Seed FC = Fisher-z correlation of each seed with:
    schaefer200-17networks   — every Schaefer parcel (used by H4)
    harvardoxford-exclusive  — every H3 target minus the seed's voxels
                               (primary H3, docs/decisions/010)
    harvardoxford            — every H3 target as in the atlas, overlap included
                               (H3 sensitivity)
A target identical to the seed (amygdala seed -> amygdala target) is left out of
both H3 sets. Like 30/31, this runs for every subject with cleaned BOLD; cohort
exclusions are applied in the confirmatory scripts.

Inputs:
    outputs/cleaned/sub-*_task-rest_desc-cleaned_bold.nii.gz
    outputs/timeseries/sub-*_task-rest_atlas-{atlas}_timeseries.tsv   ({atlas} = schaefer200-17networks by default)

Outputs:
    outputs/seed_timeseries/sub-*_task-rest_atlas-{atlas}_desc-seeds_timeseries.tsv
    outputs/seed_timeseries/sub-*_task-rest_atlas-{atlas}_desc-h3targets_timeseries.tsv
    outputs/seed_fc/sub-*_task-rest_seed-{label}_atlas-{atlas}_metric-pearson_seedfc.tsv
        rows = targets, columns: target_set, z
    outputs/seed_fc/group_atlas-{atlas}_desc-h3overlap_voxels.tsv
        per seed x target: target voxels, voxels shared with the seed

Usage
-----
    python 32_seed_timeseries.py                  # all subjects
    python 32_seed_timeseries.py --subject sub-01  # single subject
    python 32_seed_timeseries.py --n-parcels 400   # Schaefer 400 robustness (§4.2); run 30 first
"""

import argparse
import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.parcellation import load_schaefer_atlas
from psychedelics_rs_fc.seeds import (
    CORTICAL_SEEDS,
    H3_CORTICAL_TARGETS,
    H3_SUBCORTICAL_TARGETS,
    HO_CORTICAL,
    HO_SUBCORTICAL,
    SUBCORTICAL_SEEDS,
    bilateral,
    cortical_seed_parcels,
    exclude_seed_voxels,
    load_harvard_oxford_regions,
    mean_parcel_signal,
    region_mean_timeseries,
    resample_labels_to_grid,
    seed_to_targets_fc,
)

TARGET_SET_EXCLUSIVE = "harvardoxford-exclusive"
TARGET_SET_OVERLAP = "harvardoxford"


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def build_grid_regions(reference_img: nib.Nifti1Image, n_parcels: int) -> dict:
    """Schaefer parcels, subcortical seeds, H3 targets and seed masks on the BOLD grid."""
    atlas = load_schaefer_atlas(n_rois=n_parcels, yeo_networks=17)
    schaefer = resample_labels_to_grid(nib.load(atlas.maps), reference_img)
    subcortical = resample_labels_to_grid(
        load_harvard_oxford_regions(HO_SUBCORTICAL, bilateral(SUBCORTICAL_SEEDS)), reference_img
    )
    cortical_targets = resample_labels_to_grid(
        load_harvard_oxford_regions(HO_CORTICAL, H3_CORTICAL_TARGETS), reference_img
    )

    # H3 targets in one label array: cortical targets 1..6, then the subcortical ones
    target_names = list(H3_CORTICAL_TARGETS) + H3_SUBCORTICAL_TARGETS
    targets = cortical_targets.copy()
    for offset, name in enumerate(H3_SUBCORTICAL_TARGETS, start=len(H3_CORTICAL_TARGETS) + 1):
        target_voxels = subcortical == list(SUBCORTICAL_SEEDS).index(name) + 1
        if np.any(targets[target_voxels] > 0):
            raise ValueError(f"subcortical target {name!r} overlaps a cortical target")
        targets[target_voxels] = offset

    cortical_seeds = cortical_seed_parcels(atlas.labels[1:], CORTICAL_SEEDS)
    seed_masks = {
        seed: np.isin(schaefer, [atlas.labels.index(p) for p in parcels])
        for seed, parcels in cortical_seeds.items()
    }
    for value, seed in enumerate(SUBCORTICAL_SEEDS, start=1):
        seed_masks[seed] = subcortical == value

    return {
        "atlas": atlas,
        "cortical_seeds": cortical_seeds,
        "subcortical": subcortical,
        "targets": targets,
        "target_names": target_names,
        "seed_masks": seed_masks,
    }


def overlap_table(targets: np.ndarray, target_names: list[str], seed_masks: dict) -> pd.DataFrame:
    rows = []
    for seed, mask in seed_masks.items():
        for value, name in enumerate(target_names, start=1):
            target_voxels = targets == value
            rows.append(
                {
                    "seed": seed,
                    "target": name,
                    "n_target_voxels": int(target_voxels.sum()),
                    "n_shared_voxels": int((target_voxels & mask).sum()),
                }
            )
    return pd.DataFrame(rows)


def seed_fc_table(
    seed_signal: pd.Series,
    parcel_ts: pd.DataFrame,
    targets_overlap: pd.DataFrame,
    targets_exclusive: pd.DataFrame,
    atlas_name: str,
) -> pd.DataFrame:
    parts = [
        (atlas_name, parcel_ts),
        (TARGET_SET_EXCLUSIVE, targets_exclusive),
        (TARGET_SET_OVERLAP, targets_overlap),
    ]
    table = pd.concat(
        [
            pd.DataFrame({"target_set": name, "z": seed_to_targets_fc(seed_signal, ts)})
            for name, ts in parts
        ]
    )
    table.index.name = "target"
    return table


def run(config: dict, subject: str | None, n_parcels: int | None = None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])
    cleaned_dir = outputs_dir / "cleaned"
    timeseries_dir = outputs_dir / "timeseries"
    seed_ts_dir = outputs_dir / "seed_timeseries"
    seed_fc_dir = outputs_dir / "seed_fc"
    seed_ts_dir.mkdir(parents=True, exist_ok=True)
    seed_fc_dir.mkdir(parents=True, exist_ok=True)

    subjects = []
    for sub_dir in find_subjects(fmriprep_dir, subject):
        bold_path = cleaned_dir / make_filename(
            sub=sub_dir.name, desc="cleaned", suffix="bold", ext="nii.gz"
        )
        if bold_path.exists():
            subjects.append((sub_dir.name, bold_path))
        else:
            print(f"[WARN] {bold_path} not found — skipping {sub_dir.name}")
    if not subjects:
        sys.exit("no cleaned BOLD found — run 11_scrub_and_bandpass.py first")

    reference_img = nib.load(subjects[0][1])
    grid = build_grid_regions(
        reference_img.slicer[..., 0], n_parcels or config["parcellation"]["n_parcels_primary"]
    )
    atlas, target_names = grid["atlas"], grid["target_names"]
    for seed, parcels in grid["cortical_seeds"].items():
        print(f"{seed}: {len(parcels)} parcels — {', '.join(p.split('_', 2)[2] for p in parcels)}")

    overlap = overlap_table(grid["targets"], target_names, grid["seed_masks"])
    overlap.to_csv(
        seed_fc_dir / make_filename(task=None, atlas=atlas.name, desc="h3overlap", suffix="voxels"),
        sep="\t",
        index=False,
    )
    print(overlap[overlap["n_shared_voxels"] > 0].to_string(index=False))

    exclusive_targets = {
        seed: exclude_seed_voxels(grid["targets"], mask)
        for seed, mask in grid["seed_masks"].items()
    }

    for sub_id, bold_path in subjects:
        bold_img = nib.load(bold_path)
        if bold_img.shape[:3] != reference_img.shape[:3] or not np.allclose(
            bold_img.affine, reference_img.affine
        ):
            raise ValueError(f"{sub_id}: BOLD grid differs from {subjects[0][0]}")
        parcel_ts_path = timeseries_dir / make_filename(
            sub=sub_id, atlas=atlas.name, suffix="timeseries"
        )
        if not parcel_ts_path.exists():
            print(f"[WARN] {parcel_ts_path} not found — skipping {sub_id}")
            continue

        bold = bold_img.get_fdata(dtype=np.float32)
        parcel_ts = pd.read_csv(parcel_ts_path, sep="\t")
        subcortical_ts = region_mean_timeseries(bold, grid["subcortical"], list(SUBCORTICAL_SEEDS))
        targets_ts = region_mean_timeseries(bold, grid["targets"], target_names)
        seeds_ts = pd.concat(
            [
                pd.DataFrame(
                    {s: mean_parcel_signal(parcel_ts, p) for s, p in grid["cortical_seeds"].items()}
                ),
                subcortical_ts,
            ],
            axis=1,
        )
        seeds_ts.to_csv(
            seed_ts_dir
            / make_filename(sub=sub_id, atlas=atlas.name, desc="seeds", suffix="timeseries"),
            sep="\t",
            index=False,
        )
        targets_ts.to_csv(
            seed_ts_dir
            / make_filename(sub=sub_id, atlas=atlas.name, desc="h3targets", suffix="timeseries"),
            sep="\t",
            index=False,
        )

        for seed in seeds_ts.columns:
            seed_fc = seed_fc_table(
                seeds_ts[seed],
                parcel_ts,
                targets_ts.drop(columns=[seed], errors="ignore"),
                region_mean_timeseries(bold, exclusive_targets[seed], target_names),
                atlas.name,
            )
            seed_fc.to_csv(
                seed_fc_dir
                / make_filename(
                    sub=sub_id, seed=seed, atlas=atlas.name, metric="pearson", suffix="seedfc"
                ),
                sep="\t",
            )
        print(f"{sub_id}: {seeds_ts.shape[1]} seeds, {targets_ts.shape[1]} H3 targets")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--subject", metavar="sub-XX", help="Process a single subject only")
    parser.add_argument(
        "--n-parcels", type=int, help="Schaefer parcel count (default: primary from config)"
    )
    args = parser.parse_args()

    run(load_config(), args.subject, args.n_parcels)


if __name__ == "__main__":
    main()
