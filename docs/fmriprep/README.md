# Preprocessing with fMRIPrep

The pipeline starts from fMRIPrep derivatives produced by the data
collectors. This note records how that run was configured and what the
derivatives say about each participant. Sources: the full fMRIPrep output
shared by the data collectors (2026-11-07), and the reduced copy the analysis
reads (`dataset_description.json` and the JSON sidecars of all 67
participants).

## Configuration

- fMRIPrep 24.0.1 in a Singularity container (nipype 1.8.6, TemplateFlow
  24.2.0), run separately for each participant with the same options.
  `fmriprep_sub-13.toml` is the configuration file of one participant; those
  of sub-60 and sub-61 differ from it only in the participant label, the run
  identifier, the random seeds and the free memory at start.
- Anatomical processing with FreeSurfer `recon-all`; T1w skull stripping
  forced with the OASIS30ANTs template.
- Output spaces T1w and MNI152NLin2009cAsym at the native resolution of the
  BOLD run; the analysis uses the MNI outputs.
- Slice-timing correction to the middle of the TR (`slice_time_ref = 0.5`);
  BOLD-to-T1w registration with FreeSurfer `bbregister`, 6 degrees of
  freedom.
- Susceptibility distortion correction from fieldmaps where available;
  fieldmap-less correction was not used (`use_syn_sdc = false`).

## Per participant

- Repetition time 1.2 s; slice-timing correction applied in all 67 runs
  (`SliceTimingCorrected: true`, `StartTime` 0.561–0.562 s).
- 65 of 67 resting-state runs list a fieldmap transform among their sources
  (estimator `auto00002`, or `auto00001` for sub-34 and sub-62).
- sub-60 and sub-61 (both users, both in the primary cohort) were not
  corrected for susceptibility distortion: their fMRIPrep summaries
  (`sub-60_task-rest_desc-summary_bold.html`,
  `sub-61_task-rest_desc-summary_bold.html`) report "Susceptibility
  distortion correction: None". The full output holds fieldmaps for the task
  runs of sub-60 and none for sub-61. The summary of sub-60 also gives a
  posterior-to-anterior phase-encoding direction for the resting-state run,
  where sub-61 has anterior-to-posterior.

## Kept here

The local copy was reduced to the files the analysis reads, with
`scripts/00_setup/00_trim_fmriprep_output.py`: per participant the
preprocessed resting-state run, its brain mask and its confounds table, each
with its sidecar. Anatomical outputs, logs and the HTML reports were removed.
`docs/input_manifest.tsv` records the checksums of the files that remain.
