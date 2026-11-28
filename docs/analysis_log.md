# Analysis log

One entry per result that feeds into the paper (per CLAUDE.md). Newest first.

**Script numbers.** On 2026-10-31 the scripts were renumbered so that numbers
follow the run order and folders carry the stage number. Entries dated
before then use the old numbers:

| Old | New |
|---|---|
| `setup/01_make_participants_tsv` | `00_setup/01_make_participants_tsv` |
| `preprocessing/trim_fmriprep_output` | `00_setup/00_trim_fmriprep_output` |
| `preprocessing/10`, `11` | `10_preprocessing/10`, `11` (unchanged) |
| `preprocessing/12_plot_denoising_diagnostics` | `30_qc/35_plot_denoising_diagnostics` |
| `fc/30`, `31`, `32` (parcel timeseries, FC matrix, seed timeseries) | `20_fc/20`, `21`, `22` |
| `qc/20`, `21`, `22` (motion summary, QC-FC, motion matching) | `30_qc/30`, `31`, `32` |
| `qc/23`, `24`, `25` (QC-FC plots, motion-match plots, carpet viewer) | `30_qc/36`, `37`, `38` |
| `confirmatory/40–44`, `exploratory/50–55` | `40_confirmatory/40–44`, `50_exploratory/50–55` (unchanged) |

**Cohorts and folders.** Entries dated before 2026-10-30 describe the N=62
cohort of decision 009 (or the N=67 first pass). Since decision 011
(2026-10-30) the primary analysis is the registered motion path, FD 0.3 mm,
N=64, and those earlier runs are sensitivity analyses. In the older entries
`outputs/` means today's `outputs_fd05/`, and the local configs
`config_fd03.yaml`, `config_n67.yaml`, `config_prereg.yaml`, `config_fd02.yaml`
are today's `config/variants/*.yaml` (table of variants in README). Open
points stated in older entries (which cohort is primary, Power 264, FSL for
the whole-brain maps, `scrub_before/after`, stub scripts) were closed by the
entries of 2026-10-29 to 2026-10-31.

**Where the reported results are.** Primary H1–H4: 2026-10-30 (PRIMARY);
robustness atlases and H3 seed-to-voxel maps: 2026-10-30; FD 0.2 motion path:
2026-10-30; E1–E5: 2026-10-31; E6, meditation covariate, influential check:
2026-10-31; effective degrees of freedom: 2026-11-01; E3–E4 plan inputs and
PERS-S: 2026-11-05; variant without distortion correction and the rerun from
scratch: 2026-11-07; manuscript numbers and the deposit: 2026-11-07 and
2026-11-08; per-target H3 effects and largest residuals as outputs:
2026-11-16; atlases in the template space of the data: 2026-11-17;
non-steady-state volumes and the matching variables: 2026-11-21.

---

## 2026-11-21 — Non-steady-state volumes (decision 020) and matching variables

fMRIPrep marks eight initial volumes as non-steady-state in seven
participants of the primary cohort (sub-12 two; sub-13, 26, 29, 39, 47, 62
one each). The registered confound model omits them, and
`build_confound_regressors` dropped nilearn's sample mask, so they stayed in
the primary analysis. Variant `config/variants/nonsteady.yaml`
(`outputs_nonsteady/`, N = 64, denoising and FC recomputed, 49 min):

| Test | d primary → variant | p_FDR primary → variant | TOST p primary → variant |
|---|---|---|---|
| H1a within-DN_A | 0.40 → 0.40 | 0.163 → 0.156 | 0.341 → 0.346 |
| H2a DMN–CON | 0.34 → 0.34 | 0.322 → 0.342 | 0.268 → 0.256 |
| H3 amygdala | 0.58 → 0.59 | 0.045 → 0.040 | 0.625 → 0.642 |
| H3 dACC | −0.03 → −0.04 | 0.768 → 0.719 | 0.031 → 0.036 |
| H3 mPFC | 0.68 → 0.69 | 0.043 → 0.040 | 0.763 → 0.772 |
| H3 PCC | 0.58 → 0.59 | 0.045 → 0.040 | 0.623 → 0.635 |
| H4b putamen–SMN_B | −0.06 → −0.07 | 0.977 → 0.938 | 0.043 → 0.047 |
| H4c thalamus–SMN_B | −0.02 → −0.03 | 0.977 → 0.938 | 0.029 → 0.032 |

Largest change in d over all tests 0.017; no FDR or equivalence outcome
changed. In the article: Methods (sensitivity variants), Results, Tables
S9–S11, Fig. S7, Table S1.

Matching variables of the original study (education, residence, AUDIT-C,
CUDIT-R, lifetime stimulants, empathogens, dissociatives) in the primary
cohort, `60_sample_characteristics.py` → `outputs/reporting/sample_characteristics.tsv`:
no group difference, smallest p = 0.106 (AUDIT-C). SI Table S3.

---

## 2026-11-17 — Atlases in the template space of the data (decision 019)

Question from Iga Adamska-Stolarczyk (17 Nov): the Schaefer and Harvard–Oxford
atlases come from nilearn in MNI152NLin6Asym, the data are in
MNI152NLin2009cAsym. The rule was committed first (`938fc3a`), then the
overlap was measured without group data (script 39, `outputs/qc/atlas_space_overlap.tsv`),
then the outcome was committed (`1992c17`), and only then the variant was run.

Overlap on the BOLD grid, 19 confirmatory units: containment 0.83 (SN, dACC)
to 0.97 (thalamus), Dice 0.73 (MFG) to 0.92 (thalamus); every unit above its
one-voxel shift reference (0.57–0.82). Amygdala 0.92 (reference 0.69). The
primary analysis stays; the 2009cAsym version is a sensitivity variant.

Variant (`config/variants/tpl2009c.yaml`, `outputs_tpl2009c/`, N = 64, the
primary denoising linked, FC recomputed with the TemplateFlow atlases):

| Test | d primary → 2009c | p_FDR primary → 2009c | BF₀₁ primary → 2009c | TOST p primary → 2009c |
|---|---|---|---|---|
| H1a within-DN_A | 0.40 → 0.44 | 0.163 → 0.118 | 1.36 → 1.08 | 0.341 → 0.402 |
| H1b mPFC–PCC | 0.30 → 0.31 | 0.163 → 0.159 | 2.10 → 2.01 | 0.218 → 0.230 |
| H2a DMN–CON | 0.34 → 0.36 | 0.322 → 0.279 | 1.76 → 1.63 | 0.268 → 0.289 |
| H2b DMN–SN | 0.16 → 0.16 | 0.620 → 0.643 | 3.26 → 3.31 | 0.092 → 0.087 |
| H3 amygdala | 0.58 → 0.59 | 0.045 → 0.041 | 0.42 → 0.40 | 0.625 → 0.633 |
| H3 dACC | −0.03 → −0.11 | 0.768 → 0.537 | 3.90 → 3.62 | 0.031 → 0.061 |
| H3 DLPFC | 0.39 → 0.36 | 0.164 → 0.198 | 1.41 → 1.64 | 0.330 → 0.288 |
| H3 mPFC | 0.68 → 0.69 | 0.043 → 0.033 | 0.19 → 0.18 | 0.763 → 0.770 |
| H3 PCC | 0.58 → 0.62 | 0.045 → 0.033 | 0.42 → 0.31 | 0.623 → 0.682 |
| H4a caudate (one-tailed) | −0.32 → −0.37 | 0.977 → 0.929 | 8.08 → 8.73 | 0.238 → 0.298 |
| H4b putamen (one-tailed) | −0.06 → −0.03 | 0.977 → 0.929 | 4.66 → 4.30 | 0.043 → 0.033 |
| H4c thalamus | −0.02 → −0.09 | 0.977 → 0.929 | 3.91 → 3.70 | 0.029 → 0.053 |

BF₀₁ at r = 0.707 (one-sided for H4a/b). **Reading:** every conclusion holds;
the three H3 effects are slightly larger and pass correction more clearly.
The dACC and thalamus equivalence tests move just above 0.05 while their Bayes
factors still favour no difference, the same borderline TOST behaviour as in
the variant without the two uncorrected runs (decision 017). In the article:
Methods (Functional connectivity), Results (Sensitivity and robustness),
Discussion (eight variants), SI Tables S8 and S9, Fig. S7.

## 2026-11-16 — Cleanup: tables, figure copies, dead code (review package E)

Code and files, not results. `reports/tables/` (13 TSV files the notebooks
wrote and nothing read) and `report.save_table` are gone; the tables are
shown in the notebooks and the article builds its own from `outputs/`. The
manuscript reads the figures from `reports/figures/` (`\graphicspath`), so
the 16 committed copies in `manuscript/figures/` are gone (`make figures` in
`manuscript/` still makes a standalone bundle, gitignored). `schematic.py`
lost the unused outline, fill and crop options of Figure 1. `manuscript/outline.md`
(a plan of 31 X with stale SI numbers) is replaced by the SI map in
`manuscript/README.md`. Local leftovers outside git were moved out of the
tree (stale `config/config_*.yaml`, the `_previous/`, logs and empty folders
of `outputs_fd05/`, `outputs_fd02/run.sh`, five empty folders).

## 2026-11-16 — Shared plumbing for the analysis scripts (decision 018)

