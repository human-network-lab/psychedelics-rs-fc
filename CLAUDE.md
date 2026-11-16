# psychedelics-rs-fc — Claude instructions

## Project context

Resting-state fMRI functional connectivity analysis comparing naturalistic psychedelic
users (N=33) vs non-users (N=34) from Orłowski et al. (2026, Human Brain Mapping);
primary analysis N=64 after the preregistered motion rule (docs/decisions/011).
Preregistration amendment: https://osf.io/28mjc (amends https://doi.org/10.17605/OSF.IO/CQUJR);
registered text: `preregistration/osf_28mjc_registered.md` (authoritative); deviations: `docs/deviations.md`

## Repo structure

```
scripts/                numbered in run order; folders are stages (see Makefile)
  00_setup/             participant table, OSF export, variant links, input manifest, trimming
  10_preprocessing/     confound regression, scrubbing, band-pass
  20_fc/                parcel and seed timeseries, FC matrices
  30_qc/                motion QC, QC-FC, group matching, effective DOF (+ optional plots 35–38)
  40_confirmatory/      H1–H4 (40–43), whole-brain maps (44), sensitivity checks (45–46) — locked
  50_exploratory/       E1–E6 (exploratory)
  60_reporting/         values the manuscript reports (Table 1, power, motion path,
                        Cohen's d per H3 target, largest residual per test)
  70_deposit/           derived-data deposit (make deposit)
src/psychedelics_rs_fc/ reusable library (config, io, registered, confounds, denoise, parcellation,
                        fc, qc, seeds, network, graph, stats, participants, report, plotting,
                        schematic, provenance, manifest, deposit)
notebooks/              results as in the manuscript (00-11; archive/: earlier QC review)
reports/                figures and tables written by the notebooks
tests/                  pytest unit tests
docs/decisions/         analysis decision log
config/                 config.template.yaml and variants/; config.yaml and participants.tsv are local
manuscript/             article and SI (REVTeX), numbers and tables generated from outputs
preregistration/        registered OSF text (authoritative) and the working amendment
outputs/, outputs_*/    pipeline outputs, primary and variants — never committed
```

## Data

fMRIPrep 24.0.1 derivatives only (no raw BIDS in this repo).
Data lives at the path defined in `config/config.yaml` → `paths.fmriprep`.
Never commit data files. Never hardcode absolute paths.

## Tech stack

- Language: Python 3.11
- Environment: `conda env create -f environment.yml` → activate `psychedelics-rs-fc`
- Run: `make all` (order and stages in `Makefile`)
- Tests and lint: `make test` (`ruff check`, `ruff format --check`, `pytest`)

## Code style

Defined in `docs/style.md`. Summary:
- Format + lint with `ruff` (88-char lines, double quotes, ruff-ordered imports)
- NumPy-style docstring + type hints on every `src/` function (`x | None`, not `Optional`)
- Functions are `snake_case`, verb-first, short and single-purpose; fail loudly with `raise`
- No hardcoded paths; no f-string filenames — use `make_filename` from `io.py`
- Shared plumbing lives in the library once: cohort `participants.load_cohort`, registered
  covariates/families/tails `registered.py`, tables `io.read_*` / `io.write_table`,
  statistics settings `config.stats_settings`; scripts import the installed package (no `sys.path`)
- Prefer maintained libraries over reimplementing

## Naming conventions

Defined in `docs/naming.md`. Summary:
- Subjects: `sub-[NNN]` (3-digit zero-padded, e.g. `sub-007`)
- Groups: `group-users`, `group-nonusers`
- Task: `task-rest` (resting-state only)
- Atlas: `schaefer200-17networks`, `schaefer200-7networks`, `schaefer400-17networks`, `power264`
- Seeds: `amygdala`, `dACC`, `DLPFC`, `mPFC`, `PCC`, `caudate`, `putamen`, `thalamus`, `vTHA`, `dTHA`
- Metric: `pearson`
- FC matrices: `sub-[NNN]_task-rest_atlas-[name]_metric-pearson_fc.tsv`
- All filename construction via `src/psychedelics_rs_fc/io.py:make_filename` — no f-strings in scripts

## Workflow rules

- One branch per issue: `feat/issue-42-short-description`
- PRs require passing tests + ruff + one reviewer approval before merge
- Do not push to `main` directly
- Results going into the paper → `reports/figures/` + entry in `docs/analysis_log.md`

## Confirmatory hypothesis lock

Scripts in `scripts/40_confirmatory/` (40–46) implement the registered analyses: 40–43 H1–H4
exactly as preregistered, 44 the whole-brain maps (decision 012), 45–46 the registered
sensitivity checks. Do NOT modify their statistical logic without a PI decision documented
in `docs/decisions/`.

## For Claude

When helping in this repo:
- Follow naming conventions in `docs/naming.md` strictly — always use `make_filename` and the readers/writers of `src/psychedelics_rs_fc/io.py`
- Prefer established libraries (nilearn, pingouin, statsmodels, bctpy, scipy)
- Write tests in `tests/` for any new `src/` function
- Do not delete or overwrite existing result files without confirmation
- Flag any hardcoded paths as a bug immediately
- Confirmatory scripts are locked to the preregistration — flag any proposed change
