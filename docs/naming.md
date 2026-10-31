# Naming conventions

All files, scripts, and outputs follow a BIDS-inspired convention.
Consistency is non-negotiable: rename before you commit, not after.
When in doubt, use `make_filename` from `src/psychedelics_rs_fc/io.py` — never construct filenames with f-strings in scripts.

---

## Participants

| Element | Format | Example |
|---|---|---|
| Subject ID | `sub-[NNN]` (3-digit, zero-padded) | `sub-007` |
| Group label | `group-[label]` | `group-users`, `group-nonusers` |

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

### Confound regressors

```
sub-[NNN]_task-rest_desc-confounds_regressors.tsv
```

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
once per atlas: `group_atlas-[name]_desc-h3overlap_voxels.tsv`.

### Seed-to-parcel FC

```
sub-[NNN]_task-rest_seed-[label]_atlas-[name]_metric-pearson_seedfc.tsv
```

### Group-level results

```
group_desc-[hypothesis-label]_stats.tsv
```

Examples:
- `group_desc-h1a_stats.tsv`
- `group_seed-caudate_desc-smnb_stats.tsv`

Robustness atlases (§4.2) write the same filenames into
`outputs/confirmatory/h{3,4}_*/robustness/[atlas]/`, so primary results are
never overwritten.

### Figures

```
fig-[NN]_[short-description].[ext]
```

Numbering follows the results notebook that writes the figure (`fig-05b_…`
comes from `notebooks/05_…`); it is renumbered to the manuscript order when
the draft exists. Tables: `table-[NN]_[short-description].tsv` in
`reports/tables/`, same numbering.
Example: `fig-01_within-dmn-fc-comparison.svg`

---

## Script naming

Scripts in `scripts/` are numbered in execution order; each stage folder
carries the first number of its range:

| Range | Folder | Stage |
|---|---|---|
| `00–09` | `00_setup/` | Participant table, optional fMRIPrep trimming |
| `10–19` | `10_preprocessing/` | Confound regression, scrubbing, band-pass |
| `20–29` | `20_fc/` | Parcel and seed timeseries, FC matrices |
| `30–39` | `30_qc/` | Motion QC, QC-FC, group matching (30–34); optional plots (35–39) |
| `40–49` | `40_confirmatory/` | H1–H4 (preregistered) |
| `50–59` | `50_exploratory/` | E1–E6 |
| `60–69` | `60_figures/` | Publication figures (when written) |

Format: `##_verb_description.py`
Examples: `10_confound_regression.py`, `40_h1_within_dmn.py`, `55_e6_thalamic_nuclei.py`

---

## What to do when in doubt

1. Check this file.
2. Check an existing file in the same category and match it.
3. Use `make_filename` — do not construct filenames manually.
4. Ask in the issue or open a Discussion — do not invent a new convention unilaterally.
