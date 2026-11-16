# psychedelics-rs-fc — Claude instructions

## Project context

Resting-state fMRI functional connectivity in naturalistic psychedelic users (N=33) vs
non-users (N=34), from Orłowski et al. (2026, *Human Brain Mapping*); primary analysis N=64
after the preregistered motion rule (docs/decisions/011). The registered OSF text
(`preregistration/osf_28mjc_registered.md`) is the preregistration; deviations and additions
are listed in `docs/deviations.md`.

## Where the rules live

- Layout, inputs, how to run, what each stage writes and where the article reads each result:
  `README.md`. The run order is the header of the `Makefile`.
- Setup, branches, PRs and the confirmatory lock: `CONTRIBUTING.md`.
- Code style (ruff, docstrings, function anatomy, libraries first): `docs/style.md`.
- Names of files, subjects, atlases, seeds and outputs: `docs/naming.md`.
- Columns of the inputs and outputs: `docs/data_dictionary.md`.
- Analysis choices: `docs/decisions/`; results that feed the paper: `docs/analysis_log.md`.

Run: `make all`. Tests and lint: `make test`.

## Data

fMRIPrep 24.0.1 derivatives only, at the path set in `config/config.yaml` (`paths.fmriprep`);
the config and `config/participants.tsv` are local, not committed. Never commit data files.
Never hardcode an absolute path.

## For Claude

- Shared plumbing comes from the library, once: the cohort from `participants.load_cohort`,
  the registered covariates, families and tails from `registered.py`, tables through
  `io.read_*` / `io.write_table`, the statistics settings through `config.stats_settings`.
- `scripts/40_confirmatory/` (40–46) is locked to the preregistration: flag any proposed
  change to its statistical logic, which needs a PI decision in `docs/decisions/`; a change
  of shape only is accepted when every output file stays byte-identical (decision 018).
- Do not delete or overwrite existing result files without confirmation.
- Flag any hardcoded path as a bug.
- A new `src/` function gets a test in `tests/`; a result going into the paper gets an entry
  in `docs/analysis_log.md`.
