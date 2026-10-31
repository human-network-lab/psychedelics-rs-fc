# 012 — H3 seed-to-voxel maps: nilearn permutation with TFCE instead of FSL randomise

**Date:** 2026-10-29 (implementation, before the maps were computed);
recorded here 2026-10-30.

## Decision

The supplementary, descriptive H3 maps (§3 H3, §4.3–4.4) are computed with
nilearn `non_parametric_inference` (permuted OLS with TFCE), 5,000
permutations, seed 42, two-sided, same design as the ROI-level H3 (group +
age + sex + mean FD), instead of FSL randomise.

## Status: deviation from the registered preregistration (software)

§4.4 and §4.6 name FSL randomise ≥ 6.0. FSL is not installed in the
analysis environment; nilearn implements the same inference (permutation
of a GLM with threshold-free cluster enhancement, family-wise error from
the maximum statistic) inside the existing Python environment. The number
of permutations, TFCE and the descriptive status are as preregistered.
Reported in Methods as a change of software.

## Implementation details not specified by the preregistration

- Smoothing: 6 mm FWHM (§4.3) is applied to the subject-level Fisher-z
  maps at the group stage, not to the BOLD before correlation. One clause
  in Methods.
- Mask: intersection of the subjects' fMRIPrep brain masks (58,503 voxels
  at 3 mm in the primary analysis, N=64; 58,517 at N=62). It includes white matter; three of the five peaks lie
  there. A grey-matter mask is the natural refinement if the maps go into
  a figure.

`scripts/40_confirmatory/44_h3_wholebrain.py`, `seeds.seed_to_voxel_fc`;
results in `docs/analysis_log.md` 2026-10-29.
