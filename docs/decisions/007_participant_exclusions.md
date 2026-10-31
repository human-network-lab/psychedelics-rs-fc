# 007 — Participant exclusions: sub-54, sub-64

## Decision

`sub-54` and `sub-64` are excluded from the analysis sample. Neither has
fMRIPrep derivatives, and neither appears in `config/participants.tsv`
(both are dropped automatically by `scripts/00_setup/01_make_participants_tsv.py`
when cleaning the raw scheduling sheet).

## Source

`Participants_info.xlsx` (the original scheduling spreadsheet), rows for
`Sub_id` 54 and 64.

## Rationale

- **sub-54**: row is annotated "Users (nie wchodzi do analizy)" / "Female
  (nie wchodzi do analizy)" — Polish for "not included in the analysis" —
  with the note "spektrum autyzmu?" ("autism spectrum?"). Excluded by the
  original research team before/during data collection.
- **sub-64**: row is annotated "64 (przerwane)" ("64 (discontinued)") with
  the note "Pani przerwała badanie" ("the participant discontinued the
  exam"). Scan was not completed.

## Consequence

The analysis sample is N=67 (33 users, 34 non-users), matching the sample
size and demographics reported in the preregistration amendment §2.2.
`sub-54`/`sub-64` never had usable data, so no fMRIPrep derivatives, no
preprocessing outputs, and no entries in `config/participants.tsv` exist for
them — this is expected, not a data pipeline bug.