# Resting-state functional connectivity in naturalistic psychedelic users

Registered on OSF: https://osf.io/28mjc (OSF Preregistration, registered 2026-06-24; 1 approved version(s)).

Verbatim export of the registered responses by `scripts/00_setup/02_export_osf_registration.py`. This file, not `preregistration_amendment.md`, is the preregistration.

## Overview

**Research questions or hypotheses**

Confirmatory hypotheses (H1–H4):

H1 — Within-DMN FC: Mean within-default mode network functional connectivity (H1a: whole DN_A network; H1b: mPFC–PCC seed pair) differs between psychedelic users and non-users. (Two-tailed; FDR across H1a–H1b.)

H2 — DMN between-network FC: Mean FC between the DMN and the control network (H2a) and between the DMN and the salience/ventral attention network (H2b) differs between groups. (Two-tailed; FDR across H2a–H2b.)

H3 — Seed-based FC of emotional-processing regions: Seed-to-ROI functional connectivity of five seeds (bilateral amygdala, dACC, DLPFC, mPFC, PCC) to preregistered target regions differs between groups. (FDR across five seeds.)

H4 — Subcortical–sensorimotor FC: FC between subcortical seeds and sensorimotor cortex (SMN_B parcels) differs between groups. H4a (caudate) and H4b (putamen): directional prediction of increased coupling in users, consistent with Girn et al. (2026, no-GSR pipeline). H4c (thalamus): null-replication test; primary quantity of interest is BF₀₁. (FDR across H4a–H4c.)

Exploratory (E1–E6, not confirmatory): Graph-theoretic network measures; DMN participation coefficient; brain–behaviour associations within users (E3) and across the full sample (E4); transmodal–unimodal between-network FC (E5); thalamic nuclei specificity using the Saranathan et al. (2021) atlas (E6).

**Foreknowledge of data or evidence**

Authors have observed the data, but have not performed the proposed analyses. At least some of the data that will be used for this analysis plan has been accessed and observed by the authors. The authors have sufficiently observed relevant evidence to influence their analysis decisions or conclusions. However, the authors have not yet performed any of the proposed analyses in this plan and will not do so until after this plan is registered.

**Explanation of foreknowledge and managing unintended influences**

fMRIPrep 24.0.1 preprocessing has been applied to the full dataset, which means that motion parameters (framewise displacement traces) and preprocessing QC outputs (e.g., carpet plots) have been visible to the authors. However, no functional connectivity matrices, seed-based maps, or between-group comparisons have been computed or inspected.

To reduce the risk of unintended influences on analysis decisions:

1. All FC analysis decisions are specified prior to unblinding. The confirmatory hypotheses (H1–H4), parcellation scheme, seed definitions, covariates, FDR correction strategy, and Bayesian reporting parameters are fully specified here before any FC metric is extracted.

2. Statistical test is prespecified. ANCOVA with covariates (age, sex, mean FD) is the primary test for all confirmatory hypotheses; a permutation test (10,000 permutations) is reported as a sensitivity analysis in parallel, so no post-hoc test selection is possible.

3. Motion QC thresholds are prespecified and decision-contingent. The FD > 0.5 mm flagging threshold and the > 30% flagged-volumes exclusion rule are fixed. If between-group motion differs significantly, the protocol for iterative exclusion to achieve motion-matching is specified here, not post-hoc.

4. This amendment is timestamped on OSF before any FC analysis is run, providing an independent record that the analysis plan precedes the results.

## Research Design

**Study type**

Non-randomized study: Does not include random assignment of subjects to treatments or conditions. This usually includes correlational studies, observational studies, surveys, natural experiments, real-world evidence studies, regression discontinuity designs, and descriptive studies.

**Intention for causal interpretation**

Indirect inference on causal relationship(s): This study is intended to examine a potential causal relationship, but is not designed to isolate the specific causal effect. This work may inform causal inference indirectly or advance insight toward future estimation of a causal relationship.