Code, not results. The cohort, the readers and writers of the per-subject and
group tables, the registered covariates, families and tails, and the config's
statistics settings now come from the library once
(`participants.load_cohort`, `io.read_*` / `io.write_table`, `registered.py`,
`config.stats_settings`); scripts 31, 32, 37, 40–46, 50–55 and 60–64 call
them, and no script adds `src/` to `sys.path` any more. Check: the 83 TSV
files of `outputs/qc`, `outputs/confirmatory` (with robustness and
sensitivity), `outputs/exploratory` and `outputs/reporting` are byte-identical
(SHA-256) after re-running 30–32, 40–43 (primary, Schaefer 400, Power 264),
45, 46, 50–55 and 60–64; `numbers.tex`, Tables 1–2 and the SI tables
identical; 44 not re-run (imports checked). The figure of QC script 37 now
shows the cohort its title counts (before, it kept the participants over the
flagged-volume rule).

## 2026-11-16 — Per-target H3 effects and largest residuals written by the pipeline

Two values the article reported without a file in `outputs/` now have one,
with a single implementation each (`make reporting`, scripts 63 and 64):

- `outputs/reporting/h3_target_effects.tsv` (`scripts/60_reporting/63_h3_target_effects.py`):
  unadjusted Cohen's d with 95% CI per H3 seed and Harvard–Oxford target,
  `stats.cohens_d_ci`, the function of the confirmatory tests. Fig. 3b
  (`report.h3_target_effects`), notebook 05, the SI table of per-target effects
  and the Results macros read it; before, `report.py`, notebook 05 and
  `manuscript/supplement/make_tables.py` each computed it.
- `outputs/reporting/influential_residuals.tsv` (`scripts/60_reporting/64_influential_residuals.py`):
  the largest internally studentised ANCOVA residual per confirmatory outcome
  and its participant, `stats.studentised_residuals` (the quantity behind
  `influential_subjects` of script 46, which is unchanged). The SI table of
  influential observations and `\InfluentialMaxResidual` read it; before,
  `make_tables.py` refitted the ANCOVA with its own matrix inversion.

Check: `numbers.tex`, Tables 1–2 and every SI table are byte-identical before
and after; the 34 per-target d agree with the old pooled formula to 1e-15 and
the 12 residuals to 1e-14, same participants; `fig-00c` unchanged, `fig-05b`
(not in the article) has its columns in the order of Fig. 3b. `make deposit`
packs the two files with the rest of `outputs/reporting/`.

## 2026-11-08 — Derived-data deposit

`make deposit` (`scripts/70_deposit/70_build_deposit.py`) packs the outputs
the article rests on: 1,700 files of the primary run (64 parcel matrices,
seed matrices for three atlases, values and results of every test, H3
whole-brain group maps), 121 tables of the five variants, MANIFEST.tsv and
README.md; 89 MB, 35.5 MB as zip. Per-participant group, age and sex (7 files:
`config/participants.tsv` and `qc/motion_matched_sample.tsv` of each run) go in only with
`--with-participants`; with them, `make_numbers.py` and `make_tables.py`
run on the deposit alone gave `numbers.tex` and all 17 table bodies
identical to the committed ones. Not uploaded; what goes public is the
team's decision.

## 2026-11-07 — Numbers in the manuscript taken from the outputs

`make reporting` (part of `make all`) writes Table 1, the power analysis and
the exclusions along the FD threshold path to `outputs/reporting/`. In
`manuscript/`, `make si-tables` now also writes Tables 1 and 2, and
`make numbers` writes `numbers.tex`, 178 macros for the results the text
quotes; `make_numbers.py` stops when a statement in words no longer matches
the outputs, and `check_numbers.py` (also in CI) finds any decimal typed by
hand outside a list of design constants.

The PDF text is unchanged except one value. Smallest d detectable with 80%
power (two-tailed two-sample t-test, alpha 0.05): N = 67 (33/34) 0.6949,
N = 64 (32/32) 0.7115. The text gave 0.70 and 0.71; both are now rounded up
(0.70, 0.72), because the rounded-down value has less than 80% power.
Motion rule along the path: 0, 3, 10 and 33 participants excluded at FD 0.5,
0.3, 0.2 and 0.15 mm (N = 67, 64, 57, 34).

## 2026-11-07 — Rerun from scratch: every result reproduced

