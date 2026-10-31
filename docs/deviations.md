# Deviations from and additions to the preregistration

The preregistration is the registered OSF form (osf.io/28mjc), mirrored in
`preregistration/osf_28mjc_registered.md`. Everything not listed here is run
as registered. This list is the basis of the deviations table in the
manuscript.

## Deviations

| # | Registered | Done | Why | Decision |
|---|---|---|---|---|
| 1 | QC-FC criterion: tighten FD iteratively until mean FC–mean FD correlation is non-significant | Tightened once, 0.5 → 0.3 mm (N=64); stopped there | Criterion unchanged by further tightening (ρ 0.33 at 0.3 mm, 0.32 at 0.2 mm with N=57; 0.15 mm would leave N=34); decided after the confirmatory analyses at 0.3 mm had been run | 011 |
| 2 | H3 whole-brain maps with FSL randomise (5,000 permutations, TFCE) | nilearn `non_parametric_inference`, same permutations and TFCE | Python pipeline; descriptive analysis | 012 |
| 3 | H3: amygdala listed as seed and as target | Amygdala seed tested against the other six targets; seed voxels removed from overlapping targets | Seed–target identity (r = 1) and shared voxels; recorded before the H3 results | 010 |

## Operationalisation (registered text leaves it open)

| Point | Choice | Decision |
|---|---|---|
| Seed parcels for mPFC, PCC, dACC, DLPFC; 7-network labels for H2 | Schaefer parcel sets; Schaefer 7-network atlas labels (collapsed 17-network names as sensitivity) | 013 |
| E1 "thresholded" graph | Weighted positive edges (threshold at 0); 10 % density as sensitivity; Louvain consensus partition | 014 |
| E3–E4 behaviour ("full list in the analysis plan") | Lifetime psychedelic use, PIQ AMP and GAP (users), lifetime meditation hours; partial correlations add age, sex, mean FD | 014 |
| E5 | Mean of the three Girn pairs, the pairs, a broad transmodal × unimodal set with and without DAN | 014 |
| Meditation covariate | `Meditation_index` of Orłowski et al. (2025) = lifetime meditation hours, untransformed | 014 |
| E6 ventral / dorsal thalamus (Saranathan atlas) | vTHA = VA, VLa, VLP, VPL; dTHA = AV, MD, Pul | 014 |

## Additional analyses (not registered, labelled as such)

| Analysis | Decision |
|---|---|
| Decision 009 cohort (N=62; mean FD ≥ 0.2 or peak FD ≥ 5 mm excluded), at FD 0.5 and 0.3 mm | 009, 011 |
| First pass at FD 0.5 mm, N=67 | 011 |
| H4a/b two-tailed alongside the one-tailed tests | 005 |
| H3 with overlapping target voxels included | 010 |
| H3 per-target effect sizes (descriptive, notebook 05) | — |
| E6 with the Tian S3 thalamic parcellation, as in Girn et al. (2026) | 014 |

## Registered, not yet run

| Analysis | Waiting for |
|---|---|
| Stratification of users by primary substance (if subgroup N ≥ 10) | Primary substance per participant: not in the available data (Orłowski et al., OSF 46gmu) |
