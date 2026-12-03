# psychedelics-rs-fc

[![CI](https://github.com/human-network-lab/psychedelics-rs-fc/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/human-network-lab/psychedelics-rs-fc/actions/workflows/ci.yml)
[![bioRxiv](https://img.shields.io/badge/bioRxiv-10.64898%2F2026.12.02.770749-b31b1b)](https://doi.org/10.64898/2026.12.02.770749)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24748474.svg)](https://doi.org/10.5281/zenodo.24748474)

Resting-state fMRI functional connectivity analysis comparing naturalistic
psychedelic users (N=33) vs. non-users (N=34), from the dataset of Orłowski et
al. (2026, *Human Brain Mapping*). Primary analysis: N=64 (32 users, 32
non-users), after excluding three participants with more than 30% of volumes
flagged for head motion (framewise displacement above 0.3 mm).

Preprint: Finc, K., Adamska-Stolarczyk, I., Domagalik, A., Orłowski, P., &
Bola, M. (2026). Resting-state functional connectivity in naturalistic
psychedelic users. *bioRxiv*. https://doi.org/10.64898/2026.12.02.770749

Preregistration amendment: https://osf.io/28mjc (registered 2026-06-24),
amending the original preregistration https://doi.org/10.17605/OSF.IO/CQUJR.
The registered text is mirrored verbatim in
`preregistration/osf_28mjc_registered.md`; every deviation or addition is
listed in `docs/deviations.md`.

## What is tested

Functional connectivity (FC) is the Pearson correlation between denoised
BOLD time series, Fisher-z transformed. Every confirmatory test is an ANCOVA
of the FC index on group with age, sex and mean framewise displacement (FD,
head motion) as covariates, with a permutation test, Bayes factors (BF) and
an equivalence test (TOST) alongside; p-values are FDR-corrected within each
family (`src/psychedelics_rs_fc/stats.py`).

- **H1** within-default-mode-network FC: the DN_A network of the Schaefer
  17-network parcellation (H1a) and the mPFC–PCC pair (H1b) differ between
  users and non-users.
- **H2** FC between the default mode network (DMN) and the control network
  (H2a) and the salience / ventral attention network (H2b) differs between
  groups.
- **H3** seed-to-target FC of five emotional-processing seeds (amygdala,
  dACC, DLPFC, mPFC, PCC) differs between groups; the seed-to-voxel maps are
  descriptive.
- **H4** FC between subcortical seeds and the sensorimotor network (SMN_B):
  higher in users for the caudate (H4a) and the putamen (H4b, one-tailed); a
  null-replication test for the thalamus (H4c, BF01 as the primary quantity).
- **E1–E6**, exploratory: graph measures (E1), DMN participation (E2),
  brain–behaviour correlations within users (E3) and in the full sample
  (E4), transmodal–unimodal FC (E5), thalamic nuclei (E6).

Registered sensitivity analyses: meditation hours as an added covariate,
Schaefer 400 and Power 264 instead of Schaefer 200, the influential-observation
check, and the motion-path variants of the table below.

## Status

Complete for the preprint. Preprocessing and motion QC (§4.1), the
confirmatory analyses H1–H4 (§3) with permutation tests, Bayes factors and
equivalence tests, the registered robustness (Schaefer 400, Power 264) and
sensitivity analyses, the H3 seed-to-voxel maps, and the exploratory
analyses E1–E6 are implemented and run. Additions beyond the registration
(decisions 009–017) and the one registered analysis that could not be run
(stratification by primary substance) are listed in `docs/deviations.md`.

Results: `docs/analysis_log.md` (dated entries, newest first). Analysis
choices: `docs/decisions/`.

## Input data

The pipeline starts from fMRIPrep 24.0.1 derivatives of the resting-state
run (MNI152NLin2009cAsym, native 3 mm resolution). They are not in this
repository; the resting-state images are available from the authors on
reasonable request. The behavioural table used in E3–E4 and Table 1
(`participants_data_final.csv`) is public on OSF (https://osf.io/46gmu).
Paths to both are set in `config/config.yaml`. What the derivatives record
about the fMRIPrep run is summarised in `docs/fmriprep/`.

A full rerun needs a third input: the original study's scheduling sheet
(`subjects.source_xlsx`, not public), from which
`scripts/00_setup/01_make_participants_tsv.py` builds the gitignored
`config/participants.tsv` (group, age and sex per participant;
`docs/data_dictionary.md`, decision 007). Without the derivatives and the
sheet, every number and table of the article can still be rebuilt from the
derived-data deposit (`make deposit` with `--with-participants`, below).

## Running the analysis

```bash
conda env create -f environment.yml
conda activate psychedelics-rs-fc
pip install -e ".[dev]"
cp config/config.template.yaml config/config.yaml   # fill in your local paths
make test                                            # unit tests and lint
make all                                             # full preregistered pipeline
make robustness wholebrain                           # Schaefer 400 / Power 264; seed-to-voxel maps
make exploratory                                     # E1-E6
make sensitivity                                     # motion-path variants (config/variants/)
make kernel notebooks                                # results notebooks and figures
```

Scripts in `scripts/` are numbered in run order and grouped by stage
(`00_setup`, `10_preprocessing`, `20_fc`, `30_qc`, `40_confirmatory`,
`50_exploratory`, `60_reporting`, `70_deposit`); `make qc-plots` adds optional
visual QC. The sensitivity variants (`config/variants/*.yaml`) inherit
`config/config.yaml` and change only the FD threshold, the exclusion list,
the output folder and, where a run reuses another run's denoising, the
upstream folder (decisions 011, 017; table below). `environment.lock.yml`
records the exact package versions used for the reported results (a conda
export from macOS arm64); `constraints.txt` pins the same Python package versions for a pip install on
any platform (`pip install -c constraints.txt -e ".[dev]"`), and the
continuous integration tests run with them; to match the reported numbers,
use one of these two rather than `environment.yml` alone. Setup details and
conventions: `CONTRIBUTING.md`.

A full run (`make all robustness wholebrain exploratory`) takes about 2 h on
an Apple M1 Pro (16 GB); each of the two variants that denoise on their own
(`fd05`, `fd02`) about 1.5 h. Disk: about 20 GB for the primary outputs and
16–19 GB for each self-denoising variant, most of it the denoised 4D data in
`cleaned/`, which scripts 20, 22, 35 and 44 read and script 11 regenerates.
The per-subject scripts (10, 11, 20, 21, 22) take `--subject sub-01` to run
one participant.

## Layout

```
scripts/                one folder per stage; a script's two-digit number is the stage (tens)
                        and its place in the stage (units), so `ls` shows the run order
  00_setup/             participant table, OSF registration export, variant links, input
                        manifest; trimming a fresh fMRIPrep download (not part of make all)
  10_preprocessing/     confound regression; scrubbing and band-pass
  20_fc/                parcel and seed timeseries, FC matrices
  30_qc/                motion summary, QC-FC, group matching, effective DOF; optional plots
  40_confirmatory/      H1–H4, whole-brain maps, sensitivity checks — locked (CONTRIBUTING §4)
  50_exploratory/       E1–E6
  60_reporting/         values the manuscript reports: Table 1, power, motion path,
                        Cohen's d per H3 target, largest residual per test
  70_deposit/           derived-data deposit
src/psychedelics_rs_fc/ the library: config, io, registered, confounds, denoise, parcellation, fc,
                        qc, seeds, network, graph, stats, participants, report, plotting, schematic,
                        provenance, manifest, deposit
tests/                  pytest unit tests of the library
notebooks/              results as in the manuscript (00–11); archive/: the earlier QC review
reports/                figures written by the notebooks
manuscript/             article and SI (REVTeX); numbers and tables generated from outputs*/
preregistration/        registered OSF text (authoritative), the working amendment and its PDF
config/                 config.template.yaml and variants/; config.yaml and participants.tsv are local
docs/                   analysis log, decisions, deviations, data dictionary, naming and style
                        guides, fMRIPrep notes, input manifest
outputs/, outputs_*/    pipeline outputs, primary and variants — never committed
```

## Sensitivity variants

Each variant is a config in `config/variants/` that inherits `config/config.yaml`
and writes to its own folder next to `outputs/`. Three of them reuse the
denoising and FC of another run through relative links (`paths.upstream`);
`tpl2009c` reuses only the denoising (`paths.upstream_folders`).

| Folder | Config | FD (mm) | Excluded | N (users / non-users) | Denoising, FC | Make target | In the article | Decision |
|---|---|---|---|---|---|---|---|---|
| `outputs/` | `config/config.yaml` | 0.3 | > 30 % rule only | 64 (32 / 32) | own | `all robustness wholebrain exploratory` | primary analysis; robustness atlases under `confirmatory/h{3,4}_*/robustness/` | 011 |
| `outputs_n67/` | `n67.yaml` | 0.5 | none | 67 (33 / 34) | links to `outputs_fd05/` | `sensitivity-n67` | motion path (first pass); Tables S9–S11, Fig. S7 | 011 |
| `outputs_fd05/` | `fd05.yaml` | 0.5 | decision 009 list | 62 (30 / 32) | own | `sensitivity-fd05` | Tables S9–S11, Fig. S7 | 009, 011 |
| `outputs_fd03/` | `fd03.yaml` | 0.3 | decision 009 list | 62 (30 / 32) | links to `outputs/` | `sensitivity-fd03` | Tables S9–S11 | 009, 011 |
| `outputs_fd02/` | `fd02.yaml` | 0.2 | > 30 % rule only (10) | 57 (28 / 29) | own | `sensitivity-fd02` | motion path only (Table S4); no hypothesis tests | 011 |
| `outputs_nosdc/` | `nosdc.yaml` | 0.3 | sub-60, sub-61 (no distortion correction) | 62 (30 / 32) | links to `outputs/` | `sensitivity-nosdc` | Tables S9–S11, Fig. S7 | 017 |
| `outputs_tpl2009c/` | `tpl2009c.yaml` | 0.3 | > 30 % rule only | 64 (32 / 32) | denoising linked to `outputs/`, FC own (atlases in MNI152NLin2009cAsym) | `sensitivity-tpl2009c` | Tables S9–S11, Fig. S7; overlap Table S12 | 019 |
| `outputs_nonsteady/` | `nonsteady.yaml` | 0.3 | > 30 % rule only | 64 (32 / 32) | own (one regressor per non-steady-state volume) | `sensitivity-nonsteady` | Tables S9–S11, Fig. S7 | 020 |

`outputs_fd05/` was the primary run until 2026-10-30; log entries before
that date that say `outputs/` refer to it (decision 011).

## Reproduce the paper

Run in this order: `make all robustness wholebrain exploratory sensitivity`,
then `make kernel notebooks`, and in `manuscript/` `make si-tables numbers`
and `make` (the build reads the figures from `reports/figures/`). Where each
item of the article comes from:

| Article | Written by | Make target |
|---|---|---|
| Figures 1–3 | `notebooks/00_figures_main.ipynb` → `reports/figures/fig-00a`, `fig-00b`, `fig-00c` (Fig. 3b reads `outputs/reporting/h3_target_effects.tsv`, from `scripts/60_reporting/63`) | `all`, `notebooks` |
| Table 1 | `scripts/60_reporting/60_sample_characteristics.py` → `outputs/reporting/sample_characteristics.tsv` → `manuscript/tables/sample.tex` | `all`, `si-tables` in `manuscript/` |
| Table 2 (all confirmatory tests) | `scripts/40_confirmatory/40–43` → `outputs/confirmatory/*/group_*_stats.tsv` → `manuscript/tables/confirmatory.tex` | `all`, `si-tables` in `manuscript/` |
| Table 3 (deviations) | `docs/deviations.md` | — |
| Fig. S1 (motion QC path) | `notebooks/02_motion_qc.ipynb` → `fig-02` | `notebooks` (after `sensitivity`) |
| Figs. S2–S5 (H1–H4) | `notebooks/03`–`06` → `fig-03` … `fig-06` | `notebooks` |
| Fig. S6 (H3 seed-to-voxel map) | `notebooks/05` → `fig-05c`, maps from `scripts/40_confirmatory/44` | `wholebrain`, `notebooks` |
| Fig. S7 (sensitivity and robustness) | `notebooks/07_sensitivity.ipynb` → `fig-07` | `robustness`, `sensitivity`, `notebooks` |
| Figs. S8–S12 (E1–E6) | `notebooks/08`–`11` → `fig-08` … `fig-11` | `exploratory`, `notebooks` |
| Supplementary tables | `manuscript/supplement/make_tables.py` → `manuscript/supplement/tables/`, from `outputs/` and the variant folders `outputs_*/` (Cohen's d per H3 target and the largest residual per test: `scripts/60_reporting/63`, `64` → `outputs/reporting/`) | `all`, `si-tables` in `manuscript/` |
| Numbers in Results, Discussion, Methods and the SI text | `manuscript/make_numbers.py` → `manuscript/numbers.tex`, from `outputs*/` (power, the motion path, per-target d and residuals: `scripts/60_reporting/61`–`64`); `manuscript/check_numbers.py` finds any result typed by hand | `all`, then `numbers` and `check-numbers` in `manuscript/` |
| The article (main.pdf, supplement.pdf) | `manuscript/` (REVTeX), figures read from `reports/figures/` | `make` in `manuscript/` |


## Provenance of the outputs

Each make stage ends by adding an entry to `provenance.json` in the outputs
folder of the active config: the commit (and whether tracked files had local
changes), the time, the Python and package versions, and the config files
with their checksums. The outputs behind the preprint were produced before
this record existed; their runs are dated in `docs/analysis_log.md`. On
2026-11-07 the whole pipeline was re-run from the fMRIPrep derivatives into
a fresh folder: 2,593 result files identical to the reported ones, the
variants identical, `participants.tsv` rebuilt byte-identical
(`docs/analysis_log.md`, entry of 2026-11-07).

## Checking a copy of the data

`docs/input_manifest.tsv` lists every input file of the reported results
(fMRIPrep outputs, behavioural table, participant sheet, E6 atlases) with its
size and SHA-256 checksum, relative to the folders set in
`config/config.yaml`. With the data in place, `make check-inputs` confirms
that a copy is identical to the one behind the article.

## Derived data

`make deposit` copies the participant-level connectivity (parcel and seed
matrices) and every group-level table and map of the primary analysis, with
the tables of the sensitivity variants, into `deposit/` (not committed), in
the layout of this repository, with a README, a checksum manifest and a zip
archive. The files that state each participant's group, age or sex are added
only with `make deposit DEPOSIT_FLAGS=--with-participants`; given that
folder, `manuscript/make_numbers.py` and `manuscript/supplement/make_tables.py`
rebuild every number and table of the article. Nothing is uploaded.

## Atlases

The Schaefer (2018) and Harvard–Oxford atlases and the Power (2011)
coordinates are fetched by nilearn.
The two subcortical atlases used in E6 are not redistributed here; place them
in the folder set as `paths.atlases` in `config/config.yaml`:

- `saranathan2021/`: thalamic nuclei atlas of Saranathan et al. (2021,
  *Scientific Data*, https://doi.org/10.1038/s41597-021-01062-y), MNI
  maximum-probability maps of the left and right thalamus
  (`Atlas-Thalamus_space-MNI_hemi-{left,right}_label-AllNuclei_desc-MaxProb.nii.gz`).
  Restricted access on Zenodo (https://doi.org/10.5281/zenodo.5499504,
  version 4.3); the authors grant access on request.
- `tian2020/`: Melbourne Subcortex Atlas of Tian et al. (2020, *Nature
  Neuroscience*, https://doi.org/10.1038/s41593-020-00711-6), scale S3, 3T,
  MNI152NLin2009cAsym (`Tian_Subcortex_S3_3T_2009cAsym.nii.gz`,
  `Tian_Subcortex_S3_3T_label.txt`), from https://github.com/yetianmed/subcortex.

## Results notebooks

`notebooks/00` draws the main-text figures (study design, all confirmatory
tests); `notebooks/01–11` present every result as in the manuscript: sample, motion
QC, H1–H4, sensitivity analyses and the exploratory analyses E1–E6. They only
read what the scripts wrote to `outputs/` and the variant folders `outputs_*/`
(nothing is recomputed), run in
about two and a half minutes on an Apple M1 Pro (`make notebooks`, after
`make kernel` once) and write the figures to `reports/figures/` (SVG, PNG,
PDF; byte-identical on every run, the make target fixes `PYTHONHASHSEED`);
the tables are shown in the notebooks and come from `outputs/`.
The executed notebooks are committed, so the results can be read on GitHub
without running anything.

## Documentation

- `docs/analysis_log.md` — a dated entry for every result that feeds the paper, newest first
- `docs/decisions/` — one note per analysis choice (001–018); `docs/deviations.md` — every
  departure from or addition to the registered text
- `docs/data_dictionary.md` — columns of the inputs and of the output tables
- `docs/naming.md`, `docs/style.md` — file names and code style; `CONTRIBUTING.md` — setup,
  branches, the confirmatory lock
- `docs/fmriprep/` — what the derivatives record about the fMRIPrep run;
  `docs/input_manifest.tsv` — checksums of the inputs; `docs/audit_2026-10-29.md` — a
  historical code audit
- `preregistration/README.md` — the three preregistration files; `manuscript/README.md` —
  building the article

## Licence and citation

MIT (`LICENSE`). To cite the findings, cite the preprint
(https://doi.org/10.64898/2026.12.02.770749). To cite the code, see
`CITATION.cff`; version 1.0 is archived on Zenodo,
https://doi.org/10.5281/zenodo.24748474.

## Contact

Karolina Finc, finc@umk.pl