Commit `57461e3` plus the exploratory order fix below, fresh outputs folder
(`outputs_rerun/`, config inheriting `config/config.yaml`):
`make all robustness wholebrain exploratory`, about 2 h. Every TSV and NIfTI
result was compared with `outputs/` (cleaned data and confounds checked
through what they produce): 2593 files, all identical (largest absolute
difference 0.0). `config/participants.tsv` was rebuilt byte-identical. The
one file without a counterpart, `qc/effective_dof.tsv`, comes from the
unmerged branch `feat/effective-dof` (PR #15). The variants that reuse the
primary denoising (fd03, nosdc; n67 on `outputs_fd05/`) were rerun through
`qc hypotheses` into new folders: 24 files each, all identical. fd05 and fd02
(own denoising) were rerun the same afternoon from `9e1dbd2`, with the steps of
`make sensitivity-fd05` and `sensitivity-fd02`, into new folders (about 1.5 h):
fd05 829 files and fd02 119 files, all identical (largest difference 0.0).
`outputs_fd05/` also holds files from when it was the primary analysis
(before 2026-10-30): Schaefer 400 and Power 264 robustness, whole-brain maps
and `_previous/`; the variant target does not write them and the manuscript
does not read them.

The `exploratory` target ran E5 (script 54) after E3 and E4 (52, 53), which
read the E5 values since decision 016; this worked only while an earlier E5
output existed. Script 54 now runs before 52.

## 2026-11-07 — Sensitivity: without the two runs lacking distortion correction (N=62)

Decision 017; `make sensitivity-nosdc` (`config/variants/nosdc.yaml`,
`outputs_nosdc/`; denoising and FC of the primary run). sub-60 and sub-61
(users) excluded: 30 users, 32 non-users.

| Test | d primary → variant | p_FDR primary → variant |
|---|---|---|
| H3 amygdala | 0.58 → 0.57 | 0.045 → 0.056 |
| H3 mPFC | 0.68 → 0.68 | 0.043 → 0.046 |
| H3 PCC | 0.58 → 0.55 | 0.045 → 0.056 |

H1, H2 and H4: same conclusions (H1a p_FDR 0.159, H2a 0.185; H4a/b
one-sided BF₀₁ 8.45 and 4.76; putamen TOST p 0.051, thalamus 0.045).

## 2026-11-05 — E3–E4 with the plan's FC inputs; PERS-S (N=64, EXPLORATORY)

Decision 016 (committed before the runs, `577b470`). Scripts 52–53; the
registered E3 and E4 files are byte-identical to the previous run.

- `e3plan` (users, N=32; h1b, five H3 seeds, e5 × lifetime use, PIQ AMP,
  PIQ GAP, meditation hours; 28 pairs): nothing passes FDR (smallest
  p_FDR 0.790; partial 0.747). The H3 seeds do not scale with lifetime
  psychedelic experiences within users (ρ 0.09 amygdala, 0.26 mPFC, 0.22
  PCC, all p > 0.15).
- `e4plan` (N=64; same inputs × lifetime meditation hours; 7 pairs, after
  the addendum to decision 016): nothing passes FDR (p_FDR 0.888). The
  first run also had lifetime use (14 pairs): mPFC ρ = 0.34 (p = 0.006,
  p_FDR = 0.056), PCC 0.33 (0.008, 0.056), amygdala 0.29 (0.022, 0.104).
  With lifetime use 0 for every non-user these restate the H3 group
  difference, and the users-only correlations show no dose–response, so
  lifetime use was dropped from this family (addendum, same day).
- `e3pers` (users, N=32; five H3 seeds × PERS-S positive and negative;
  10 pairs): nothing passes FDR; largest mPFC–positive ρ = 0.31 (p = 0.090)
  and amygdala–positive partial ρ = 0.34 (p = 0.074), p_FDR ≥ 0.43.
- `e4pers` (N=64; 10 pairs): nothing passes FDR (p_FDR ≥ 0.93).
- Table 1 (notebook 01): PERS-S positive 36.0 (IQR 3.0) in users vs 35.0
  (8.0) in non-users, Mann–Whitney p = 0.167; negative 24.5 (7.2) vs 27.0
  (8.8), p = 0.148.

Outputs: `outputs/exploratory/e3_bb_users/group_desc-e3{plan,pers}_stats.tsv`,
`outputs/exploratory/e4_bb_full/group_desc-e4{plan,pers}_stats.tsv`,
`reports/tables/table-01_sample.tsv`.

## 2026-11-01 — Effective temporal degrees of freedom (N=64, DESCRIPTIVE QC)

Not registered; added after the pre-writing review (2026-10-31) next to the
registered tDOF-loss measure (flagged volumes per group, Table 1:
12.6 vs 9.7, Welch p = 0.60). `scripts/30_qc/33_effective_dof.py`:
white noise cleaned with each participant's confound matrix and the 0.1 Hz
low-pass, exactly as the BOLD data; dof = 1 / var(null Fisher z) + 3.
Output `outputs/qc/effective_dof.tsv`; notebook 02, Table 2b.

| Group | Effective tDOF, Mdn (Q1–Q3) | min |
|---|---|---|
| Non-users | 79.8 (71.6–80.8) | 20.7 |
| Users | 79.2 (74.2–80.9) | 26.7 |

Groups do not differ (Mann–Whitney p = 0.89); effective tDOF falls with
mean FD (Spearman ρ = −0.55, p = 2.3e−6). Lowest: sub-35 (20.7, 92 flagged
volumes), sub-21 (26.7, 97), sub-57 (28.1, 98); next sub-38 (48.8). Of 500
volumes, about 80 effective samples remain without any spike regressors,
because of the 0.008–0.1 Hz band. Nobody is excluded on this basis.

## 2026-11-01 — Stratification by primary substance: not possible

The data collectors (Orłowski et al.) confirmed that primary substance was
not recorded: the survey asked how often participants had taken classic
psychedelics (LSD, psilocybin, DMT, changa, mescaline, ayahuasca) as one
category, and there are no recruitment notes on it. The registered
stratification (§2.3, exploratory, "if subgroup N ≥ 10") therefore cannot be
run; it is deviation 4 in `docs/deviations.md`.

## 2026-10-31 — E6: ventral and dorsal thalamus to SMN_B (N=64, EXPLORATORY)

Script 55; decision 014. Saranathan et al. (2021) atlas as registered
(vTHA = VA, VLa, VLP, VPL; dTHA = AV, MD, Pul) and, as an added sensitivity
analysis, the Tian S3 parcellation used by Girn et al. (2026). Computed as
H4c (mean Fisher-z of the group signal with the SomMotB parcels); two-tailed;
FDR over {vTHA, dTHA} within each atlas.

| Outcome | d [95% CI] | ANCOVA p | p FDR | BF₀₁ | TOST p |
|---|---|---|---|---|---|
| vTHA–SMN_B, Saranathan | −0.18 [−0.68, 0.33] | 0.537 | 0.887 | 3.18 | 0.099 |
| dTHA–SMN_B, Saranathan | 0.03 [−0.47, 0.53] | 0.887 | 0.887 | 3.89 | 0.033 |
| vTHA–SMN_B, Tian S3 | −0.10 [−0.60, 0.40] | 0.747 | 0.969 | 3.66 | 0.057 |
| dTHA–SMN_B, Tian S3 | 0.01 [−0.49, 0.51] | 0.969 | 0.969 | 3.91 | 0.027 |

**Reading.** No group difference for either nucleus group in either atlas;
moderate evidence against a difference throughout (BF₀₁ 3.2–3.9), with the
dorsal groups equivalent within d = ±0.5 (TOST p < .05). The values agree
closely across atlases (r = 0.93 ventral, 0.91 dorsal) and with the
whole-thalamus H4c measure (r 0.87–0.97), so splitting the thalamus does not
reveal a nucleus-specific effect hidden in H4c.

Outputs: `outputs/exploratory/e6_thalamic_nuclei/`; notebook 11.

---

## 2026-10-31 — Registered influential-observation check (N=64); registered text mirrored

**Influential observations** (OSF 28mjc: standardised ANCOVA residuals
|z| > 3.5, rerun without them as a sensitivity check; script 46). None for any
of the 12 confirmatory outcomes; largest |z| per outcome: H1a 2.32, H1b 2.70,
H2a 2.79, H2b 3.25 (`sub-21`), amygdala 2.74, dACC 2.43, DLPFC 2.55, mPFC 2.48,
PCC 2.22, H4a 2.76, H4b 2.82, H4c 2.59. No rerun needed; results equal the
primary analysis. Outputs: `outputs/confirmatory/sensitivity_influential/`.

**Registered text.** The OSF form is now mirrored verbatim in
`preregistration/osf_28mjc_registered.md` (script `00_setup/02`); the
repository's `preregistration_amendment.md` is the working version of the same
day and differs in wording and in three points (decision 015). All deviations
and additions: `docs/deviations.md`.

---

## 2026-10-31 — H1–H4 sensitivity model: meditation hours as a covariate (N=64)

Registered sensitivity model (§3, §4.4): every confirmatory family re-tested
with lifetime meditation hours added to age, sex and mean FD (script 45;
`Meditation_index` of Orłowski et al., 2026, which is lifetime meditation in
hours, decision 014; median 10 h in the cohort, untransformed). Same
outcomes, tails and FDR families as the primary analysis.

| Test | ANCOVA p (primary → + meditation) | p FDR (primary → + meditation) |
|---|---|---|
| H1a within-DN_A | 0.084 → 0.064 | 0.163 → 0.090 |
| H1b mPFC–PCC | 0.163 → 0.090 | 0.163 → 0.090 |
| H2a DMN–CON | 0.161 → 0.145 | 0.322 → 0.291 |
| H2b DMN–SN | 0.620 → 0.567 | 0.620 → 0.567 |
| H3 amygdala | 0.027 → 0.027 | **0.045 → 0.045** |
| H3 dACC | 0.768 → 0.749 | 0.768 → 0.749 |
| H3 DLPFC | 0.131 → 0.157 | 0.164 → 0.196 |
| H3 mPFC | 0.009 → 0.007 | **0.043 → 0.033** |
| H3 PCC | 0.021 → 0.021 | **0.045 → 0.045** |
| H4a caudate (one-tailed) | 0.904 → 0.909 | 0.977 → 0.997 |
| H4b putamen (one-tailed) | 0.581 → 0.546 | 0.977 → 0.997 |
| H4c thalamus | 0.977 → 0.997 | 0.977 → 0.997 |

**Reading.** Conclusions unchanged: H3 amygdala, mPFC and PCC pass FDR,
everything else does not; group coefficients move by less than 0.02.
Outputs: `outputs/confirmatory/sensitivity_meditation/`.

**Stratification by primary substance (§2.3, exploratory, "if subgroup
N ≥ 10")** is not possible with the available data: neither the scheduling
sheet nor the OSF table records which psychedelic was the primary one
(the survey counted classic psychedelics together). It needs the original
survey data.

---

## 2026-10-31 — Exploratory analyses E1–E5 (N=64, EXPLORATORY)

Primary cohort (FD 0.3, N=64, 32/32). Operationalisation in decision 014;
scripts 50–54 (`make exploratory`). Group comparisons with the confirmatory
machinery (ANCOVA with age, sex, mean FD; permutation; d; JZS BF; TOST),
two-tailed, FDR within each family. BF₀₁ at r = 0.707. E6 was not run at
the time of this entry (atlas access, decision 014); it was run later the
same day (entry "E6").

**E1 — graph measures** (weighted positive graph; 10 % density in brackets).

| Measure | users / non-users | d [95% CI] | ANCOVA p | p FDR | BF₀₁ | TOST p |
|---|---|---|---|---|---|---|
| modularity Q | 0.288 / 0.277 | 0.23 [−0.27, 0.73] | 0.204 (0.251) | 0.817 (0.708) | 2.71 (2.74) | 0.145 |
| global efficiency | 0.310 / 0.304 | 0.17 [−0.33, 0.67] | 0.639 (0.549) | 0.852 (0.708) | 3.23 (3.06) | 0.095 |
| mean strength | 37.1 / 35.6 | 0.18 [−0.32, 0.68] | 0.617 (0.708) | 0.852 (0.708) | 3.18 (3.40) | 0.100 |
| participation | 0.879 / 0.878 | 0.08 [−0.42, 0.58] | 0.944 (0.415) | 0.944 (0.708) | 3.75 (2.83) | 0.049 |

**E2 — DMN participation coefficient.**

| Outcome | d [95% CI] | ANCOVA p | p FDR | BF₀₁ | 10 % density: d, p, p FDR |
|---|---|---|---|---|---|
| DN_A | 0.31 [−0.20, 0.81] | 0.262 | 0.348 | 2.07 | 0.38, 0.097, 0.097 |
| DefaultA/B/C | 0.27 [−0.24, 0.77] | 0.348 | 0.348 | 2.43 | 0.40, 0.090, 0.097 |

**E5 — transmodal–unimodal FC.**

| Outcome | d [95% CI] | ANCOVA p | p FDR | BF₀₁ | TOST p |
|---|---|---|---|---|---|
| mean of the three Girn pairs | 0.11 [−0.39, 0.61] | 0.769 | 0.769 | 3.58 | 0.064 |
| DN_A–VIS_B | 0.13 [−0.37, 0.63] | 0.649 | 0.649 | 3.47 | 0.074 |
| DN_A–SMN_B | 0.19 [−0.32, 0.69] | 0.520 | 0.649 | 3.10 | 0.106 |
| FPN_A–SMN_B | −0.11 [−0.61, 0.39] | 0.504 | 0.649 | 3.60 | 0.062 |
| broad transmodal × unimodal | 0.12 [−0.38, 0.62] | 0.801 | 0.979 | 3.56 | 0.066 |
| broad, DAN with unimodal | 0.07 [−0.43, 0.57] | 0.979 | 0.979 | 3.78 | 0.046 |

**E3 — brain–behaviour within users (N=32), 24 pairs.** No pair passes FDR
(lowest p FDR 0.598; partial, controlling age, sex, mean FD: 0.289). Largest
uncorrected: thalamus–SMN_B (h4c) with PIQ GAP ρ = −0.40, p = 0.025
(partial −0.41, p = 0.028) and with PIQ AMP ρ = −0.31, p = 0.081 (partial
−0.46, p = 0.012); DMN–SN (h2b) with lifetime psychedelic experiences
ρ = −0.32, p = 0.076. Lifetime experiences: |ρ| ≤ 0.32 for every FC input.
Full table: `outputs/exploratory/e3_bb_users/group_desc-e3_stats.tsv`.

**E4 — brain–behaviour, full sample (N=64), 12 pairs.** Nothing passes FDR
(all p FDR ≥ 0.85, partial ≥ 0.76); |ρ| ≤ 0.20.

**Reading.** No exploratory group difference: E5 and most E1 measures give
moderate evidence against a difference (BF₀₁ 3.1–3.8); E1 modularity and E2
DMN participation are inconclusive (BF₀₁ 2.1–2.7), with users slightly
higher on both — for modularity the opposite of the plan's expected
direction (lower modularity after acute administration). No brain–behaviour
association survives correction; the thalamus–PIQ correlations within users
are the only ones near conventional uncorrected thresholds and are
hypothesis-generating at most (24 tests, N=32).

Outputs: `outputs/exploratory/{e1_graph,e2_participation,e3_bb_users,e4_bb_full,e5_transmodal}/`.

---

## 2026-10-30 — Registered QC-FC rule continued: FD 0.2 mm (sensitivity, QC only)

**Why.** The registered form (28mjc) tightens FD "iteratively until QC–FC is
non-significant"; at FD 0.3 the criterion is still significant (entry
below). Local `config/config_fd02.yaml` (FD 0.2, `subjects.exclude: []`,
`paths.outputs: outputs_fd02/`); scripts 10, 11, 30, 31, 20, 21, 22. No
confirmatory test run. Log `outputs_fd02/run_2026-10-31_fd02_env.log` (re-run in
the project environment on 2026-10-31, identical numbers; the first run used
another Python environment and was deleted).

**Cohort.** The > 30 % rule removes 10 subjects: `sub-06`, `sub-27`,
`sub-45` (as at FD 0.3), `sub-21`, `sub-57` (decision 009 list) and
`sub-26`, `sub-35`, `sub-37`, `sub-44`, `sub-49` (32–39 % flagged; mean FD
0.12–0.16). **N=57, 28 users / 29 non-users.** Mean flagged fraction 14.4 %
(FD 0.3: 4.3 %).

| FD (mm) | N (users / non-users) | ρ (mean FC, mean FD) | p | QC-FC edges | distance r | Welch p |
|---|---|---|---|---|---|---|
| 0.5 | 67 (33 / 34) | 0.39 | 0.001 | 14.1 % | | |
| 0.3 | 64 (32 / 32) | 0.33 | 0.009 | 9.6 % | −0.035 | 0.58 |
| 0.2 | 57 (28 / 29) | 0.32 | 0.016 | 6.1 % | −0.027 | 0.70 |

**Further steps (flagged fractions only, no denoising):** FD 0.15 would
remove 33 subjects (N=34, 16 / 18), FD 0.1 would remove 61 (N=6).

**Reading.** Tightening lowers the edge-wise QC-FC but not the literal
criterion: ρ stays about 0.32 from FD 0.3 on, while the cohort shrinks
quickly. The iteration does not reach a non-significant criterion before
the sample is lost; the remaining mean FC–mean FD association is the one
expected without GSR (decision 001) and is handled by mean FD as a
covariate. PI decision 2026-10-31: primary analysis stays at FD 0.3 mm,
reported as a deviation from the registered rule (decision 011).

---

## 2026-10-30 — Registered text checked on OSF (28mjc)

The amendment is registered as [osf.io/28mjc](https://osf.io/28mjc)
(2026-06-24, no updates); README now links it. Two points where the
registered form and `preregistration/preregistration_amendment.md` differ:

- **Tails of H4a/b:** the form says one-tailed in three places; the local
  §6 row "All two-tailed" is not in the form. As run; decision 005.
- **QC-FC criterion (§4.1 item 1):** the form says the FD threshold "is
  tightened iteratively until QC–FC is non-significant"; the local text says
  only "tighten FD threshold". At FD 0.3 mm the criterion is still
  significant (ρ = 0.33, p = 0.009), so the entry below ("The preregistration
  names no further step") does not hold for the registered text. Open;
  decision 011.

No result changed.

---

## 2026-10-30 — Primary analysis (N=64, FD 0.3): robustness atlases and H3 seed-to-voxel maps

Same steps as for N=62 (entries of 2026-10-29), on the primary analysis:
`30 --n-parcels 400`, `32 --n-parcels 400`, `42/43 --n-parcels 400`,
`32 --power264`, `42/43 --power264`, `44` (5,000 permutations). Log:
`outputs/run_2026-10-30_robustness_wholebrain.log`. No file under
`outputs_fd05/` changed. The amygdala, caudate, putamen and thalamus seeds
come from Harvard–Oxford in every atlas, so their values are identical
across atlases; only the cortical seeds, targets of H4 (SMN_B) and the FDR
family change.

**Schaefer 400.**

| Test | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p | p FDR at N=62 (FD 0.5) |
|---|---|---|---|---|---|---|---|
| H3 amygdala | 0.58 [0.07, 1.09] | 0.027 | **0.045** | 0.027 | 0.42 | 0.625 | 0.068 |
| H3 dACC | −0.03 [−0.53, 0.47] | 0.775 | 0.775 | 0.770 | 3.90 | 0.032 | 0.604 |
| H3 DLPFC | 0.27 [−0.23, 0.77] | 0.305 | 0.381 | 0.309 | 2.37 | 0.183 | 0.604 |
| H3 mPFC | 0.76 [0.24, 1.27] | 0.003 | **0.017** | 0.003 | 0.09 | 0.846 | 0.029 |
| H3 PCC | 0.56 [0.06, 1.07] | 0.025 | **0.045** | 0.025 | 0.47 | 0.602 | 0.069 |
| H4 caudate (one-tailed) | −0.33 [−0.83, 0.18] | 0.911 | 0.963 | 0.912 | 8.17 | 0.246 | 0.891 |
| H4 putamen (one-tailed) | 0.01 [−0.49, 0.51] | 0.475 | 0.963 | 0.486 | 3.83 | 0.027 | 0.891 |
| H4 thalamus | 0.01 [−0.49, 0.50] | 0.963 | 0.963 | 0.962 | 3.91 | 0.026 | 0.891 |

**Power 264.**

| Test | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p | p FDR at N=62 (FD 0.5) |
|---|---|---|---|---|---|---|---|
| H3 amygdala | 0.58 [0.07, 1.09] | 0.027 | 0.112 | 0.027 | 0.42 | 0.625 | 0.136 |
| H3 dACC | −0.05 [−0.55, 0.45] | 0.744 | 0.744 | 0.739 | 3.85 | 0.039 | 0.632 |
| H3 DLPFC | 0.26 [−0.24, 0.76] | 0.338 | 0.423 | 0.344 | 2.48 | 0.170 | 0.632 |
| H3 mPFC | 0.46 [−0.04, 0.97] | 0.067 | 0.112 | 0.067 | 0.93 | 0.442 | 0.219 |
| H3 PCC | 0.49 [−0.02, 0.99] | 0.053 | 0.112 | 0.055 | 0.81 | 0.478 | 0.154 |
| H4 caudate (one-tailed) | −0.07 [−0.57, 0.43] | 0.632 | 0.685 | 0.632 | 4.79 | 0.047 | 0.642 |
| H4 putamen (one-tailed) | 0.16 [−0.34, 0.66] | 0.266 | 0.685 | 0.277 | 2.31 | 0.088 | 0.642 |
| H4 thalamus | 0.09 [−0.41, 0.59] | 0.685 | 0.685 | 0.692 | 3.71 | 0.053 | 0.642 |

**Reading.** Schaefer 400 reproduces the primary result: amygdala, mPFC
and PCC pass FDR (mPFC d = 0.76, BF₁₀ = 11), dACC and DLPFC do not, H4
null with moderate evidence against H4a and H4c. Power 264 keeps the
direction and most of the size (cortical seeds d 0.46–0.49, amygdala 0.58)
but nothing passes FDR (0.112); its cortical seeds are 5 mm spheres
(e.g. 9 spheres for mPFC instead of parcels), a noisier estimate of the
same regions. Compared with N=62, every H3 p FDR is lower at N=64, in line
with the primary-atlas results.

**H3 seed-to-voxel maps (descriptive, §3 H3).** Group mask 58,503 voxels
(intersection of the 64 brain masks).

| Seed | min FWE p (TFCE) | voxels FWE p < 0.05 | peak t | peak MNI (x, y, z) | peak location (HO, 25%) |
|---|---|---|---|---|---|
| amygdala | 0.81 | 0 | −5.35 | 42, −9, −24 | right white matter |
| dACC | 0.82 | 0 | −4.07 | −48, −33, −18 | left white matter / inferior temporal |
| DLPFC | 0.85 | 0 | −4.31 | 36, −66, 0 | right white matter |
| mPFC | 0.20 | 0 | 4.41 | −42, −60, −15 | left temporal-occipital fusiform |
| PCC | 0.53 | 0 | −4.32 | −21, 24, 15 | left white matter |

No voxel survives FWE correction, as at N=62. The mPFC peak is at the same
coordinate as at N=62 (left temporal-occipital fusiform, min FWE p 0.32 →
0.20), consistent with the per-target breakdown, where mPFC–fusiform is
the largest single difference. The other peaks lie in white matter
(decision 012: grey-matter mask if the maps go into a figure).

Outputs: `outputs/confirmatory/h{3,4}_*/robustness/{schaefer400-17networks,power264}/`,
`outputs/confirmatory/h3_seed_emotional/wholebrain/`, subject maps in
`outputs/seed_voxel/` (71 MB).

---

## 2026-10-30 — Primary analysis = preregistered motion path (decision 011)

PI decision: the primary confirmatory analysis is the preregistered path
(FD 0.3 mm after the QC-FC criterion, > 30 % rule only, N=64, 32/32; entry
below). The decision 009 cohort (N=62, FD 0.5 and FD 0.3) and the
preregistered first pass (N=67, FD 0.5) are sensitivity analyses. No number
changes; `config/config.template.yaml` now holds the primary values.

**Local folders renamed** (outside git; nothing deleted):

| Now | Content | Before |
|---|---|---|
| `outputs/` | primary: FD 0.3 denoising, timeseries, FC; QC and confirmatory at N=64 | `outputs_prereg/` + upstream from `outputs_fd03/` |
| `outputs_fd03/` | QC and confirmatory, decision 009 cohort at FD 0.3; upstream links to `outputs/` | same name, upstream moved |
| `outputs_fd05/` | FD 0.5 pipeline; QC and confirmatory at N=62, robustness, seed-to-voxel, QC plots | `outputs/` |
| `outputs_n67/` | QC and confirmatory at N=67; upstream links to `outputs_fd05/` | same name |

Entries before 2026-10-30 that name `outputs/` refer to today's
`outputs_fd05/`.

Robustness atlases and seed-to-voxel maps for the primary analysis: entry above.

---

## 2026-10-30 — H1–H4 along the preregistered motion path (FD 0.3 mm, N=64; decision 011) — PRIMARY

**Why.** §4.1 item 1: if the Spearman correlation between participants'
mean FC and mean FD is significant, the FD threshold is tightened. On the
preregistered cohort it is (N=67, ρ = 0.39, p = 0.001; entry below), so the
preregistration leads to FD 0.3 mm, where the > 30 % flagged-volume rule
removes `sub-27` (59.4 %), `sub-45` (50.6 %) and `sub-06` (35.0 %) — three
of the five subjects of decision 009, with no post-hoc criterion. `sub-21`
and `sub-57` stay (19.4 %, 19.6 %). `config/config_prereg.yaml` =
`config_fd03.yaml` with `subjects.exclude: []` and `paths.outputs:
outputs_prereg/`; denoising, timeseries and FC are those of the FD 0.3 run
(symbolic links to `outputs_fd03/`), scripts 20 → 21 → 22 → 40–43
recomputed. No file under `outputs/` or `outputs_fd03/` changed.
(Since the renaming in the entry above: `config/config.yaml`, `outputs/`.)

*Code fix in the same step:* the > 30 % rule was applied only by script 11
(no cleaned BOLD); the cohort used by scripts 21, 22 and 40–43 did not drop
these subjects. `participants.build_analysis_cohort`, `21` and `22` now
drop subjects with `excluded = True` in `motion_summary.tsv` (new test).
No earlier result changes: at FD 0.5 nobody crosses 30 %, and in the FD 0.3
run the three were already in `subjects.exclude`.

**Cohort and motion QC (N=64, 32 users / 32 non-users).** Highest flagged
fraction among included 19.6 % (`sub-57`), mean 2.2 %. Welch t(47.2) =
−0.551, p = 0.58 — no motion matching needed. QC-FC significant edges
9.58 %, QC-FC–distance r = −0.035; literal criterion ρ = 0.33, p = 0.009 —
still significant after tightening. The preregistration names no further
step; mean FD remains a covariate in every model.

| Test | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p | p FDR: N=62 / N=67 / FD 0.3 N=62 |
|---|---|---|---|---|---|---|---|
| H1a within-DN_A | 0.40 [−0.11, 0.90] | 0.084 | 0.163 | 0.084 | 1.36 | 0.341 | 0.203 / 0.532 / 0.153 |
| H1b mPFC–PCC | 0.30 [−0.20, 0.81] | 0.163 | 0.163 | 0.167 | 2.10 | 0.218 | 0.203 / 0.532 / 0.153 |
| H2a DMN–CON | 0.34 [−0.16, 0.85] | 0.161 | 0.322 | 0.160 | 1.76 | 0.268 | 0.333 / 0.231 / 0.383 |
| H2b DMN–SN | 0.16 [−0.34, 0.66] | 0.620 | 0.620 | 0.625 | 3.26 | 0.092 | 0.824 / 0.429 / 0.955 |
| H3 amygdala | 0.58 [0.07, 1.09] | 0.027 | **0.045** | 0.027 | 0.42 | 0.625 | 0.058 / 0.042 / 0.054 |
| H3 dACC | −0.03 [−0.53, 0.47] | 0.768 | 0.768 | 0.767 | 3.90 | 0.031 | 0.575 / 0.975 / 0.426 |
| H3 DLPFC | 0.39 [−0.11, 0.89] | 0.131 | 0.164 | 0.134 | 1.41 | 0.330 | 0.354 / 0.163 / 0.318 |
| H3 mPFC | 0.68 [0.17, 1.19] | 0.009 | **0.043** | 0.008 | 0.19 | 0.763 | 0.058 / 0.037 / 0.054 |
| H3 PCC | 0.58 [0.07, 1.09] | 0.021 | **0.045** | 0.021 | 0.42 | 0.623 | 0.058 / 0.042 / 0.054 |
| H4a caudate (one-tailed) | −0.32 [−0.82, 0.18] | 0.904 | 0.977 | 0.906 | 8.08 | 0.238 | 0.928 / 0.884 / 0.983 |
| H4b putamen (one-tailed) | −0.06 [−0.56, 0.44] | 0.581 | 0.977 | 0.593 | 4.66 | 0.043 | 0.928 / 0.884 / 0.983 |
| H4c thalamus | −0.02 [−0.52, 0.48] | 0.977 | 0.977 | 0.978 | 3.91 | 0.029 | 0.928 / 0.884 / 0.983 |

BF₀₁ for H4a/b is one-sided. **Sensitivity families:** H2 collapsed labels
p FDR 0.292 / 0.616; H3 overlap included: amygdala, mPFC, PCC p FDR 0.045
each, dACC and DLPFC n.s.; H4 two-tailed: p FDR 0.574 / 0.977 / 0.977.

**Reading (per §3 interpretation thresholds).** H1, H2, H4: no
FDR-significant difference, as in every other cohort. H4a/b moderate
evidence against increased coupling in users (BF₀₁ 4.7–8.1), H4c, dACC and
H2b moderate evidence against a difference (BF₀₁ 3.3–3.9). H3: amygdala,
mPFC and PCC pass FDR (users > non-users, d 0.58–0.68, permutation p
agrees); BF₁₀ = 5.3 for mPFC (moderate), 2.4 for amygdala and PCC
(inconclusive). Across the four cohort/threshold variants the H3 effect
sizes stay within d 0.51–0.68 and the uncorrected p below 0.05; only the
FDR verdict moves around the 0.05 line (0.037–0.058).

Outputs: computed in `outputs_prereg/`, now `outputs/qc/`,
`outputs/confirmatory/` (see the entry above); log
`outputs/run_2026-10-30_prereg.log`.

---

## 2026-10-30 — H1–H4 on the preregistered cohort (decision 011), N=67

**Why.** The post-hoc motion exclusions of decision 009 (N=67 → 62) are a
deviation from the preregistration, which specifies only the > 30 %
flagged-volume rule. This run gives the analysis exactly as preregistered:
`config/config_n67.yaml` (`subjects.exclude: []`, `paths.outputs:
outputs_n67/`); denoising, timeseries and FC are shared with the primary
run (symbolic links), scripts 20 → 21 → 22 → 40–43 recomputed. No file
under `outputs/` changed. Log: `outputs_n67/run_2026-10-30_n67.log`.

**Cohort and motion QC (N=67, 33 users / 34 non-users).** Nobody exceeds
30 % flagged volumes (max 26.4 %, `sub-27`). Between-group motion: Welch
t(63.0) = −0.013, p = 0.99 — groups already matched, no exclusions by the
§4.1 item 2 rule. QC-FC significant edges 14.06 %, QC-FC–distance
r = −0.127; literal criterion ρ = 0.39, p = 0.001 (same numbers as the
2026-07-15 entry).

| Test | N | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p |
|---|---|---|---|---|---|---|---|
| H1a within-DN_A | 62 | 0.34 [−0.17, 0.86] | 0.137 | 0.203 | 0.140 | 1.79 | 0.270 |
| | 67 | 0.22 [−0.27, 0.71] | 0.269 | 0.532 | 0.262 | 2.82 | 0.129 |
| H1b mPFC–PCC | 62 | 0.30 [−0.21, 0.81] | 0.203 | 0.203 | 0.205 | 2.13 | 0.219 |
| | 67 | 0.12 [−0.36, 0.61] | 0.532 | 0.532 | 0.539 | 3.57 | 0.065 |
| H2a DMN–CON | 62 | 0.32 [−0.20, 0.83] | 0.167 | 0.333 | 0.165 | 2.02 | 0.235 |
| | 67 | 0.33 [−0.16, 0.82] | 0.115 | 0.231 | 0.113 | 1.83 | 0.246 |
| H2b DMN–SN | 62 | 0.04 [−0.47, 0.55] | 0.824 | 0.824 | 0.822 | 3.82 | 0.039 |
| | 67 | 0.19 [−0.30, 0.68] | 0.429 | 0.429 | 0.436 | 3.10 | 0.103 |
| H3 amygdala | 62 | 0.54 [0.02, 1.05] | 0.027 | 0.058 | 0.028 | 0.62 | 0.555 |
| | 67 | 0.57 [0.07, 1.07] | 0.023 | **0.042** | 0.023 | 0.41 | 0.613 |
| H3 dACC | 62 | −0.15 [−0.66, 0.36] | 0.575 | 0.575 | 0.573 | 3.33 | 0.087 |
| | 67 | 0.00 [−0.49, 0.49] | 0.975 | 0.975 | 0.975 | 3.99 | 0.023 |
| H3 DLPFC | 62 | 0.26 [−0.25, 0.77] | 0.283 | 0.354 | 0.282 | 2.49 | 0.173 |
| | 67 | 0.34 [−0.15, 0.83] | 0.131 | 0.163 | 0.134 | 1.75 | 0.258 |
| H3 mPFC | 62 | 0.59 [0.07, 1.11] | 0.018 | 0.058 | 0.017 | 0.43 | 0.633 |
| | 67 | 0.65 [0.15, 1.15] | 0.007 | **0.037** | 0.007 | 0.22 | 0.726 |
| H3 PCC | 62 | 0.51 [−0.00, 1.03] | 0.035 | 0.058 | 0.033 | 0.71 | 0.520 |
| | 67 | 0.52 [0.02, 1.02] | 0.025 | **0.042** | 0.023 | 0.60 | 0.532 |
| H4a caudate (one-tailed) | 62 | −0.32 [−0.83, 0.19] | 0.861 | 0.928 | 0.863 | 7.86 | 0.239 |
| | 67 | −0.17 [−0.66, 0.32] | 0.737 | 0.884 | 0.735 | 6.19 | 0.090 |
| H4b putamen (one-tailed) | 62 | −0.04 [−0.55, 0.46] | 0.542 | 0.928 | 0.536 | 4.37 | 0.039 |
| | 67 | −0.12 [−0.61, 0.37] | 0.675 | 0.884 | 0.672 | 5.50 | 0.062 |
| H4c thalamus | 62 | −0.03 [−0.53, 0.48] | 0.928 | 0.928 | 0.928 | 3.85 | 0.034 |
| | 67 | 0.01 [−0.48, 0.50] | 0.884 | 0.884 | 0.877 | 3.99 | 0.025 |

N=62 rows repeat the 2026-10-29 entries. BF₀₁ for H4a/b is one-sided.

**Sensitivity families at N=67.** H2 collapsed labels: p FDR 0.232 /
0.389. H3 overlap included: amygdala, mPFC, PCC p FDR 0.041 each; dACC,
DLPFC n.s. H4 two-tailed: p FDR 0.884 for all three.

**Reading (per §3 interpretation thresholds).** H1, H2 and H4: same
conclusions as at N=62 — no FDR-significant difference; H4a/b moderate
evidence against increased coupling in users (BF₀₁ 5.5–6.2), H4c and dACC
moderate evidence against a difference (BF₀₁ ≈ 4.0), H1b now also BF₀₁ >
3. H3: at N=67 the amygdala, mPFC and PCC seeds pass FDR (p 0.037–0.042;
users > non-users, d 0.52–0.65, permutation p agrees). Bayes factors:
BF₁₀ = 4.5 for mPFC (moderate evidence for a difference), 2.4 and 1.7 for
amygdala and PCC (inconclusive). The effect sizes barely change between
cohorts (d 0.51–0.59 at N=62); the five added subjects mainly narrow the
intervals. Which cohort is primary in the manuscript is open
(decision 011).

Outputs: `outputs_n67/qc/`, `outputs_n67/confirmatory/`.

---

## 2026-10-30 — Sensitivity: scrubbing threshold FD 0.3 mm (decision 003), N=62

**Why.** The literal §4.1 item 1 criterion (Spearman correlation between
participants' mean FC and mean FD) is significant at N=62 (ρ = 0.27,
p = 0.036; now stored in `outputs/qc/qcfc_summary.tsv`), and its
preregistered consequence is a tighter FD threshold. The whole pipeline
(10 → 11 → 30 → 31 → 32 → 20 → 21 → 22 → 40–43) was re-run with
`config/config_fd03.yaml` — identical to `config.yaml` except
`preprocessing.fd_threshold: 0.3` and `paths.outputs: outputs_fd03/` —
selected through `PSYCHEDELICS_RS_FC_CONFIG`.

**Scrubbing at FD 0.3.** Mean flagged fraction 1.3 % → 4.3 %. Three
subjects exceed the 30 % exclusion threshold — `sub-27` (59.4 %), `sub-45`
(50.6 %), `sub-06` (35.0 %) — all already excluded by decision 009, so the
cohort is unchanged: N=62 (30 users, 32 non-users). Next highest: `sub-57`
19.6 %, `sub-21` 19.4 % (both excluded), `sub-35` 18.4 %, `sub-16` 10.0 %.

**Motion QC at FD 0.3 (N=62).** QC-FC significant edges 5.80 % (FD 0.5:
6.24 %); QC-FC–distance r = −0.040 (−0.044); literal criterion ρ = 0.26,
p = 0.040 (0.27, 0.036). Tightening the threshold barely moves the
mean-FC/mean-FD association — as expected without global signal
regression (decision 001), so the literal rule would call for ever tighter
thresholds without being satisfied. Between-group motion check identical
(mean FD does not depend on the threshold): Welch t(59.9) = 0.726,
p = 0.471.

| | FD 0.5 (primary): d, p (FDR), BF₀₁ | FD 0.3: d, p (FDR), BF₀₁ |
|---|---|---|
| H1a within-DN_A | 0.34, 0.137 (0.203), 1.79 | 0.37, 0.111 (0.153), 1.55 |
| H1b mPFC–PCC | 0.30, 0.203 (0.203), 2.13 | 0.35, 0.153 (0.153), 1.71 |
| H2a DMN–CON | 0.32, 0.167 (0.333), 2.02 | 0.30, 0.192 (0.383), 2.17 |
| H2b DMN–SN | 0.04, 0.824 (0.824), 3.82 | −0.02, 0.955 (0.955), 3.85 |
| H3 amygdala | 0.54, 0.027 (0.058), 0.62 | 0.53, 0.032 (0.054), 0.65 |
| H3 dACC | −0.15, 0.575 (0.575), 3.33 | −0.21, 0.426 (0.426), 2.90 |
| H3 DLPFC | 0.26, 0.283 (0.354), 2.49 | 0.29, 0.255 (0.318), 2.27 |
| H3 mPFC | 0.59, 0.018 (0.058), 0.43 | 0.63, 0.014 (0.054), 0.32 |
| H3 PCC | 0.51, 0.035 (0.058), 0.71 | 0.53, 0.032 (0.054), 0.63 |
| H4a caudate (one-tailed) | −0.32, 0.861 (0.928), 7.86 | −0.37, 0.901 (0.983), 8.53 |
| H4b putamen (one-tailed) | −0.04, 0.542 (0.928), 4.37 | −0.05, 0.569 (0.983), 4.43 |
| H4c thalamus | −0.03, 0.928 (0.928), 3.85 | −0.04, 0.983 (0.983), 3.82 |

(BF₀₁ at r = 0.7071; TOST p for H2b 0.033, H4b 0.041, H4c 0.037 at FD 0.3,
i.e. the same three outcomes equivalent within d = ±0.5 as at FD 0.5.)

**Reading.** Every conclusion is unchanged. H1 and H2: no difference, H2b
with moderate evidence for no difference and equivalence. H3: amygdala,
mPFC and PCC higher in users with d 0.53–0.63, FDR p = 0.054 (0.058 at
FD 0.5), Bayes factors inconclusive; dACC and DLPFC not different. H4: no
predicted increase (directional BF₀₁ 8.5 caudate, 4.4 putamen), thalamus
null supported (BF₀₁ 3.8). The sensitivity families (H2 with collapsed
17-network names, H3 with overlap included, H4 two-tailed) are in
`outputs_fd03/confirmatory/` as well. For the manuscript: one sentence in
Methods (decision 003) and this table in the supplement.

Outputs: `outputs_fd03/` (outside git; `outputs_fd03/cleaned/`, 16 GB, is
needed only to re-run 30/32 and can be deleted and regenerated with
script 11 under the FD 0.3 config). Run log:
`outputs_fd03/run_2026-10-30_fd03.log`.

---

## 2026-10-29 — H3 supplementary: seed-to-voxel group maps (descriptive), N=62

`scripts/confirmatory/44_h3_wholebrain.py`. Per subject and H3 seed
(Schaefer 200 seeds, amygdala HO): Fisher-z FC of the seed with every voxel
of the group mask (intersection of the 62 fMRIPrep brain masks, 58,517
voxels at 3 mm), maps smoothed 6 mm FWHM. Group model as for the ROI level
(users vs non-users + age, sex, mean FD), two-sided, permutation inference
with TFCE, 5,000 permutations (seed 42). The preregistration names FSL
randomise; this uses nilearn `non_parametric_inference` (permuted OLS +
TFCE), FSL not installed.

| Seed | min FWE p (TFCE) | voxels FWE p < 0.05 | peak t | peak MNI (x, y, z) | peak location (HO, 25%) |
|---|---|---|---|---|---|
| amygdala | 0.72 | 0 | 4.26 | 54, −39, −12 | right white matter |
| dACC | 0.79 | 0 | −4.26 | −48, −33, −15 | left white matter |
| DLPFC | 0.95 | 0 | −4.60 | 36, −69, 0 | right white matter |
| mPFC | 0.32 | 0 | 4.39 | −42, −60, −15 | left temporal-occipital fusiform |
| PCC | 0.68 | 0 | −4.63 | 63, −12, 27 | right postcentral gyrus |

**Reading:** no voxel survives whole-brain FWE correction for any seed
(descriptive analysis, as preregistered). Three of five peaks lie in white
matter because the fMRIPrep brain mask includes it; restricting to a
grey-matter mask would be a natural refinement if these maps go into a
figure. Maps for figures: `group_seed-*_desc-wholebrain_tstat.nii.gz`,
FWE: `..._logpfwe.nii.gz`.

Outputs: `outputs/confirmatory/h3_seed_emotional/wholebrain/`, subject maps
in `outputs/seed_voxel/` (69 MB).

---

## 2026-10-29 — Robustness of H3 and H4 to parcellation: Power 264

Preregistration §4.2, second robustness atlas. Operationalisation: Power et
al. (2011) coordinates (nilearn `fetch_coords_power_2011`), 5 mm spheres on
the BOLD grid (nearest centre wins where spheres touch); each sphere assigned
to the Schaefer 200 parcel containing its centre (236/264 inside a parcel).
Cortical seeds = mean of the spheres inside the seed's Schaefer 200 parcels
(mPFC 9, PCC 5, dACC 7, DLPFC 9 spheres); SMN_B = 16 spheres in SomMotB
parcels. Anatomy of seeds and targets unchanged, ROI shape and size changed.
Subcortical seeds, Harvard–Oxford targets and decision 010 unchanged (seed
voxels = the seed's sphere voxels). Power coordinates come from an older MNI
template than the data (MNI152NLin2009cAsym); offset typically 1–2 mm.

| | Schaefer 200: d, p (FDR), BF₀₁ | Power 264: d, p (FDR), BF₀₁ |
|---|---|---|
| H3 amygdala | 0.54, 0.027 (0.058), 0.62 | 0.54, 0.027 (0.136), 0.62 |
| H3 dACC | −0.15, 0.575 (0.575), 3.33 | −0.13, 0.632 (0.632), 3.47 |
| H3 DLPFC | 0.26, 0.283 (0.354), 2.49 | 0.15, 0.509 (0.632), 3.36 |
| H3 mPFC | 0.59, 0.018 (0.058), 0.43 | 0.37, 0.132 (0.219), 1.60 |
| H3 PCC | 0.51, 0.035 (0.058), 0.71 | 0.46, 0.062 (0.154), 1.00 |
| H4a caudate (one-tailed) | −0.32, 0.861 (0.928), 7.86 | −0.09, 0.584 (0.642), 4.90 |
| H4b putamen (one-tailed) | −0.04, 0.542 (0.928), 4.37 | 0.15, 0.266 (0.642), 2.33 |
| H4c thalamus | −0.03, 0.928 (0.928), 3.85 | 0.06, 0.642 (0.642), 3.76 |

**Reading:** H4 conclusions unchanged (no increase in users; thalamus BF₀₁
3.8). Two-tailed H4a/b on Power: BF₀₁ 3.7 / 3.3. In H3 the direction of
every seed is the same as with Schaefer 200/400, but the cortical-seed
effects are smaller with spheres: mPFC d 0.37 (Schaefer 200: 0.59, 400:
0.69), PCC 0.46; none passes FDR. The amygdala seed is atlas-independent;
its FDR p changes only because the other p-values in the family change.

**Across the three parcellations:** the H3 mPFC/PCC effect is consistent in
sign and of moderate size with parcel-based seeds but shrinks with small
spherical seeds, so its magnitude depends on how the cortical seed is
defined. This fits the confirmatory status (FDR p = 0.058, inconclusive BF):
a direction-consistent pattern, not a robust effect.

Outputs: `outputs/confirmatory/h{3,4}_*/robustness/power264/`.

---

## 2026-10-29 — Robustness of H3 and H4 to parcellation: Schaefer 400

Preregistration §4.2: seed-based analyses repeated with Schaefer 400
(17-network). Same rules, only the parcellation changes: cortical seeds
re-selected by network/region name (mPFC 12, PCC 12, dACC 7, DLPFC 12
parcels; DLPFC = `ContA_PFCl` + `ContB_PFCld`, Schaefer 400 has no
`ContB_PFCl`), SMN_B = 31 parcels; subcortical seeds and Harvard–Oxford
targets unchanged; decision 010 applied with the Schaefer 400 seed masks.
Seed outputs now carry the `atlas-` entity in their filenames; the primary
(Schaefer 200) H3/H4 statistics were re-run and are identical to the
entries below (12 files, max difference 0).

| | Schaefer 200: d, p (FDR), BF₀₁ | Schaefer 400: d, p (FDR), BF₀₁ |
|---|---|---|
| H3 amygdala | 0.54, 0.027 (0.058), 0.62 | 0.54, 0.027 (0.068), 0.62 |
| H3 dACC | −0.15, 0.575 (0.575), 3.33 | −0.14, 0.604 (0.604), 3.41 |
| H3 DLPFC | 0.26, 0.283 (0.354), 2.49 | 0.16, 0.504 (0.604), 3.25 |
| H3 mPFC | 0.59, 0.018 (0.058), 0.43 | 0.69, 0.006 (0.029), 0.20 |
| H3 PCC | 0.51, 0.035 (0.058), 0.71 | 0.49, 0.042 (0.069), 0.81 |
| H4a caudate (one-tailed) | −0.32, 0.861 (0.928), 7.86 | −0.32, 0.866 (0.891), 7.93 |
| H4b putamen (one-tailed) | −0.04, 0.542 (0.928), 4.37 | 0.02, 0.445 (0.891), 3.60 |
| H4c thalamus | −0.03, 0.928 (0.928), 3.85 | −0.02, 0.891 (0.891), 3.85 |

(The amygdala seed is atlas-independent; only its targets' exclusion masks
could change, and they do not overlap any cortical seed.)

**Reading:** H4 conclusions are unchanged. The H3 pattern is stable —
amygdala, mPFC and PCC higher in users with d ≈ 0.5–0.7, dACC and DLPFC
not different. With Schaefer 400 the mPFC seed passes FDR (p = 0.029,
BF₁₀ = 5.0, moderate evidence for a difference); this is a robustness
analysis, so the confirmatory H3 result remains the Schaefer 200 one
(FDR p = 0.058). Overlap-included Schaefer 400 version: amygdala, mPFC,
PCC FDR p = 0.067.

**Open:** Power 264 robustness (§4.2) — needs an operationalisation of the
cortical seeds and SMN_B in Power ROIs (PI decision).

Outputs: `outputs/confirmatory/h{3,4}_*/robustness/schaefer400-17networks/`.

---

## 2026-10-29 — H3 (confirmatory, ROI-level), N=62

**Seeds** (`src/psychedelics_rs_fc/seeds.py`): amygdala = Harvard–Oxford
subcortical, bilateral, 50%; mPFC = 6 `DefaultA_PFCm` parcels; PCC = 4
`DefaultA_pCunPCC`; dACC = 4 `SalVentAttnA_FrMed`; DLPFC = 9 `ContA/ContB
PFCl` + `ContB PFCld`. **Targets**: Harvard–Oxford cortical, 50% (ACC, FMC,
frontal pole, MFG, fusiform = 4 divisions, parahippocampal = 2 divisions) +
amygdala. Outcome = mean Fisher-z over the targets.

**Primary** = targets minus the seed's voxels (decision 010, recorded before
this analysis); amygdala seed has 6 targets (no amygdala→amygdala). FDR
across the 5 seeds, two-tailed.

| Seed | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p |
|---|---|---|---|---|---|---|
| amygdala | 0.54 [0.02, 1.05] | 0.027 | 0.058 | 0.028 | 0.62 | 0.555 |
| dACC | −0.15 [−0.66, 0.36] | 0.575 | 0.575 | 0.573 | 3.33 | 0.087 |
| DLPFC | 0.26 [−0.25, 0.77] | 0.283 | 0.354 | 0.282 | 2.49 | 0.173 |
| mPFC | 0.59 [0.07, 1.11] | 0.018 | 0.058 | 0.017 | 0.43 | 0.633 |
| PCC | 0.51 [−0.00, 1.03] | 0.035 | 0.058 | 0.033 | 0.71 | 0.520 |

**Sensitivity — overlap included** (`group_desc-h3overlap_stats.tsv`): same
picture; amygdala, mPFC, PCC uncorrected p = 0.027 / 0.037 / 0.034, all
FDR p = 0.061; dACC and DLPFC n.s.

**Reading (per §3 interpretation thresholds):** no FDR-significant group
difference in H3. Amygdala, mPFC and PCC seeds show higher connectivity to
the emotional-processing targets in users (d ≈ 0.5–0.6, uncorrected p <
0.05, permutation p agrees), but FDR p = 0.058 and the Bayes factors are
inconclusive (BF₁₀ 1.4–2.3, i.e. BF₀₁ 0.4–0.7). dACC gives moderate
evidence against a difference (BF₀₁ = 3.3); DLPFC inconclusive. Not a
global offset: mean whole-brain FC does not differ between groups
(d = −0.05, checked 2026-10-29 while testing `stats.py`).

**Not done:** H3 supplementary seed-to-voxel maps (FSL randomise, TFCE;
descriptive only) — FSL not installed.

Outputs: `outputs/confirmatory/h3_seed_emotional/`.

---

## 2026-10-29 — H4 (confirmatory), N=62

**Seeds (`32_seed_timeseries.py`).** Bilateral caudate (268 voxels on the
3 mm BOLD grid), putamen (450), whole thalamus (688) from Harvard–Oxford
subcortical, 50% threshold. Outcome = mean seed-to-parcel Fisher-z over the
15 SMN_B parcels (Schaefer 200, 17-network). No overlap between these seeds
and their targets.

**H4 (`43_h4_subcortical.py`)** — as preregistered: H4a/b one-tailed (users >
non-users), H4c two-tailed with BF₀₁ as the primary quantity; FDR across
{H4a, H4b, H4c}.

| | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) [r=0.3–1.0] | TOST p |
|---|---|---|---|---|---|---|
| H4a caudate–SMN_B (one-tailed) | −0.32 [−0.83, 0.19] | 0.861 | 0.928 | 0.863 | 7.86 [3.80–10.89] | 0.239 |
| H4b putamen–SMN_B (one-tailed) | −0.04 [−0.55, 0.46] | 0.542 | 0.928 | 0.536 | 4.37 [2.32–5.93] | 0.039 |
| H4c thalamus–SMN_B (two-tailed) | −0.03 [−0.53, 0.48] | 0.928 | 0.928 | 0.928 | 3.85 [2.09–5.19] | 0.034 |

Two-tailed H4a/b (written to `group_desc-h4twotailed_stats.tsv`, so the
open tail question in `docs/decisions/005` needs no re-run): H4a p = 0.279,
BF₀₁ = 1.99; H4b p = 0.916, BF₀₁ = 3.81.

**Reading (per §3 interpretation thresholds):** no group difference in H4.
The predicted increase in caudate– and putamen–SMN_B coupling in users
(Girn et al., 2026, acute, no GSR) is not seen: moderate evidence against
it for both (directional BF₀₁ 7.9 and 4.4). For caudate the point estimate
goes the other way (users lower, d = −0.32), so the strong directional BF
reflects the wrong-direction estimate; two-tailed, the caudate result is
inconclusive (BF₀₁ = 2.0). Putamen and thalamus are equivalent within
d = ±0.5 (TOST p < 0.05); the thalamus null-replication prediction (H4c) is
supported with moderate evidence (BF₀₁ = 3.8).

Outputs: `outputs/confirmatory/h4_subcortical/`.

---

## 2026-10-29 — H1 and H2 (confirmatory), N=62

**Pipeline re-run first.** Steps `01`, `10`, `11`, `30`, `31`, `20–22` re-run
from scratch on a fresh download of the task-rest fMRIPrep files (67
subjects). All N=62 motion QC numbers reproduce the 2026-07-20 entry exactly
(QC-FC 6.24%, distance r=-0.044, Welch t(59.9)=0.726, p=0.471).
*Correction to the 2026-07-15 entry:* the highest flagged-volume fractions are
`sub-27` (26.4%) and `sub-06` (14.2%), not `sub-57` (11.8%). Still no subject
over the 30% threshold, and both are excluded by decision 009, so the cohort
is unchanged.

**Statistics (`src/psychedelics_rs_fc/stats.py`).** One function per
preregistered quantity, combined by `compare_family`: ANCOVA (age, sex, mean
FD; primary), permutation test of the ANCOVA group t (10,000, seed 42),
Cohen's d + 95% CI, JZS BF₁₀ for r ∈ {0.3, 0.5, 0.7071, 1.0}, TOST (SESOI
d=0.5, converted to raw units with the pooled SD), BH-FDR within family. d,
BF and TOST use the unadjusted group difference. The JZS BF is computed by
numerical integration because pingouin ≥0.6 dropped one-sided BFs (needed
for H4a/b); the two-sided result matches `pingouin.bayesfactor_ttest`.
Positive effects = users > non-users.

**H1 (`40_h1_within_dmn.py`)** — DN_A = 14 parcels; mPFC seed = 6
`DefaultA_PFCm` parcels, PCC seed = 4 `DefaultA_pCunPCC` parcels.

| | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p |
|---|---|---|---|---|---|---|
| H1a within-DN_A | 0.34 [−0.17, 0.86] | 0.137 | 0.203 | 0.140 | 1.79 | 0.270 |
| H1b mPFC–PCC | 0.30 [−0.21, 0.81] | 0.203 | 0.203 | 0.205 | 2.13 | 0.219 |

**H2 (`41_h2_dmn_between_network.py`)** — primary 7-network membership =
label of the same parcel in the Schaefer 200 7-network atlas (DMN 46, CON 30,
SN 22 parcels). Collapsing 17-network names instead (§4.2 wording) changes
the network of 31/200 parcels (DMN 43, CON 37, SN 26); run as a separate
sensitivity family — same conclusions.

| | d [95% CI] | ANCOVA p | p FDR | perm p | BF₀₁ (r=0.707) | TOST p |
|---|---|---|---|---|---|---|
| H2a DMN–CON | 0.32 [−0.20, 0.83] | 0.167 | 0.333 | 0.165 | 2.02 | 0.235 |
| H2b DMN–SN | 0.04 [−0.47, 0.55] | 0.824 | 0.824 | 0.822 | 3.82 | 0.039 |
| H2a collapsed | 0.32 [−0.20, 0.83] | 0.172 | 0.345 | 0.168 | 2.01 | 0.236 |
| H2b collapsed | 0.05 [−0.46, 0.56] | 0.754 | 0.754 | 0.748 | 3.81 | 0.040 |

**Reading (per §3 interpretation thresholds):** no FDR-significant group
difference in H1 or H2. H1a, H1b and H2a are inconclusive (BF₀₁ < 3; small
positive d, i.e. users ≥ non-users, opposite to the acute desynchronisation
prediction). H2b gives moderate evidence against a group difference (BF₀₁ =
3.8) and is equivalent within d = ±0.5 (TOST p = 0.039).

**Open:** whether the primary H2 labeling stays as Schaefer 7-network labels
(H2 wording) or switches to collapsed 17-network names (§4.2 wording) — PI
decision, to be recorded in `docs/decisions/`.

Outputs: `outputs/confirmatory/h1_within_dmn/`, `outputs/confirmatory/h2_dmn_between/`.

---

## 2026-07-20 — Motion QC exclusions applied; motion QC re-run (N=62)

Following review of the peak-FD flag below, added a second criterion (mean
FD >= 0.2mm) and **applied both as actual exclusions** — not just flags —
via `config.yaml`'s `subjects.exclude` (see
`docs/decisions/009_motion_qc_exclusions.md`). Both are deviations from the
registered preregistration.

