# Naming conventions

All files, scripts, and outputs follow a BIDS-inspired convention.
Consistency is non-negotiable: rename before you commit, not after.
When in doubt, use `make_filename` from `src/psychedelics_rs_fc/io.py` — never construct filenames with f-strings in scripts; the readers and writers in `io.py` (`read_fc`, `read_values`, `write_table`, ...) call it for you.

---

## Participants

| Element | Format | Example |
|---|---|---|
| Subject ID | `sub-[NNN]` (3-digit, zero-padded) | `sub-007` |
| Group label | `group-[label]` | `group-users`, `group-nonusers` |

Two widths of the subject ID coexist (decision 002): fMRIPrep folders,
`config/participants.tsv`, `subjects.exclude` and every per-subject table
(`motion_summary.tsv`, `group_desc-h*_values.tsv`) keep the two-digit input ID
(`sub-01`); derivative filenames built by `make_filename` use three digits
(`sub-001`). `make_filename` accepts either form.

---

## Tasks and conditions

| Label | Meaning |
|---|---|
| `task-rest` | Resting-state (only task in this project) |

---

## Atlases

| Label | Meaning |
|---|---|
| `schaefer200-17networks` | Schaefer 200 parcels, 17-network Yeo labels (primary) |
| `schaefer200-7networks` | Schaefer 200 parcels, 7-network Yeo labels (for H2) |
| `schaefer400-17networks` | Schaefer 400 parcels (robustness check) |
| `power264` | Power 264 ROIs (robustness check, seed-based only) |

---

## Seeds

| Label | Atlas | Used in |
|---|---|---|
| `amygdala` | Harvard-Oxford subcortical, combined L+R | H3 |
| `dACC` | Schaefer SalVAttn parcels | H3 |
| `DLPFC` | Schaefer CON parcels | H3 |
| `mPFC` | Schaefer DN_A parcels | H1b, H3 |
| `PCC` | Schaefer DN_A parcels | H1b, H3 |
| `caudate` | Harvard-Oxford subcortical, 50% threshold | H4a |
| `putamen` | Harvard-Oxford subcortical, 50% threshold | H4b |
| `thalamus` | Harvard-Oxford subcortical, 50% threshold | H4c |
| `vTHA` | Saranathan et al. (2021) thalamic nuclei atlas | E6 |
| `dTHA` | Saranathan et al. (2021) thalamic nuclei atlas | E6 |

---

## File naming — by pipeline stage

### fMRIPrep inputs (do not rename)

Follow fMRIPrep output naming exactly. Do not rename derivative files.

### Confound regressors and denoised BOLD

```
sub-[NNN]_task-rest_desc-confounds_regressors.tsv    outputs/confounds/ (script 11)
sub-[NNN]_task-rest_desc-cleaned_bold.nii.gz         outputs/cleaned/ (script 11)
```

Script 11 also writes `outputs/confounds/scrub_summary.tsv`, one row per
subject (flagged volumes; a fixed name, see below).

### Parcel timeseries

```
sub-[NNN]_task-rest_atlas-[name]_timeseries.tsv
```

Example: `sub-007_task-rest_atlas-schaefer200-17networks_timeseries.tsv`

### FC matrices

```
sub-[NNN]_task-rest_atlas-[name]_metric-pearson_fc.tsv
```

Example: `sub-007_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv`

### Seed timeseries

One file per subject and atlas, one column per seed (`desc-seeds`) or per
H3 target region (`desc-h3targets`):

```
sub-[NNN]_task-rest_atlas-[name]_desc-seeds_timeseries.tsv
sub-[NNN]_task-rest_atlas-[name]_desc-h3targets_timeseries.tsv
```

The voxel overlap between H3 seeds and targets (decision 010) is written
once per atlas: `group_atlas-[name]_desc-h3overlap_voxels.tsv`. The Power 264
spheres assigned to Schaefer 200 parcels (H4 robustness):
`group_atlas-power264_desc-schaefer200_assignment.tsv` in `outputs/timeseries/`.

### Seed-to-parcel FC

```
sub-[NNN]_task-rest_seed-[label]_atlas-[name]_metric-pearson_seedfc.tsv
```

### Per-subject values of an analysis

```
group_desc-[analysis]_values.tsv
```

One row per participant, one column per outcome of the analysis
(`group_desc-h1_values.tsv`: `sub`, `h1a`, `h1b`; the `h2` file also holds
`h2acollapse` and `h2bcollapse`, the `h3` file the `…overlap` variants).

### Group-level results

```
group_desc-[outcome]_stats.tsv                one outcome per file (H1, H2)
group_seed-[seed]_desc-[target]_stats.tsv     one seed per file (H3: desc-roi; H4: desc-smnb)
group_desc-[family][variant]_stats.tsv        one family per file
```

Family files in use: the registered alternatives `h2collapse`, `h3overlap`
and `h4twotailed` (next to the primary files); `h1meditation` …
`h4meditation` (`confirmatory/sensitivity_meditation/`); `h1influential` …
`h4influential` and `group_desc-influential_subjects.tsv`
(`confirmatory/sensitivity_influential/`); `e1`, `e1density10`, `e2`,
`e2density10`, `e3`, `e3plan`, `e3pers`, `e4`, `e4plan`, `e4pers`, `e5`,
`e5pairs`, `e5broad`, `e6saranathan`, `e6tian` (`exploratory/`).
Robustness atlases (§4.2) write the same filenames into
`outputs/confirmatory/h{3,4}_*/robustness/[atlas]/`, so primary results are
never overwritten.

### Whole-brain maps (script 44)

```
sub-[NNN]_task-rest_seed-[seed]_metric-pearson_desc-voxel_seedfc.nii.gz   outputs/seed_voxel/
group_desc-brainmask_mask.nii.gz
group_seed-[seed]_desc-wholebrain_[tstat|tfce|logpfwe].nii.gz
group_desc-wholebrain_summary.tsv
```

The group files live in `outputs/confirmatory/h3_seed_emotional/wholebrain/`.

### Fixed names (the exception)

The QC and reporting tables have fixed, descriptive names, one file per
quantity, without entities: `outputs/confounds/scrub_summary.tsv`;
`outputs/qc/motion_summary.tsv`, `qcfc_summary.tsv`,
`group_desc-qcfc_matrix.tsv`, `motion_match_log.tsv`,
`motion_matched_sample.tsv`, `effective_dof.tsv`;
`outputs/reporting/sample_characteristics.tsv`, `power.tsv`,
`motion_rule_path.tsv`, `h3_target_effects.tsv`, `influential_residuals.tsv`.
Their columns are in `data_dictionary.md`.

### Figures

```
fig-[NN]_[short-description].[ext]
```

Numbering follows the results notebook that writes the figure (`fig-05b_…`
comes from `notebooks/05_…`); it is renumbered to the manuscript order when
the draft exists. Tables: `table-[NN]_[short-description].tsv` in
`reports/tables/`, same numbering.
Example: `fig-03_h1-within-dmn.svg`

---

## Script naming

Scripts in `scripts/` are numbered in execution order and each stage folder
carries the first number of its range (`00_setup/` holds 00–09, and so on);
the folders and what each stage writes are the tree in `README.md`, the run
order is the header of the `Makefile`.

Format: `##_verb_description.py`
Examples: `10_confound_regression.py`, `40_h1_within_dmn.py`, `55_e6_thalamic_nuclei.py`

---

## What to do when in doubt

1. Check this file.
2. Check an existing file in the same category and match it.
3. Use `make_filename` — do not construct filenames manually.
4. Ask in the issue — do not invent a new convention unilaterally.
