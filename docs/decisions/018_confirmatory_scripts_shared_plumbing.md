# 018 — Shape of the confirmatory scripts: shared plumbing, byte-identical outputs

**Date:** 2026-11-16, after the repository review of 15 November (packages A
and B merged as PRs #32 and #33).

## Decision

The scripts in `scripts/40_confirmatory/` (40–46) change shape, not logic.
What every analysis script shared now comes from the library once: the
cohort (`participants.load_cohort`), the reading of derivatives and the
writing of result tables (`io.read_fc`, `read_timeseries`, `read_seed_fc`,
`read_values`, `write_table`), the registered covariates, families and tails
(`registered.py`), and the config's statistics settings
(`config.stats_settings`, unpacked into `compare_groups` / `compare_family`).
The statistical functions in `stats.py`, their arguments and
`influential_subjects` are unchanged. The lock in CLAUDE.md and
`docs/style.md` §7 stays as it is; this note is the record of the one shape
change, and the condition under which it was accepted: every file the
scripts write is byte-identical before and after.

## Why

Before, twelve analysis scripts opened with the same five-line cohort block,
three QC scripts had their own copies of the cohort rule (one without the
flagged-volume rule), the covariates were defined in thirteen files, the
H1–H4 families and the H4a/b tails in three, and three `compare_*` calls
passed eight positional arguments. A change in one copy would not have been
noticed by the others. One definition each is easier to read and to check
against the registered text.

## Check

- Every TSV the touched scripts write (`outputs/qc`, `outputs/confirmatory`
  with its robustness and sensitivity folders, `outputs/exploratory`,
  `outputs/reporting`: 83 files) was checksummed (SHA-256) before the change.
  After it, scripts 30, 31, 32, 40–43 (primary, Schaefer 400 and Power 264),
  45, 46, 50–55 and 60–64 were re-run on the primary config and the
  checksums compared: all 83 identical, same file list.
- `manuscript/numbers.tex`, Tables 1–2 and the SI tables (18 files): byte-identical after `make si-tables numbers`,
  `check_numbers` 105 values.
- Script 44 (whole-brain maps) changes only its imports and the cohort line;
  it was not re-run (hours of permutations); its import was checked.
- 189 unit tests, among them new ones for `load_cohort`,
  `load_cohort_values`, the readers and writers, `stats_settings` and
  `registered.py`.

## What changed in 40–46

| Script | Change |
|---|---|
| 40–43 | cohort via `load_cohort`; `read_fc` / `read_timeseries` / `read_seed_fc`; `write_table`; folder and outcomes from `registered.FAMILIES`; `compare_family(..., **stats_settings(config))`; the local `family()` closures of 41–43 gone (43 keeps `with_bf01`) |
| 44 | cohort via `load_cohort`; covariates and seeds from `registered.py` |
| 45 | cohort with the questionnaire via `load_cohort(config, behaviour=True)`; families and tails from `registered.py`; keyword settings |
| 46 | cohort via `load_cohort`; families and tails from `registered.py`; `read_values` / `write_table`; keyword settings; `influential_subjects` and the 3.5 threshold untouched |
| all | no `sys.path.insert`: the installed package (`pip install -e .`, as README, CONTRIBUTING and CI say) is the one route |