**Excluded:** `sub-06`, `sub-21`, `sub-27`, `sub-45` (mean FD only) and
`sub-57` (both peak and mean FD) — 5 subjects total. New cohort **N=62**
(30 users, 32 non-users; down from 33/34).

`motion_summary.tsv` still lists all 67 subjects with every flag column
(for transparency/plotting); `21_qcfc_correlation.py`,
`22_motion_match_groups.py`, and `24_plot_motion_match_diagnostics.py` now
drop `subjects.exclude` subjects before computing anything.

**Re-run results, N=62 vs. N=67:**
- QC-FC significant fraction: **6.24%** (was 14.06%)
- QC-FC vs. distance: r=**-0.044** (was -0.127), still p<0.000001
- Between-group motion check: Welch's t(59.9)=0.726, p=**0.471** (was
  p=0.99) — still not significant, groups remain motion-matched, no further
  exclusions triggered

The clear drop in both QC-FC metrics indicates these 5 subjects were
disproportionately responsible for the residual motion-related connectivity
contamination — good evidence the new criteria are catching something real,
not just discarding data for no benefit.

---

## 2026-07-15 — Peak-FD review flag (post-hoc, deviation from preregistration)

`scripts/qc/20_motion_summary.py` now also flags any subject with a
single-volume FD >= 5mm (`preprocessing.fd_threshold_peak`), per PI decision
after visually inspecting carpet plots during preprocessing QC. **Not in the
preregistration** — see `docs/decisions/008_peak_fd_review_flag.md` for full
rationale and why this needs to be reported as a deviation in the
manuscript. Flag only, no automatic exclusion.

