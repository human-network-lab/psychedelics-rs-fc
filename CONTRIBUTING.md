# Contributing to psychedelics-rs-fc

## 1. Setup

```bash
git clone https://github.com/human-network-lab/psychedelics-rs-fc.git
cd psychedelics-rs-fc
conda env create -f environment.yml
conda activate psychedelics-rs-fc
pip install -e ".[dev]"
cp config/config.template.yaml config/config.yaml   # fill in your local data paths
make kernel                                          # Jupyter kernel for the notebooks
make test                                            # should pass before you touch anything
```

## 2. Finding work

Check the **Issues** tab. Issues labelled `good first issue` are the right starting point.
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
- `make test` passing (`ruff check`, `ruff format --check`, `pytest`; CI runs the same,
  plus `python manuscript/check_numbers.py`)
- one approval from a collaborator (or PI for analysis decisions)

## 4. Repo structure

```
scripts/
  00_setup/          00–09  participant table, OSF registration export, upstream
                            links for variants, input manifest; optional fMRIPrep trimming
  10_preprocessing/  10–19  confound regression, scrubbing, band-pass
  20_fc/             20–29  parcel and seed timeseries, FC matrices
  30_qc/             30–39  motion QC, QC-FC, group matching, effective DOF; 35–38 optional plots
  40_confirmatory/   40–49  H1–H4 (40–43), whole-brain maps (44), sensitivity checks (45–46)
  50_exploratory/    50–59  E1–E6 (hypothesis-generating)
  60_reporting/      60–69  values the manuscript reports (Table 1, power, motion path,
                            Cohen's d per H3 target, largest residual per test)
  70_deposit/        70–79  derived-data deposit (make deposit)
src/psychedelics_rs_fc/      reusable library functions (fc, qc, stats, seeds, …)
notebooks/                   results notebooks 00-11 (read outputs/, write reports/)
tests/                    pytest unit tests for all src/ functions
docs/decisions/           one file per non-trivial analysis choice
manuscript/               the article and SI (REVTeX); see manuscript/README.md
```

**The scripts in `40_confirmatory/` (40–46) are locked to the preregistration:**
40–43 implement H1–H4, 44 the registered whole-brain maps (decision 012), 45–46
the registered sensitivity checks. Any change to their statistical logic
requires a PI decision and a new entry in `docs/decisions/`.

## 5. Pipeline execution order

Script numbers are the run order and the folders are stages, so a full run
is the scripts in numeric order. The `Makefile` encodes it:

```bash
make all          # 01 -> 10-11 -> 20-22 -> 30-33 -> 40-43, 45-46 -> 60-64
make robustness   # H3-H4 with Schaefer 400 and Power 264 (§4.2)
make wholebrain   # 44, H3 seed-to-voxel maps (descriptive)
make exploratory  # 50-55 (54 before 52-53, decision 016)
make sensitivity  # the variants in config/variants/ (table in README)
make qc-plots     # 35-38, optional visual QC
```

The full list of targets is the header of the `Makefile`.

Each target uses the config in `config/config.yaml`, or the one named in
`PSYCHEDELICS_RS_FC_CONFIG` (sensitivity variants, `docs/decisions/011`).
`00_trim_fmriprep_output.py` is not part of `make all`: it deletes files from
a fresh fMRIPrep download and needs the folder and `--execute` explicitly.

**`01_make_participants_tsv.py`** builds `config/participants.tsv` (group,
age, sex per subject) from the raw scheduling spreadsheet at
`subjects.source_xlsx` in `config.yaml` — that spreadsheet is one row per
time slot, not a clean participant table, so don't hand-edit the sheet or the
resulting `.tsv`; re-run the script instead if the source data changes. See
`docs/data_dictionary.md` for the cleaning rules and
`docs/decisions/007_participant_exclusions.md` for why 2 of the 69 scheduled
subjects (`sub-54`, `sub-64`) are dropped, leaving N=67 (the motion rule then
gives the primary N=64, `docs/decisions/011`).
This step has to run before `32_motion_match_groups.py`, which needs group
labels for the between-group motion comparison.

## 6. Coding standards

- Format and lint with `ruff` — `ruff format` then `ruff check` before a PR
- NumPy-style docstring + type hints on every `src/` function
- New functions in `src/` → matching test in `tests/`
- No hardcoded paths — all paths via `config/config.yaml`
- No f-string filenames — build them with `make_filename` (`src/psychedelics_rs_fc/io.py`)
- Shared plumbing comes from the library, once: the cohort from `participants.load_cohort`, the registered covariates, families and tails from `registered.py`, tables through `io.read_*` / `io.write_table`, the statistics settings through `config.stats_settings`; scripts import the installed package (`pip install -e .`), no `sys.path` lines
- No data files committed (`.gitignore` covers common formats)
- `notebooks/00-11` present results only (they read `outputs/`); exploration goes in `notebooks/exploration/`, reusable code into `src/` before a PR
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

- Conceptual / design questions → open an issue
- Blockers on an issue → comment on the issue and tag `@kfinc`
- Urgent → karolinafinc@gmail.com