**Blinding of experimental treatments**

No blinding is involved.

**Additional blinding during research or analysis**

No formal blinding procedures are employed. Group membership (psychedelic user vs. non-user) is known to the analysts. To minimise unintended analytic influences, all analysis decisions (hypotheses, parcellation, seed definitions, covariates, correction strategy, and reporting metrics) are fully prespecified in this registration prior to any functional connectivity analysis being performed.

**Study design**

Cross-sectional, two-group between-subjects design. Psychedelic users (N = 33) and non-users (N = 34) were scanned once at rest (10 min, 500 volumes). Groups were matched on age, sex, education, place of residence, alcohol use, cannabis use, and meditation experience. No within-subject manipulation or counterbalancing. The primary dependent variables are functional connectivity metrics derived from resting-state fMRI (200 × 200 Pearson correlation matrix, Fisher-z transformed; seed-to-parcel vectors for H3–H4). Group is the between-subjects factor in all confirmatory tests; age, sex, and mean framewise displacement are covariates in ANCOVA.

**344-42**

_(no response)_

**Randomization**

_(no response)_

## Sampling

**Data collection procedures**

Data collection is complete. Resting-state fMRI data are drawn from the existing dataset of Orłowski et al. (2025, Human Brain Mapping, https://doi.org/10.1002/hbm.70522).

Participants were recruited in Kraków, Poland via online advertisements and word of mouth. Inclusion criteria for the psychedelic user group: ≥ 10 lifetime psychedelic experiences and ≥ 30 days abstinence from any psychedelic at time of scanning. Non-users had no lifetime psychedelic experience. Groups were matched on age, sex, education, place of residence, alcohol use, cannabis use, and meditation experience. General exclusion criteria included standard MRI contraindications and current psychiatric diagnosis.

Final sample: psychedelic users N = 33 (15M/18F, mean age 29.0 ± 5.2 years, median 18 lifetime experiences); non-users N = 34 (16M/18F, mean age 29.5 ± 7.6 years).

Primary substances reported by users: psilocybin and LSD (majority); smaller numbers reporting mescaline, DMT/ayahuasca, 5-MeO-DMT.

Acquisition: Jagiellonian University Centre for Brain Research, 3T Siemens Magnetom Prisma (64-channel head coil), T2*-weighted 2D multiband EPI (TR = 1200 ms, TE = 27 ms, 3 × 3 × 3 mm isotropic, multiband factor 2, GRAPPA × 2), reverse phase-encode field maps. Structural: MPRAGE (0.9 mm isotropic). Preprocessing: fMRIPrep 24.0.1.

**Data collection procedures - File upload**

_(no response)_

**Sample size**

N = 67 total: psychedelic users N = 33, non-users N = 34. Sample size is fixed — data collection is complete and no additional participants will be recruited. The two groups are approximately balanced. All analyses are between-subjects with no nesting.

**Sample size rationale**

N = 67 is fixed by the existing dataset (Orłowski et al., 2025). With two-tailed α = 0.05, power is approximately 56% for d = 0.5 and 86% for d = 0.7; the minimum effect detectable at 80% power is d ≈ 0.70. Trait-level FC effects are expected to be smaller than acute psychedelic effects (Girn et al., 2026 report acute posteriors d ≈ 0.1–0.3) and likely below this threshold. Bayesian null reporting (BF₀₁, JZS prior) and equivalence testing (TOST, SESOI d = 0.5) are therefore pre-specified for all confirmatory tests so that null and inconclusive outcomes remain interpretable despite limited power.

**Starting and stopping rules**

Not applicable. Data collection is complete and the full dataset is used.

## Variables

**Manipulated variables**

None. This is an observational cross-sectional study with no experimental manipulation.

**344-60**

_(no response)_

**Measured variables**

Primary outcome variables (confirmatory):

- H1a: Mean within-DN_A FC (Schaefer 200, 17-network)
- H1b: mPFC–PCC Fisher-z connectivity
- H2a: Mean DMN–CON FC; H2b: Mean DMN–SN FC
- H3: Mean seed-to-ROI Fisher-z FC for five seeds (bilateral amygdala, dACC, DLPFC, mPFC, PCC)
- H4a: Mean caudate–SMN_B FC; H4b: Mean putamen–SMN_B FC; H4c: Mean thalamus–SMN_B FC

Exploratory outcome variables:

- Graph-theoretic measures: modularity, global efficiency, mean FC, participation coefficient (E1–E2)
- Brain–behaviour associations: within users (E3) and across full sample (E4)
- Transmodal–unimodal FC: DN_A–VIS_B, DN_A–SMN_B, FPN_A–SMN_B (E5)
- Thalamic nuclei FC: ventral and dorsal thalamic nuclei to SMN_B (E6)

Covariates (all confirmatory tests):

- Age (continuous)
- Sex (binary)
- Mean framewise displacement (continuous; motion proxy)
- Sensitivity model adds meditation hours

Group variable:

- Psychedelic user vs. non-user (binary between-subjects factor)

Behavioural variables (E3–E4):
- Psychedelic experience measures (e.g., lifetime number of experiences, primary substance); full list specified in the analysis plan

Exclusion variables:

- Mean framewise displacement (participant excluded if > 30% of volumes flagged at FD > 0.5 mm)
- Between-group motion difference (if significant: iterative exclusion of highest-motion participants from higher-motion group)

**Measured variables - File upload**

_(no response)_

**Indices**

Functional connectivity matrices: Pearson correlation computed between the mean BOLD time series of each parcel pair (Schaefer 200 atlas), Fisher-z transformed (z = arctanh(r)). This yields one 200 × 200 symmetric matrix per participant.

Network-level FC indices (H1–H2): Mean of all Fisher-z values within a network (H1a: DN_A parcels) or between two networks (H2a: DMN × CON parcel pairs; H2b: DMN × SN parcel pairs), extracted from the participant-level matrix.

Seed-to-parcel FC vectors (H3–H4): Mean BOLD time series extracted from each seed mask (Harvard–Oxford subcortical atlas or Schaefer subnetwork parcels), correlated with each target parcel time series, Fisher-z transformed. The primary dependent variable per seed is the mean Fisher-z value across the prespecified target parcels.

Denoising pipeline: Confound regression includes 24 head motion parameters (6 rigid-body parameters + temporal derivatives + quadratic terms), anatomical CompCor components (top 5 WM + top 5 CSF), and nuisance spike regressors for flagged volumes (see Motion scrubbing below). Bandpass filtering (0.008–0.1 Hz) is applied simultaneously with confound regression in a single GLM step. No global signal regression is applied.

Motion scrubbing: Framewise displacement (FD) computed from fMRIPrep outputs. Volumes with FD > 0.5 mm and the subsequent volume are flagged; a nuisance spike regressor (one per flagged volume) is added to the confound regression model (Power et al., 2014). Participants with > 30% flagged volumes are excluded.

Graph-theoretic indices (E1–E2): Modularity (Louvain), global efficiency, mean FC, and participation coefficient computed from the thresholded Fisher-z matrix using the Brain Connectivity Toolbox (bctpy).

**Indices - File upload**

_(no response)_

## Analysis Plan

**Statistical models**

Primary model (all confirmatory hypotheses H1–H4):
ANCOVA with group (psychedelic user vs. non-user) as the between-subjects factor and age, sex, and mean framewise displacement as covariates. The dependent variable is the FC index specified per hypothesis (see Measured Variables). Effect size: Cohen's d with 95% CI. Sensitivity model adds meditation hours as an additional covariate.

Permutation sensitivity: A permutation test (10,000 permutations of group labels) is reported alongside ANCOVA for all confirmatory tests.

Multiple comparison correction: FDR (Benjamini–Hochberg) applied within each hypothesis family separately: {H1a, H1b}, {H2a, H2b}, {H3 seeds × 5}, {H4a, H4b, H4c}. No correction is applied across families H1–H4.

Bayesian analysis (all confirmatory tests): Bayes factor BF₀₁ computed under JZS prior with robustness range r ∈ {0.3, 0.5, √2/2, 1.0}. BF₀₁ > 10: strong evidence for null; BF₀₁ > 3: moderate evidence for null; BF₀₁ < 3: inconclusive.

Equivalence testing (all confirmatory tests): TOST with SESOI d = 0.5, α = 0.05. Significant TOST indicates the effect is smaller than the smallest effect of interest.

H4a–H4b (directional): One-tailed test for increased coupling in users, consistent with Girn et al. (2026) no-GSR pipeline. H4c (thalamus): two-tailed; primary quantity of interest is BF₀₁.

H3 supplementary whole-brain: Seed-to-voxel maps (6 mm FWHM smoothing) submitted to FSL randomise (5,000 permutations, TFCE correction). Descriptive only; not used for confirmatory inference.

Motion QC (prerequisite checks before any FC analysis):

1. QC–FC: Spearman correlation between each participant's mean FC and mean FD. If significant, FD threshold is tightened iteratively until QC–FC is non-significant.
2. Between-group motion: Welch's t-test on mean FD. If significant, highest-motion participants from the higher-motion group are excluded iteratively until groups are matched; motion-matched sample is primary.
3. Distance-dependence: Pearson correlation between the QC–FC vector and inter-parcel Euclidean distance reported alongside QC–FC (Parkes et al., 2018). Mean number of flagged volumes per group reported as a measure of tDOF-loss.

Exploratory analyses (E1–E6): Not subject to confirmatory inference. E3–E4 brain–behaviour associations: Spearman correlations between prespecified FC inputs (H1a, H2a, H2b, H4a, H4b, H4c) and behavioural variables, FDR-corrected within each analysis. E6 thalamic nuclei: same ANCOVA framework as H4, applied to ventral and dorsal thalamic nucleus seeds separately.

**Statistical models - File upload**

_(no response)_

**Transformations**

Pearson correlation coefficients are Fisher-z transformed (z = arctanh(r)) prior to all group comparisons. This is the only data transformation applied to the primary outcome variables.

Categorical variables: group (psychedelic user vs. non-user) is coded as a binary variable (0/1). Sex is coded as a binary variable (0/1). No other categorical variables are included in the primary models.

Continuous covariates (age, mean FD, meditation hours) are entered untransformed. No centering or standardisation is applied.

**Inference criteria**

Significance threshold: α = 0.05 (FDR-corrected within each hypothesis family) for all confirmatory tests. All tests are two-tailed except H4a and H4b (one-tailed, directional prediction of increased coupling in users).

Multiple comparison correction: Benjamini–Hochberg FDR applied within each family: {H1a, H1b}, {H2a, H2b}, {H3 seeds × 5}, {H4a, H4b, H4c}. No correction across families H1–H4, which target conceptually distinct networks and structures (Rothman, 1990; Rubin, 2021).

Interpretation framework per confirmatory test: A FDR-corrected p < 0.05 in the same direction as the acute psychedelic literature is interpreted as trait-level persistence of the acute signature; a significant result in the opposite direction is interpreted as a compensatory or rebound effect. For Bayes factors: BF₀₁ > 10 indicates strong evidence against a trait-level effect; BF₀₁ > 3 indicates moderate evidence against; BF₀₁ < 3 is inconclusive. A significant TOST result (both one-sided tests at α = 0.05) indicates the effect is smaller than the SESOI (d = 0.5).

Reported for all confirmatory tests: Cohen's d, 95% CI, FDR-corrected p, BF₀₁/BF₁₀ (JZS prior, robustness range r ∈ {0.3, 0.5, √2/2, 1.0}), and TOST result.

Exploratory analyses: No confirmatory inference; results reported descriptively with uncorrected and FDR-corrected p-values where applicable.

**Data inclusion and exclusion**

Participant-level exclusion:

- Participants with more than 30% of volumes flagged after motion QC (FD > 0.5 mm plus the subsequent volume) are excluded from all analyses.
- If a significant between-group difference in mean FD is detected (Welch's t-test, p < 0.05), the highest-motion participants from the higher-motion group are excluded iteratively until groups are motion-matched; this motion-matched sample is the primary sample.

Volume-level motion handling:

- Volumes with FD > 0.5 mm and the subsequent volume are flagged; a nuisance spike regressor (one per flagged volume) is added to the confound regression model (Power et al., 2014).

QC–FC checks (before any FC analysis):

- QC–FC criterion: Spearman correlation between each participant's mean FC and mean FD. If significant, FD threshold is tightened iteratively until the association is non-significant.
- Distance-dependence: Pearson correlation between the QC–FC vector and inter-parcel Euclidean distance reported alongside QC–FC (Parkes et al., 2018).
- Mean number of flagged volumes per group reported as a measure of tDOF-loss.

Outliers:

- No automatic outlier exclusion based on FC values. Influential observations will be identified by inspection of standardised residuals from ANCOVA (|z| > 3.5); if present, analyses will be rerun without those participants and reported as a sensitivity check.

Subgroup analyses:

- Exploratory stratification by primary substance will be performed only if subgroup N ≥ 10.

**Missing data**

All participants with complete resting-state fMRI data and no motion-based exclusion are included. No imputation of missing data will be performed. Participants excluded due to motion criteria (see Data inclusion and exclusion) are removed listwise. If a participant is missing covariate data (age, sex, mean FD), they are excluded from the relevant ANCOVA; this will be reported if it occurs.

**Other planned analysis**

Sensitivity analysis: All confirmatory models (H1–H4) will be rerun with meditation hours added as an additional covariate. Results reported alongside primary models.

Parcellation robustness: All seed-based analyses (H3–H4) will be rerun using Schaefer 400 parcels and Power 264 ROIs. Concordance with primary Schaefer 200 results reported descriptively.

Exploratory analyses (E1–E6):

E1: Graph-theoretic measures (modularity, global efficiency, mean FC, participation coefficient) compared between groups.
E2: Participation coefficient of DMN nodes compared between groups.
E3: Brain–behaviour associations within users (N = 33); FC inputs: H1a, H2a, H2b, H4a, H4b, H4c.
E4: Brain–behaviour associations across full sample (N = 67); same FC inputs as E3.
E5: Transmodal–unimodal between-network FC (DN_A–VIS_B, DN_A–SMN_B, FPN_A–SMN_B; Girn et al., 2026).
E6: Thalamic nuclei specificity — seed-to-parcel FC from ventral and dorsal thalamic nuclei to SMN_B parcels using the Saranathan et al. (2021) atlas.

All exploratory analyses are hypothesis-generating only and will be reported as such.

## Other

**Context and additional information**

This preregistration is an amendment to an existing registration (Orłowski et al., 2024, OSF: https://doi.org/10.17605/OSF.IO/CQUJR). The original preregistration was submitted for the full Orłowski et al. (2025) study and included a brief plan for resting-state FC analysis. The present amendment fully operationalises those hypotheses and adds one new confirmatory hypothesis (H4) motivated by Girn et al. (2026), a mega-analysis published after the original submission. This amendment is timestamped on OSF prior to any functional connectivity analysis being performed.

The decision not to apply global signal regression reflects the possibility that psychedelic exposure may alter global BOLD signal amplitude via 5-HT2A mechanisms, which would make GSR a biologically meaningful manipulation rather than a noise removal step (Parkes et al., 2018).

The analysis will be conducted by members of the research team at the Nicolaus Copernicus University in Toruń, Poland. Analysis code will be version-controlled and deposited on GitHub alongside the manuscript. Full pipeline details, including the reproducible environment specification, will be made available at the time of publication.