**Result:** 1 subject flagged — `sub-57`, peak FD = 8.502mm (the same
subject already noted as the highest-motion case during preprocessing QC).
Pending PI review of whether to exclude.

---

## 2026-07-15 — Preprocessing + Motion QC complete (§4.1)

**Sample:** N=67 (33 users, 34 non-users). `sub-54` and `sub-64` excluded
before any processing — never had usable fMRIPrep derivatives (see
`docs/decisions/007_participant_exclusions.md`). Demographics match the
preregistration §2.2 report almost exactly (users 15M/18F, age 29.0±5.2 —
exact; non-users 16M/18F, age 29.5±7.5 vs. reported 7.6).

**Pipeline run:** `scripts/setup/01_make_participants_tsv.py` →
`scripts/preprocessing/{10,11}` → `scripts/fc/{30,31}` →
`scripts/qc/{20,21,22}`, per the dependency order in `CONTRIBUTING.md` §5.

**Confound regression (`10_confound_regression.py`):** 24 head motion
parameters + top-5 WM + top-5 CSF aCompCor + 8 cosine high-pass drift
regressors = 42 base regressors per subject (verified exact count on real
data). No global signal regression (decision 001).

**Scrubbing + bandpass (`11_scrub_and_bandpass.py`):** FD > 0.5 mm + the
subsequent volume flagged, one spike regressor per flagged volume (Power et
al., 2014; no DVARS). Confound regression and low-pass filtering (0.1 Hz)
applied in a single nilearn call. Flagged-volume fraction ranged 0–11.8%
across subjects (highest: `sub-57`, 59/500 volumes); all well under the 30%
exclusion threshold — **0 subjects excluded** at this stage.

