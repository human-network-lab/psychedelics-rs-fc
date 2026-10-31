---
project: "psychedelics-fc"
type: preregistration-amendment
updated: 2026-06-24
osf_original: "https://doi.org/10.17605/OSF.IO/CQUJR"
export_as: docx
---

# Preregistration Amendment: Resting-state functional connectivity in naturalistic psychedelic users

> **Note (2026-10-31).** This is the working version of the amendment, written on
> the day of registration. The registered text is the OSF form, mirrored verbatim
> in [`osf_28mjc_registered.md`](osf_28mjc_registered.md); where the two differ,
> the registered text applies (iterative FD tightening, `docs/decisions/011`;
> one-tailed H4a/b, `docs/decisions/005`; influential-observation check,
> `docs/decisions/015`). The text below is unchanged.

**Karolina Finc, Iga Adamska-Stolarczyk, Paweł Orłowski, Aleksandra Domagalik-Pittner, & Michał Bola**

*Registered: 2026-06-24*
*Amendment to original preregistration: Orłowski et al. (2024), [OSF/CQUJR](https://doi.org/10.17605/OSF.IO/CQUJR)*

---

## Status declaration

**The resting-state fMRI data described in this amendment have not been analysed at the time of registration.** fMRIPrep preprocessing has been applied to the full dataset, but no functional connectivity matrices, seed-based maps, or group comparisons have been computed. This amendment is timestamped on OSF prior to any analysis.

---

## 1. Relationship to the original preregistration

The original preregistration (Orłowski et al., 2024, [OSF/CQUJR](https://doi.org/10.17605/OSF.IO/CQUJR)) was submitted for the full Orłowski et al. (2025) study and included a brief plan for resting-state functional connectivity (rs-FC) analysis. Specifically, it specified:

- Seed-based FC analysis using ROIs from the default mode network (DMN), salience network (SN), and central executive network (CEN)
- Seeds: bilateral amygdala, dACC, DLPFC, mPFC, PCC
- Between-group comparisons (psychedelic users vs. non-users)
- Brain–behaviour correlations within the user group

The original registration did not specify: parcellation schemes, exact operationalisation of network-level hypotheses, motion QC procedures, multiple-comparison correction strategy, Bayesian null reporting, or the thalamo-cortical analyses added here.

**This amendment:**

1. Fully operationalises the original CQUJR hypotheses (H1–H3), preserving their confirmatory status unchanged
2. Adds one new confirmatory hypothesis (H4: subcortical structures — caudate, putamen, and thalamus), motivated by Girn et al. (2026), a mega-analysis published after the original CQUJR submission
3. Designates the transmodal–unimodal analysis (E5) as exploratory, because Girn et al. (2026) was not available at the time of CQUJR
4. Adds Bayesian null reporting and equivalence testing (TOST) to all confirmatory hypotheses

Everything labelled H1–H4 is treated as confirmatory. Everything labelled E1–E6 is treated as exploratory and hypothesis-generating.



---

## 2. Study description

### 2.1 Dataset

Resting-state fMRI data from Orłowski et al. (2025, *Human Brain Mapping*, https://doi.org/10.1002/hbm.70522). Acquisition: Jagiellonian University Centre for Brain Research, 3T Siemens Magnetom Prisma (64-channel head coil), T2*-weighted 2D multiband EPI (42 slices, 3 × 3 × 3 mm isotropic, TR = 1200 ms, TE = 27 ms, flip angle 75°, multiband factor 2, GRAPPA × 2), reverse phase-encode field maps. Resting-state scan: 10 minutes, 500 volumes. Structural: MPRAGE (0.9 mm isotropic). Preprocessing: fMRIPrep 24.0.1.

### 2.2 Sample

- **Psychedelic users:** N = 33 (15M/18F, mean age 29.0 ± 5.2 years, median 18 lifetime experiences, inclusion criteria: ≥ 10 lifetime psychedelic experiences and ≥ 30 days abstinence from any psychedelic at time of scanning)
- **Non-users:** N = 34 (16M/18F, mean age 29.5 ± 7.6 years)
- Groups matched on age, sex, education, place of residence, alcohol use, cannabis use, and meditation experience

### 2.3 Primary substances used (users group)

Psilocybin and LSD (majority); smaller numbers reporting mescaline, DMT/ayahuasca, 5-MeO-DMT. Primary analysis treats users as a single group. Exploratory stratification by primary substance if subgroup N ≥ 10.

---

## 3. Confirmatory hypotheses

All confirmatory hypotheses are tested **two-tailed**, except H4a and H4b, which are **one-tailed** (directional prediction of increased coupling in users). For each test, we report Cohen's d, 95% CI, Bayes factor (BF₀₁/BF₁₀, JZS prior, robustness range r ∈ {0.3, 0.5, √2/2, 1.0}), and TOST equivalence test (SESOI d = 0.5). No hierarchical gatekeeping is applied: every hypothesis is independently tested regardless of the outcome of any other.

### H1 — Within-DMN functional connectivity (CQUJR-preregistered)

Within-network FC of the default mode network differs between groups.

- **H1a:** Mean within-DN_A FC on the 17-network Schaefer–Yeo parcellation (200 parcels)
- **H1b:** Fisher-z connectivity between mPFC and PCC seeds, both defined as mean signal across DN_A parcels in the corresponding cortical region (Schaefer 200, 17-network)
- FDR correction across {H1a, H1b}

*Interpretation:* Acute psychedelic studies report mPFC–PCC desynchronisation, but Girn et al. (2026) found this is not among the most reliable mega-analytic effects. No directional prediction is made; two-tailed.

### H2 — DMN-anchored between-network FC (CQUJR-preregistered)

Between-network FC along two DMN-anchored axes differs between groups.

- **H2a:** Mean FC between DMN and CON (control network), Yeo 7-network Schaefer labels
- **H2b:** Mean FC between DMN and SN (salience/ventral attention), Yeo 7-network Schaefer labels
- FDR correction across {H2a, H2b}

*Note:* The CQUJR-preregistered "CEN" maps onto CON in the Yeo 7-network Schaefer parcellation; H2a and H2b therefore cover all CQUJR-preregistered between-network pairs.

### H3 — Seed-based FC of emotional-processing regions (CQUJR-preregistered)

Seed-based FC of the five CQUJR-preregistered seeds differs between groups.

Seeds: bilateral amygdala (single combined left+right mask), dACC, DLPFC, mPFC, PCC (all from Harvard–Oxford atlas or corresponding Schaefer subnetworks as specified in §4).

- **H3 primary (ROI-level, confirmatory):** For each seed, extract mean Fisher-z connectivity to CQUJR-preregistered target regions (Harvard–Oxford atlas: ACC, frontal medial cortex, frontal pole, MFG, bilateral amygdala, fusiform gyrus, parahippocampal gyrus). Group comparison per seed. FDR correction across the five seeds.
- **H3 supplementary (whole-brain, descriptive only):** Seed-to-voxel maps with group contrast via FSL randomise (5,000 permutations, TFCE). Not used for confirmatory inference given N = 67 power constraints.

### H4 — Subcortical seed-based FC: caudate, putamen, and thalamus (NEW — this amendment)

FC of three subcortical structures — caudate, putamen, and thalamus — differs between groups.

*Motivation:* Girn et al. (2026) reported prominent increases in FC between subcortical structures and sensorimotor networks under acute psychedelics. Putamen and caudate effects were robust **without** global signal regression (GSR); thalamic effects (ventral and dorsal nuclei) emerged primarily **with** GSR. Because we do not apply GSR (see §4.1), H4a and H4b are tested as confirmatory with a one-tailed, directional prediction (increased coupling in users); H4c is treated as a null-replication test, since the GSR-conditional nature of Girn's thalamic finding makes a positive trait-level effect unlikely under our pipeline.

- **H4a (caudate):** Mean seed-to-parcel FC from bilateral caudate to SMN_B parcels (Schaefer 200, 17-network). Prediction: increased coupling in users (one-tailed), consistent with Girn et al. (2026, no-GSR pipeline).
- **H4b (putamen):** Mean seed-to-parcel FC from bilateral putamen to SMN_B parcels (Schaefer 200, 17-network). Prediction: increased coupling in users (one-tailed), consistent with Girn et al. (2026, no-GSR pipeline).
- **H4c (thalamus):** Mean seed-to-parcel FC from bilateral whole-thalamus to SMN_B parcels (Schaefer 200, 17-network). Primary quantity of interest: BF₀₁ (null prediction). No directional prediction.
- FDR correction across {H4a, H4b, H4c}.

*Seed definition:* Bilateral caudate, putamen, and whole-thalamus from the Harvard–Oxford subcortical atlas (50% probability threshold), consistent with the amygdala seed used in H3. Nucleus-level thalamic specificity is addressed in exploratory analysis E6.

#### Error control across all confirmatory hypotheses

FDR correction is applied internally within each hypothesis family ({H1a–H1b}, {H2a–H2b}, {H3 seeds}, {H4a–H4c}). No correction is applied across H1–H4 — these are conceptually distinct families targeting different networks and structures (Rothman, 1990; Rubin, 2021).

#### Statistical test decision rule

ANCOVA with covariates (age, sex, mean FD) is the primary test for all confirmatory hypotheses. A permutation test (10,000 permutations) is reported as a sensitivity analysis alongside ANCOVA for all confirmatory tests.

#### Interpretation thresholds

| Result | Interpretation |
|---|---|
| p < α (FDR-corrected), same direction as acute literature | Trait-level persistence of acute signature |
| p < α (FDR-corrected), opposite direction | Trait-level difference inconsistent with acute prediction; compensatory mechanisms considered |
| BF₀₁ > 10 | Strong evidence against trait-level effect of the tested magnitude |
| BF₀₁ > 3 | Moderate evidence against trait-level effect |
| BF₀₁ < 3 | Inconclusive |
| TOST significant (both one-sided tests, α = 0.05) | Effect smaller than SESOI (d = 0.5) |

---

## 4. Methods

### 4.1 Preprocessing (beyond fMRIPrep)

Confound regression: 24 head motion parameters (6 rigid-body + temporal derivatives + quadratic terms) and anatomical CompCor (top 5 WM + top 5 CSF components). Bandpass filtering (0.008–0.1 Hz) applied simultaneously with confound regression. Volumes with FD > 0.5 mm and the subsequent volume are flagged; a nuisance spike regressor (one per flagged volume) is added to the confound regression model (Power et al., 2014). Participants with > 30 % flagged volumes are excluded. Global signal regression not applied (psychedelics may alter global BOLD signal via 5-HT2A mechanisms).

**Motion QC (before any FC analysis):**
1. QC–FC criterion: Spearman correlation between each participant's mean FC and mean FD. If significant, tighten FD threshold.
2. Between-group motion check: Welch's t-test comparing mean FD across groups. If significant, iteratively exclude highest-motion participants from the higher-motion group until groups are matched; motion-matched sample is primary.
3. Distance-dependence: Pearson correlation between the QC-FC vector and inter-parcel Euclidean distance reported alongside QC-FC (Parkes et al., 2018). Mean number of flagged volumes per group reported as a measure of tDOF-loss.

### 4.2 Parcellation and seeds

Primary: Schaefer 200 parcels with 17-network Yeo labels. 7-network labels derived by collapsing for H2. Robustness: Schaefer 400 + Power 264 ROIs (seed-based analyses only).

Seeds:
- mPFC, PCC (H1b, H3): Schaefer DN_A parcels in the corresponding cortical region
- Bilateral amygdala (H3): Harvard–Oxford subcortical atlas, single combined left+right mask
- dACC (H3): Schaefer salience/ventral attention parcels
- DLPFC (H3): Schaefer CON parcels
- Bilateral caudate (H4a): Harvard–Oxford subcortical atlas (50% probability threshold)
- Bilateral putamen (H4b): Harvard–Oxford subcortical atlas (50% probability threshold)
- Bilateral whole-thalamus (H4c): Harvard–Oxford subcortical atlas (50% probability threshold)
- Thalamic nuclei (E6, exploratory): ventral and dorsal thalamic nuclei from the Saranathan et al. (2021) MRI-based thalamic nuclei atlas in MNI space (Zenodo: 10.5281/zenodo.5499504)

### 4.3 FC computation

200 × 200 Pearson correlation matrix per participant, Fisher-z transformed. For seed analyses: seed-to-parcel Fisher-z vectors (calculated in Nilearn). For H3 supplementary whole-brain: seed-to-voxel maps (6 mm FWHM smoothing).

### 4.4 Group comparisons

See §3 statistical test decision rule. Sensitivity model adds meditation hours as an additional covariate. Cohen's d, 95% CI, BF (JZS prior, r ∈ {0.3, 0.5, √2/2, 1.0}), TOST (SESOI d = 0.5) reported for all confirmatory tests. H3 whole-brain: FSL randomise, 5,000 permutations, TFCE.

### 4.5 Exploratory analyses (not preregistered — for full details see analysis plan)

- E1: Graph-theoretic measures (modularity, global efficiency, mean FC, participation coefficient)
- E2: Participation coefficient of DMN nodes
- E3: Brain–behaviour associations within users (N = 33). Pre-specified FC inputs: within-DN_A FC (H1a), DMN–CON FC (H2a), DMN–SN FC (H2b), caudate–SMN_B FC (H4a), putamen–SMN_B FC (H4b), thalamus–SMN_B FC (H4c).
- E4: Brain–behaviour associations across full sample (N = 67). Same FC inputs as E3.
- E5: Transmodal–unimodal between-network FC (DN_A–VIS_B, DN_A–SMN_B, FPN_A–SMN_B; Girn et al., 2026)
- E6: Thalamic nuclei specificity. Seed-to-parcel FC from ventral and dorsal thalamic nuclei to SMN_B parcels, using the Saranathan et al. (2021) MRI-based thalamic nuclei atlas (Zenodo: 10.5281/zenodo.5499504). Motivated by Girn et al. (2026) reporting nucleus-specific effects (vTHA, dTHA), and by the heterogeneity of whole-thalamus signal averaging.

### 4.6 Software

Python ≥3.10. Main packages: nilearn, numpy, scipy, FSL randomise ≥6.0, bctpy, statsmodels, pingouin. Full reproducible environment specification (requirements.txt or conda environment.yml) provided with analysis code on GitHub.

---

## 5. Power

N = 67 is fixed. With two-tailed α = 0.05, power is approximately 56 % for d = 0.5 and 86 % for d = 0.7; the minimum effect detectable at 80 % power is d ≈ 0.70. Trait-level effects are expected to be smaller than acute effects (Girn et al., 2026 acute posteriors d ≈ 0.1–0.3) and likely below this threshold. Bayesian null reporting (BF₀₁) and equivalence testing (TOST, SESOI d = 0.5) are therefore pre-specified for all confirmatory tests so that null and inconclusive outcomes are interpretable.

---

## 6. Deviations from original CQUJR preregistration

| Item | CQUJR (original) | This amendment |
|---|---|---|
| Network-level hypotheses | Brief (DMN, SN, CEN seeds) | Fully operationalised as H1–H2 |
| Seed-based hypotheses | Five seeds listed, targets listed | Operationalised as H3 (ROI-level primary + whole-brain supplementary) |
| Subcortical hypotheses | Not included | H4 added (caudate, putamen, thalamus) |
| Parcellation | Not specified | Schaefer 200, 17-network Yeo labels |
| Multiple comparison correction | Not specified | Per-family FDR; no across-family correction |
| Testing direction | Not specified | All two-tailed |
| Null reporting | Not specified | BF (JZS, r robustness range) + TOST (SESOI d = 0.5) |
| Transmodal–unimodal analysis | Not included (Girn 2026 published after CQUJR) | E5 — exploratory |
| Motion QC | Not specified | QC–FC criterion + between-group motion matching |
| GSR | Not specified | Not applied (psychedelic global signal rationale) |

---

## 7. References

Girn, M., Bzdok, D., et al. (BOLD Psychedelic Consortium). (2026). An international mega-analysis of psychedelic drug effects on brain circuit function. *Nature Medicine*, *32*. https://doi.org/10.1038/s41591-026-04287-9

Orłowski, P., Domagalik, A., & Bola, M. (2024). The relation between naturalistic use of psychedelics and perception of emotional stimuli: An fMRI study [Preregistration]. OSF. https://doi.org/10.17605/OSF.IO/CQUJR

Orłowski, P., Domagalik, A., & Bola, M. (2025). Investigating emotional reactivity in experienced users of psychedelics: A cross-sectional fMRI study. *Human Brain Mapping*, *46*, e70522.

Parkes, L., Fulcher, B., Yücel, M., & Fornito, A. (2018). An evaluation of the efficacy, reliability, and sensitivity of motion correction strategies for resting-state functional MRI. *NeuroImage*, *171*, 415–436. https://doi.org/10.1016/j.neuroimage.2017.12.073

Rothman, K. J. (1990). No adjustments are needed for multiple comparisons. *Epidemiology*, *1*(1), 43–46.

Rubin, M. (2021). When to adjust alpha during multiple testing. *Synthese*, *199*, 10969–11000.

Saranathan, M., Iglehart, C., Monti, M., Tourdias, T., & Rutt, B. (2021). In vivo high-resolution structural MRI-based atlas of human thalamic nuclei. *Scientific Data*, *8*, 275. https://doi.org/10.1038/s41597-021-01062-y

Schaefer, A., et al. (2018). Local-global parcellation of the human cerebral cortex from intrinsic functional connectivity MRI. *Cerebral Cortex*, *28*, 3095–3114.

Wójcik, M., Orłowski, P., Adamczyk, S., Lenartowicz, P., Hobot, J., Wierzchoń, M., & Bola, M. (2026). When the psychedelic state's over: limited evidence for persistent neurophysiological changes in naturalistic psychedelic users. *bioRxiv*. https://doi.org/10.64898/2026.03.30.711922
