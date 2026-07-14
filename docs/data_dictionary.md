# Data dictionary

## config/participants.tsv

Not committed with real data (never commit participant-identifying information).
One row per subject. Required for 22_motion_match_groups.py and the ANCOVA
covariates in the confirmatory hypothesis tests (§3 of the preregistration
amendment: "ANCOVA with covariates (age, sex, mean FD)").

| Column | Type | Values | Notes |
|---|---|---|---|
| `sub` | string | `sub-01`, `sub-02`, ... | Matches the fMRIPrep subject folder name (2-digit here; zero-padded to 3 digits in this repo's own outputs via `make_filename`) |
| `group` | string | `users` \| `nonusers` | Must match `docs/naming.md` exactly — used to build `group-users`/`group-nonusers` labels |
| `age` | float | years | |
| `sex` | string | `M` \| `F` | |

Source: not yet available in this repo — needs to come from the original
Orłowski et al. (2025) study records (see preregistration §2.2 for the
reported sample statistics: users N=33, 15M/18F, mean age 29.0±5.2; non-users
N=34, 16M/18F, mean age 29.5±7.6).
