# Deviations from and additions to the preregistration

The preregistration is the registered OSF form (osf.io/28mjc), mirrored in
`preregistration/osf_28mjc_registered.md`. Everything not listed here is run
as registered. This list is the basis of the deviations table in the
manuscript.

## Deviations

| # | Registered | Done | Why | Decision |
|---|---|---|---|---|
| 1 | QC-FC criterion: tighten FD iteratively until mean FC–mean FD correlation is non-significant | Tightened once, 0.5 → 0.3 mm (N=64), for both the spike regressors and the > 30 % rule; stopped there | Criterion unchanged by further tightening (ρ 0.33 at 0.3 mm, 0.32 at 0.2 mm with N=57; 0.15 mm would leave N=34); decided after the confirmatory analyses at 0.3 mm had been run | 011 |
| 2 | H3 whole-brain maps with FSL randomise (5,000 permutations, TFCE) | nilearn `non_parametric_inference`, same permutations and TFCE | Python pipeline; descriptive analysis | 012 |
| 3 | H3: amygdala listed as seed and as target | Amygdala seed tested against the other six targets; seed voxels removed from overlapping targets | Seed–target identity (r = 1) and shared voxels; recorded before the H3 results | 010 |
| 4 | Exploratory stratification of users by primary substance (if subgroup N ≥ 10); primary substance also listed among the psychedelic-experience measures | Not run | Primary substance was not collected: the survey asked about classic psychedelics (LSD, psilocybin, DMT, changa, mescaline, ayahuasca) as one category, and there are no recruitment notes on it (data collectors, 2026-11-01) | — |

## Operationalisation (registered text leaves it open)

| Point | Choice | Decision |
|---|---|---|
| Seed parcels for mPFC, PCC, dACC, DLPFC; 7-network labels for H2 | Schaefer parcel sets; Schaefer 7-network atlas labels (collapsed 17-network names as sensitivity) | 013 |
| E1 "thresholded" graph | Weighted positive edges (threshold at 0); 10 % density as sensitivity; Louvain consensus partition | 014 |
| E3–E4 behaviour ("full list in the analysis plan") | Lifetime psychedelic use, PIQ AMP and GAP (users), lifetime meditation hours; partial correlations add age, sex, mean FD | 014 |
| E5 | Mean of the three Girn pairs, the pairs, a broad transmodal × unimodal set with and without DAN | 014 |
| Meditation covariate | `Meditation_index` of Orłowski et al. (2026) = lifetime meditation hours, untransformed | 014 |
| E6 ventral / dorsal thalamus (Saranathan atlas) | vTHA = VA, VLa, VLP, VPL; dTHA = AV, MD, Pul | 014 |
| Band-pass 0.008–0.1 Hz "in a single GLM step" | High-pass: fMRIPrep cosine regressors (128 s cutoff, ≈ 0.008 Hz) in the confound matrix; low-pass: Butterworth 0.1 Hz in nilearn `clean_img`, which filters data and confounds and then regresses once | — |
| Cohen's d, Bayes factor, TOST | Computed on the unadjusted group difference; the ANCOVA and the permutation test are covariate-adjusted | 006 |
| Permutation test | Group labels shuffled with covariates fixed (Draper–Stoneman), 10,000 permutations, seed 42 | 006 |
| H4a/b Bayes factor | One-sided JZS BF (half-Cauchy prior on δ > 0), matching the one-tailed test; two-sided BF reported alongside | 005 |
| H1b seeds | mPFC and PCC signals = mean of their DN_A parcel time series, each parcel weighted equally | 013 |
| E1 "mean FC" | Mean node strength of the weighted positive graph (negative edges set to 0) | 014 |
| E3–E4 sample | N = 32 users (E3) and N = 64 (E4) instead of the registered 33 and 67, following the primary cohort | 011 |

## Additional analyses (not registered, labelled as such)

| Analysis | Decision |
|---|---|
| Decision 009 cohort (N=62; mean FD ≥ 0.2 or peak FD ≥ 5 mm excluded), at FD 0.5 and 0.3 mm | 009, 011 |
| First pass at FD 0.5 mm, N=67 | 011 |
| H4a/b two-tailed alongside the one-tailed tests | 005 |
| H3 with overlapping target voxels included | 010 |
| H3 per-target effect sizes (descriptive, notebook 05) | — |
| E6 with the Tian S3 thalamic parcellation, as in Girn et al. (2026) | 014 |
| E3–E4 with the analysis plan's FC inputs that the registered list omits (H1b, the five H3 seeds, the E5 mean), own FDR family; in the full sample with meditation hours only (lifetime use is 0 for every non-user) | 016 |
| PERS-S positive and negative reactivity: Table 1, and correlations with the five H3 seeds within users and in the full sample, own FDR family | 016 |
| Primary cohort without sub-60 and sub-61, whose resting-state runs had no susceptibility distortion correction (N = 62) | 017 |
| Confirmatory tests with the registered atlases in the template space of the data (MNI152NLin2009cAsym, TemplateFlow), after an overlap check whose rule was fixed in advance | 019 |
| Confirmatory tests with one regressor for each initial volume that fMRIPrep marks as non-steady-state (eight volumes in seven participants), which the registered confound model omits | 020 |
| Effective temporal degrees of freedom per participant (descriptive QC; manuscript Table 1, notebook 02 Table 2b) | — |

Code, not analysis: on 2026-11-16 the scripts in `scripts/40_confirmatory/`
changed shape only (shared cohort loader, readers and writers, the registered
covariates, families and tails in one module); every output file they write
is byte-identical before and after (decision 018).
