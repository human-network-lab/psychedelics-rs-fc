# Data dictionary

## config/participants.tsv

Not committed with real data (never commit participant-identifying information).
One row per subject. Required for 32_motion_match_groups.py and the ANCOVA
covariates in the confirmatory hypothesis tests (§3 of the preregistration
amendment: "ANCOVA with covariates (age, sex, mean FD)").

| Column | Type | Values | Notes |
|---|---|---|---|
| `sub` | string | `sub-01`, `sub-02`, ... | Matches the fMRIPrep subject folder name (2-digit here; zero-padded to 3 digits in this repo's own outputs via `make_filename`) |
| `group` | string | `users` \| `nonusers` | Must match `docs/naming.md` exactly — used to build `group-users`/`group-nonusers` labels |
| `age` | float | years | |
| `sex` | string | `M` \| `F` | |

Source: `subjects.source_xlsx` (`Participants_info.xlsx`, the original study's
scheduling spreadsheet — not committed, lives alongside the fMRIPrep
derivatives). Not a clean table: one row per time slot including empty slots,
no-shows, and summary/aggregate rows. Cleaned into `config/participants.tsv`
by `scripts/00_setup/01_make_participants_tsv.py`, via
`src/psychedelics_rs_fc/participants.py:clean_participants`. Re-run that
script any time `source_xlsx` changes — don't hand-edit `participants.tsv`.

Two participants (`sub-54`, `sub-64`) are dropped during cleaning; see
`docs/decisions/007_participant_exclusions.md` for why. Resulting sample
(N=67: 33 users, 34 non-users) matches the demographics reported in the
preregistration §2.2 almost exactly (users 15M/18F, age 29.0±5.2 — exact;
non-users 16M/18F, age 29.5±7.5 vs. reported 7.6, likely a rounding
difference).
