# Data dictionary

## config/participants.tsv

Not committed with real data (never commit participant-identifying information).
One row per subject. Required for 32_motion_match_groups.py and the ANCOVA
covariates in the confirmatory hypothesis tests (§3 of the preregistration
amendment: "ANCOVA with covariates (age, sex, mean FD)").

| Column | Type | Values | Notes |
|---|---|---|---|
| `sub` | string | `sub-01`, `sub-02`, ... | Matches the fMRIPrep subject folder name (2-digit here; zero-padded to 3 digits in this repo's own outputs via `make_filename`) |
| `group` | string | `users` \| `nonusers` | Must match `docs/naming.md` exactly — used to build `group-users`/`group-nonusers` labels |
| `age` | float | years | |
| `sex` | string | `M` \| `F` | |

Source: `subjects.source_xlsx` (`Participants_info.xlsx`, the original study's
scheduling spreadsheet — not committed, lives alongside the fMRIPrep
derivatives). Not a clean table: one row per time slot including empty slots,
no-shows, and summary/aggregate rows. Cleaned into `config/participants.tsv`
by `scripts/00_setup/01_make_participants_tsv.py`, via
`src/psychedelics_rs_fc/participants.py:clean_participants`. Re-run that
script any time `source_xlsx` changes — don't hand-edit `participants.tsv`.

Two participants (`sub-54`, `sub-64`) are dropped during cleaning; see
`docs/decisions/007_participant_exclusions.md` for why. Resulting sample
(N=67: 33 users, 34 non-users) matches the demographics reported in the
preregistration §2.2 almost exactly (users 15M/18F, age 29.0±5.2 — exact;
non-users 16M/18F, age 29.5±7.5 vs. reported 7.6, likely a rounding
difference).

## Behavioural variables (E3–E4)

Source: `subjects.behaviour_csv` (`participants_data_final.csv`, Orłowski et
al., 2025, public OSF project 46gmu, `Data_and_scripts/ROI_analysis/`; not
committed). One row per participant (67), numeric `Sub_id` = fMRIPrep subject
number. Read by `participants.load_behaviour`, which keeps:

| Column in the file | Name in the code | Meaning | Available for |
|---|---|---|---|
| `lt_psychedelics` | `lifetime_psychedelics` | lifetime number of psychedelic experiences | all (0 for non-users) |
| `ly_psychedelics` | `lastyear_psychedelics` | number in the last year | all (0 for non-users) |
| `Meditation_index` | `meditation_hours` | lifetime meditation in hours (practice duration × frequency × session length; Orłowski et al., 2026, Table 1) | all |
| `PIQ_AMP` | `piq_amp` | Psychological Insight Questionnaire, avoidance and maladaptive patterns | users |
| `PIQ_GAP` | `piq_gap` | Psychological Insight Questionnaire, goals and adaptive patterns | users |

Group labels agree with `participants.tsv` for all 67; age differs by one
year for `sub-02` (26 in `participants.tsv`, 25 in the OSF file); covariates come from
`participants.tsv`. See `docs/decisions/014`.

## Output tables

Written by the scripts into `paths.outputs` (`outputs/` for the primary
analysis, `outputs_*/` for the variants; table in README). Subject IDs keep
the two-digit form (`sub-01`) in every table. Tab-separated, unrounded.

### outputs/confounds/scrub_summary.tsv and outputs/qc/motion_summary.tsv

`scrub_summary.tsv` (script 11): one row per subject, the flagged-volume
rule. `motion_summary.tsv` (script 30) adds head motion from the fMRIPrep
confounds and the review flags, keeps every subject, and is the file the
analysis cohort is built from (`participants.build_analysis_cohort`).

| Column | Type | Meaning |
|---|---|---|
| `sub` | string | subject |
| `mean_fd`, `max_fd` | float, mm | mean and peak framewise displacement of the run |
| `high_peak_motion`, `high_mean_motion` | bool | peak FD ≥ `preprocessing.fd_threshold_peak`, mean FD ≥ `preprocessing.fd_threshold_mean_max`: review flags (decisions 008–009), not an exclusion |
| `excluded_cohort` | bool | listed in `subjects.exclude` of the active config |
| `n_volumes`, `n_flagged` | int | volumes in the run; volumes flagged (FD above `preprocessing.fd_threshold`, plus the following volume) |
| `pct_flagged` | float | flagged fraction of the volumes, 0–1 (Table 1 reports it × 100 as `flagged_pct`) |
| `excluded` | bool | more than `preprocessing.max_censored_fraction` of the volumes flagged: the registered exclusion |

### outputs/qc/qcfc_summary.tsv and group_desc-qcfc_matrix.tsv (script 31)

One row: `n_subjects`; `alpha` (`statistics.alpha`); `frac_significant`, the
fraction of edges whose FC correlates with mean FD across participants at
p < alpha (Spearman, uncorrected); `distance_r`, `distance_p`, the Pearson
correlation of that QC-FC vector with the Euclidean distance between parcel
centroids; `mean_fc_fd_rho`, `mean_fc_fd_p`, the Spearman correlation of each
participant's mean FC with mean FD, the registered wording of the criterion
(decision 003). `group_desc-qcfc_matrix.tsv` is the edge-wise matrix
(parcels × parcels, Spearman rho, NaN on the diagonal).

### outputs/qc/motion_match_log.tsv and motion_matched_sample.tsv (script 32)

The between-group motion check, one row per iteration of the matching (the
first row is the full cohort): `iteration`; `n_a`, `n_b`, `mean_fd_a`,
`mean_fd_b`, size and mean FD of the two groups in alphabetical order (a =
non-users, b = users); `t`, `p`, Welch's t-test on mean FD; `dropped_sub`,
the participant removed after that iteration (empty when none). The matched
sample (`sub`, `group`) is written for reference; the primary analysis uses
the registered cohort (decision 011).

### outputs/qc/effective_dof.tsv (script 33)

One row per subject: `n_regressors`, columns of the confound matrix;
`n_flagged`, as in the motion summary; `dof_eff`, the effective temporal
degrees of freedom after denoising (`qc.effective_temporal_dof`; descriptive,
Table 1).

### outputs/qc/atlas_space_overlap.tsv (script 39)

One row per unit that enters a confirmatory test (`unit`; `used_in`, the
tests). On the BOLD grid: `n_voxels_current` and `n_voxels_2009c`, the
unit's voxels with the nilearn (MNI152NLin6Asym) and the TemplateFlow
(MNI152NLin2009cAsym) atlases; `containment`, the share of the current
voxels inside the 2009cAsym unit; `dice`; `shift_reference`, the containment
of the current unit in itself shifted by one voxel, mean over six
directions; `below_reference`, the rule of decision 019.

### outputs/confirmatory/*/group_desc-h[1-4]_values.tsv (scripts 40–43)

One row per participant of the cohort, `sub` and one column per outcome:
`h1a`, `h1b`; `h2a`, `h2b`, `h2acollapse`, `h2bcollapse`; the five H3 seeds
and their `…overlap` variants; `h4a`, `h4b`, `h4c`. Values are the FC index
of the hypothesis (mean Fisher-z FC within or between parcel sets, or from a
seed to its targets). The exploratory scripts write the same shape
(`group_desc-e[1-6]_values.tsv`).

### Group comparisons: `*_stats.tsv` (`stats.compare_family`)

One row per outcome of a family (index `outcome`), the same columns in every
confirmatory and exploratory group comparison:

| Column | Meaning |
|---|---|
| `alternative` | `two-sided`, or `greater` for the registered one-tailed tests (users > non-users: H4a, H4b) |
| `n_users`, `n_nonusers`, `mean_users`, `mean_nonusers` | group sizes and unadjusted means |
| `ancova_beta`, `ancova_t`, `ancova_df`, `ancova_p` | group effect of the ANCOVA (outcome ~ group + age + sex + mean FD): adjusted difference users − non-users, its t, residual degrees of freedom and p |
| `perm_p` | permutation p of the same group effect (`statistics.n_permutations` label shuffles, `statistics.random_seed`) |
| `cohens_d`, `d_ci_low`, `d_ci_high` | unadjusted Cohen's d (users − non-users, pooled SD) with its 95 % CI |
| `bf10_r0.3`, `bf10_r0.5`, `bf10_r0.7071`, `bf10_r1` | JZS Bayes factors for the alternative at the prior widths of `statistics.bf_prior_r` (the article reports BF01 = 1 / BF10 at r = √2 / 2) |
| `tost_p` | equivalence test against `statistics.sesoi_d` (larger of the two one-sided p) |
| `ancova_p_fdr`, `perm_p_fdr` | Benjamini–Hochberg across the family |
| `n_influential` | sensitivity check of script 46 only: participants removed by the registered rule before the re-test |
| `bf01_*` | script 43 only: 1 / `bf10_*` |

### Brain–behaviour correlations: `group_desc-e[34]*_stats.tsv` (`stats.correlate_family`)

One row per pair of an FC input and a behavioural variable: `fc`, `behaviour`;
`n`, participants with both values; `rho`, `p`, Spearman's correlation;
`partial_rho`, `partial_p`, the partial Spearman correlation controlling for
age, sex and mean FD; `p_fdr`, `partial_p_fdr`, Benjamini–Hochberg across the
family (one file = one family, decision 016).

### outputs/confirmatory/h3_seed_emotional/wholebrain/group_desc-wholebrain_summary.tsv (script 44)

One row per seed: `n_perm`; `min_p_fwe_tfce`, the smallest family-wise-error
p after TFCE; `n_voxels_p_fwe_below_05`; `peak_t`, `peak_x`, `peak_y`,
`peak_z`, the largest |t| and its MNI coordinates (decision 012).

### outputs/reporting/sample_characteristics.tsv (script 60)

Table 1, one row per `variable` (`participants.SAMPLE_ROWS`): `summary` says
what `users_a` / `users_b` and `nonusers_a` / `nonusers_b` hold (`count`: n;
`mean_sd`: mean and SD; `median_iqr`: median and interquartile range; `f_m`:
women and men); `p` and `test` (`welch`, `mwu` for Mann–Whitney U, `chi2`,
or empty where no test is registered: psychedelic use, which is 0 for
non-users by design, and the PIQ, given to users only).

### outputs/reporting/power.tsv (script 61)

Power of the two-sample comparison (two-tailed, alpha 0.05) for the scanned
sample and the primary cohort: `sample`, `n_users`, `n_nonusers`;
`quantity` = `power` with `d` fixed (0.5, the smallest effect of interest,
and 0.7) and `power` computed, or `detectable_d` with `power` fixed at 0.8
and `d` computed (`stats.power_two_sample`, `stats.detectable_effect`).

### outputs/reporting/motion_rule_path.tsv (script 62)

One row per FD threshold of the registered motion path (`fd_threshold`):
`n_excluded`, `n_excluded_users`, `n_excluded_nonusers`, `n_retained` by the
flagged-volume rule at that threshold, and `excluded`, the participants
(comma-separated).

## outputs/reporting/h3_target_effects.tsv

Written by `scripts/60_reporting/63_h3_target_effects.py`: one row per H3 seed
and Harvard–Oxford target (seed voxels removed, decision 010), primary cohort.
Read by Fig. 3b (notebook 00), notebook 05, the SI table of per-target effects
and `manuscript/make_numbers.py`.

| Column | Type | Values | Notes |
|---|---|---|---|
| `seed` | string | `amygdala`, `dACC`, `DLPFC`, `mPFC`, `PCC` | H3 seed |
| `target` | string | `ACC`, `FMC`, `frontalpole`, `MFG`, `amygdala`, `parahippocampal`, `fusiform` | No `amygdala` row for the amygdala seed |
| `n_users`, `n_nonusers` | int | | Participants per group |
| `mean_users`, `mean_nonusers` | float | Fisher z | Mean seed–target FC per group |
| `cohens_d`, `d_ci_low`, `d_ci_high` | float | | Unadjusted Cohen's d (users − non-users, pooled SD) with its 95% CI, `stats.cohens_d_ci` |

## outputs/reporting/influential_residuals.tsv

Written by `scripts/60_reporting/64_influential_residuals.py`: one row per
confirmatory outcome (12), primary cohort. Read by the SI table of influential
observations and `manuscript/make_numbers.py`. The number of participants the
registered rule flags (|residual| > 3.5) is in
`outputs/confirmatory/sensitivity_influential/` (script 46).

| Column | Type | Values | Notes |
|---|---|---|---|
| `outcome` | string | `h1a` … `h4c`, H3 seeds by name | As in the `*_stats.tsv` files |
| `sub` | string | `sub-01`, ... | Participant with the largest residual in magnitude |
| `residual` | float | | That internally studentised ANCOVA residual (age, sex, mean FD), signed; `stats.studentised_residuals` |
| `n` | int | | Participants in the model |
