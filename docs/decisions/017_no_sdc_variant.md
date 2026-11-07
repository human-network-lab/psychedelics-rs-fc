# 017 — Sensitivity variant without the two runs lacking distortion correction

**Date:** 2026-11-07, after the confirmatory results. Not registered;
reported as an added sensitivity analysis.

## Context

The full fMRIPrep output shared by the data collectors (2026-11-07) shows
that the resting-state runs of sub-60 and sub-61 were not corrected for
susceptibility distortion: their fMRIPrep summaries report "Susceptibility
distortion correction: None" (`docs/fmriprep/`). sub-60 has fieldmaps only
for its task runs, sub-61 none; fieldmap-less correction was not used. Both
are users and both are in the primary cohort (N = 64).

## Decision

1. The Methods state that these two runs were not corrected.
2. A sensitivity variant repeats the confirmatory tests without them:
   `config/variants/nosdc.yaml` (N = 62, 30 users and 32 non-users), with
   the denoising and connectivity of the primary run, run with
   `make sensitivity-nosdc`. It is reported with the other variants
   (Supplementary sensitivity table and forest plot).

## Result

Effect sizes were unchanged: H3 amygdala d = 0.58 → 0.57, mPFC 0.68 → 0.68,
PCC 0.58 → 0.55. The mPFC passed FDR correction (p_FDR = 0.046); the
amygdala and PCC fell just above it (p_FDR = 0.056), the same pattern as the
other N = 62 variants (decision 009, p_FDR = 0.054–0.058). The conclusions
for H1, H2 and H4 did not change (putamen TOST p 0.043 → 0.051).
