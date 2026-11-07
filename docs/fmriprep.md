# Preprocessing with fMRIPrep

The pipeline starts from fMRIPrep derivatives produced by the data
collectors. This note records what the derivatives themselves say about that
run (`dataset_description.json` and the JSON sidecars of all 67
participants), and what is still to be added.

## Recorded in the derivatives

- fMRIPrep 24.0.1 (`GeneratedBy` in `dataset_description.json`), run on the
  raw BIDS dataset of the original study.
- Output space MNI152NLin2009cAsym; the resting-state run is resampled in a
  single step from its source transforms.
- Repetition time 1.2 s; slice-timing correction applied for all 67
  participants (`SliceTimingCorrected: true`, `StartTime` 0.561–0.562 s).
- Every preprocessed run lists its source transforms: head-motion
  correction, BOLD-to-T1w coregistration and T1w-to-MNI normalisation.
- Susceptibility distortion correction: 65 of 67 runs list a fieldmap
  transform (estimator `auto00002`, or `auto00001` for sub-34 and sub-62).
  The runs of sub-60 and sub-61 list none, so their sources show no
  fieldmap-based correction; both are in the primary cohort.

## Kept here

The local copy was reduced to the files the analysis reads, with
`scripts/00_setup/00_trim_fmriprep_output.py`: per participant the
preprocessed resting-state run, its brain mask and its confounds table, each
with its sidecar. Anatomical outputs, logs and the HTML reports were removed.
`docs/input_manifest.tsv` records the checksums of the files that remain.

## To be added

The command line and full configuration of the run (`fmriprep.toml` in the
log folder of the original output) and the citation boilerplate fMRIPrep
writes (`logs/CITATION.md`). Both are with the data collectors and will be
added to this folder.
