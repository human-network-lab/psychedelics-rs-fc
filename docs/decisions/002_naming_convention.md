# 002 — File naming convention

**Date:** set up with the repository scaffold (2026-05-04); recorded here
2026-10-30.

## Decision

Every derived file follows the BIDS-inspired convention in
`docs/naming.md` (entities `sub-`, `task-`, `atlas-`, `seed-`, `metric-`,
`desc-`, then a suffix) and is built with `io.make_filename`, never with
an f-string in a script. fMRIPrep derivatives keep their own names.

## Status: not part of the preregistration

## Known inconsistency (open)

Two subject-ID formats coexist:

- `sub-01` (two digits): fMRIPrep folders, `config/participants.tsv`,
  `subjects.exclude`, the per-subject `group_desc-h*_values.tsv` tables;
- `sub-001` (three digits, as `docs/naming.md` specifies): every filename
  built by `make_filename`, which zero-pads to three digits.

It works because `make_filename` converts, but scripts that read both
worlds translate IDs on their own. Unifying on one format with a single
conversion function is a repository-hygiene task; the choice of format is
open.