**Motion QC (`scripts/qc/20-24`):**
- QC-FC criterion: 14.06% of edges show a significant (uncorrected, α=0.05)
  Spearman correlation between FC and mean FD. Distribution is shifted
  positive (not centered at 0) — worth discussing with PI re: whether this
  motivates a stricter FD threshold. See `outputs/qc/qcfc_summary.tsv`,
  `outputs/qc/qcfc_diagnostics.png`.
- Distance-dependence: QC-FC vs. inter-parcel distance, Pearson r=-0.1267,
  p<0.000001 — residual distance-dependent motion contamination present but
  modest relative to typical uncleaned-data magnitudes (Parkes et al., 2018).
- Between-group motion check: Welch's t(63.0)=-0.013, p=0.9896 (non-users
  mean FD=0.1170mm, users mean FD=0.1171mm). **Groups already motion-matched
  — no exclusions needed.** Primary analysis sample = full N=67. See
  `outputs/qc/motion_match_log.tsv`, `outputs/qc/motion_matched_sample.tsv`,
  `outputs/qc/motion_match_diagnostics.png`.

**Known open items:**
- `config/config.yaml`'s `scrub_before`/`scrub_after` values (1/2) don't
  match the preregistration text (implicitly 0/1 — "the subsequent volume").
  The pipeline follows the preregistration text, not the config template;
  the template should be corrected or the discrepancy resolved with the PI.
- `scripts/fc/32_seed_timeseries.py` (needed for H3/H4) not yet built.
- Confirmatory (`40-49`) and exploratory (`50-59`) scripts are still
  docstring-only stubs.