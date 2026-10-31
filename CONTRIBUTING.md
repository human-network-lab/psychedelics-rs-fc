# Contributing to psychedelics-rs-fc

## 1. Setup

```bash
git clone https://github.com/kfinc/psychedelics-rs-fc.git
cd psychedelics-rs-fc
conda env create -f environment.yml
conda activate psychedelics-rs-fc
pip install -e .
cp config/config.template.yaml config/config.yaml   # fill in your local data path
./setup_symlinks.sh local                            # creates data/ symlinks
pytest tests/                                        # should pass before you touch anything
```

## 2. Finding work

Check the **Issues** tab. Issues labelled `good-first-issue` are the right starting point.
Assign yourself to an issue before beginning — no duplicated effort.
Want to propose something new? Open an issue and discuss before coding.

## 3. Branch and PR workflow

```bash
git checkout -b feat/issue-[N]-short-description
# do the work
git push -u origin feat/issue-[N]-short-description
# open a PR; link the issue with "Closes #N" in the PR description
```

PRs require:
- `pytest tests/` passing
- `ruff check src/` passing
- one approval from a collaborator (or PI for analysis decisions)

## 4. Repo structure

```
scripts/
  setup/          00–09  data validation, subject lists
  preprocessing/  10–19  confound regression, scrubbing
  qc/             20–29  motion QC, QC-FC, group matching
  fc/             30–39  parcellation, FC matrices, seed timeseries
  confirmatory/   40–49  H1–H4 (preregistered — do not modify without PI approval)
  exploratory/    50–59  E1–E6 (hypothesis-generating)
  figures/        60–69  publication figures
src/psychedelics_rs_fc/   reusable library functions (fc, qc, stats, seeds, …)
notebooks/                narrative and QC exploration
tests/                    pytest unit tests for all src/ functions
docs/decisions/           one file per non-trivial analysis choice
```

**Confirmatory scripts (40–49) are locked to the preregistration.**
Any change to their logic requires a PI decision and a new entry in `docs/decisions/`.

## 5. Pipeline execution order

The folder number ranges above (00–09, 10–19, 20–29, ...) group scripts by
*stage*, not by run order — some scripts in a later-numbered folder are
inputs to scripts in an earlier-numbered one (e.g. `qc/21_qcfc_correlation.py`
needs FC matrices from `fc/31_fc_matrix.py`). Running scripts in plain
numeric/folder order will fail partway through. The actual dependency order,
for a full run from a fresh fMRIPrep derivatives folder:

```
scripts/setup/01_make_participants_tsv.py
scripts/preprocessing/trim_fmriprep_output.py       # optional — saves disk
scripts/preprocessing/10_confound_regression.py
scripts/preprocessing/11_scrub_and_bandpass.py
scripts/preprocessing/12_plot_denoising_diagnostics.py   # optional — visual QC
scripts/fc/30_parcel_timeseries.py
scripts/fc/31_fc_matrix.py
scripts/qc/20_motion_summary.py
scripts/qc/21_qcfc_correlation.py
scripts/qc/23_plot_qcfc_diagnostics.py               # optional — visual QC
scripts/qc/22_motion_match_groups.py
```

**`01_make_participants_tsv.py`** builds `config/participants.tsv` (group,
age, sex per subject) from the raw scheduling spreadsheet at
`subjects.source_xlsx` in `config.yaml` — that spreadsheet is one row per
time slot, not a clean participant table, so don't hand-edit the sheet or the
resulting `.tsv`; re-run the script instead if the source data changes. See
`docs/data_dictionary.md` for the cleaning rules and
`docs/decisions/007_participant_exclusions.md` for why 2 of the 69 scheduled
subjects (`sub-54`, `sub-64`) are dropped, leaving the N=67 analysis sample.
This step has to run before `22_motion_match_groups.py`, which needs group
labels for the between-group motion comparison.

Confirmatory (`40–49`) and exploratory (`50–59`) scripts run after this,
once `scripts/fc/32_seed_timeseries.py` (seed-based FC, not yet built) also
exists for the scripts that need seed FC rather than the full FC matrix.

## 6. Coding standards

- Format and lint with `ruff` — `ruff format` then `ruff check` before a PR
- NumPy-style docstring + type hints on every `src/` function
- New functions in `src/` → matching test in `tests/`
- No hardcoded paths — all paths via `config/config.yaml`
- No f-string filenames — build them with `make_filename` (`src/psychedelics_rs_fc/io.py`)
- No data files committed (`.gitignore` covers common formats)
- `notebooks/` = exploration only; clean up into `src/` before a PR
- Follow naming conventions in `docs/naming.md` strictly

Full code style guide (function anatomy, docstrings, line length): `docs/style.md`.

## 7. Using Claude

We use Claude Code as a shared coding assistant. Setup:

```bash
npm install -g @anthropic-ai/claude-code   # install once
claude                                      # run from repo root
```

Running from the repo root means Claude picks up `CLAUDE.md` automatically
and already knows the project conventions.

Good uses: writing boilerplate, debugging, generating tests, explaining unfamiliar functions.
Not a substitute for: understanding what you run, reviewing your own output, making
analysis decisions without discussing with the PI.

## 8. Questions and communication

- Conceptual / design questions → GitHub Discussion
- Blockers on an issue → comment on the issue and tag `@kfinc`
- Urgent → karolinafinc@gmail.com
