# Contributing to psychedelics-rs-fc

## 1. Setup

```bash
git clone https://github.com/human-network-lab/psychedelics-rs-fc.git
cd psychedelics-rs-fc
conda env create -f environment.yml                 # exact versions: see README
conda activate psychedelics-rs-fc
pip install -e ".[dev]"                             # the scripts import the installed package
cp config/config.template.yaml config/config.yaml   # fill in your local data paths
make kernel                                         # Jupyter kernel for the notebooks
make test                                           # should pass before you touch anything
```

What the pipeline needs as input, how long a run takes, what each stage
writes and where the article reads each result: `README.md`. The layout is
the tree there; the run order is the header of the `Makefile`.

## 2. Finding work

Check the **Issues** tab; issues labelled `good first issue` are the right
starting point. Assign yourself before beginning, and open an issue to
discuss anything new before coding.

## 3. Branch and PR workflow

```bash
git checkout -b feat/short-description     # or docs/, fix/
# do the work
git push -u origin feat/short-description
# open a PR; link the issue with "Closes #N" when there is one
```

PRs require `make test` passing (`ruff check`, `ruff format --check`,
`pytest`; CI runs the same plus `python manuscript/check_numbers.py`) and
one approval from a collaborator (or the PI for analysis decisions).

## 4. The confirmatory lock

**The scripts in `scripts/40_confirmatory/` (40–46) are locked to the
preregistration:** 40–43 implement H1–H4, 44 the registered whole-brain maps
(decision 012), 45–46 the registered sensitivity checks. Any change to their
statistical logic requires a PI decision and a new entry in
`docs/decisions/`; a change of shape only is accepted when every file the
scripts write is byte-identical before and after (decision 018).

## 5. Code and names

- Code style (ruff, docstrings, function anatomy, libraries first): `docs/style.md`.
- Names of files, subjects, atlases, seeds and outputs: `docs/naming.md`.
- Columns of the inputs and outputs: `docs/data_dictionary.md`.
- Shared plumbing comes from the library, once: the cohort from
  `participants.load_cohort`, the registered covariates, families and tails
  from `registered.py`, tables through `io.read_*` / `io.write_table`, the
  statistics settings through `config.stats_settings`.
- A new function in `src/` gets a test in `tests/`; a result going into the
  paper gets an entry in `docs/analysis_log.md`.
- No data files are committed (`.gitignore`); `config/config.yaml` and
  `config/participants.tsv` are local.

## 6. Using Claude

Claude Code (`npm install -g @anthropic-ai/claude-code`, then `claude` from
the repo root) reads `CLAUDE.md` and knows the conventions. Good for
boilerplate, debugging, tests and explaining unfamiliar functions; not a
substitute for understanding what you run, reviewing your own output, or an
analysis decision without the PI.

## 7. Questions

- Conceptual or design questions → open an issue
- Blockers on an issue → comment on it and tag `@kfinc`
- Urgent → karolinafinc@gmail.com
