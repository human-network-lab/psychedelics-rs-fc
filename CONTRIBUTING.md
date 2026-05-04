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

## 5. Coding standards

- New functions in `src/` → matching test in `tests/`
- No hardcoded paths — all paths via `config/config.yaml`
- No data files committed (`.gitignore` covers common formats)
- `notebooks/` = exploration only; clean up into `src/` before a PR
- Follow naming conventions in `docs/naming.md` strictly

## 6. Using Claude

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

## 7. Questions and communication

- Conceptual / design questions → GitHub Discussion
- Blockers on an issue → comment on the issue and tag `@kfinc`
- Urgent → karolinafinc@gmail.com
