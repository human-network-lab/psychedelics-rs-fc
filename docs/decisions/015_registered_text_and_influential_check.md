# 015 — The registered OSF text is the preregistration; influential-observation check

**Date:** 2026-10-31, after the confirmatory and exploratory results.

## Decision

1. The preregistration is the registered OSF form (osf.io/28mjc, 2026-06-24),
   mirrored verbatim in `preregistration/osf_28mjc_registered.md` by
   `scripts/00_setup/02_export_osf_registration.py`. The repository's
   `preregistration_amendment.md` is the working version written the same day;
   it is a separate text of the same plan, not a copy of the form, and it
   stays unchanged apart from a note at the top. Where they differ, the
   registered text applies. Every point where the analysis departs from or
   adds to the registered text is listed in `docs/deviations.md`.
2. The registered influential-observation check is run for every
   confirmatory outcome (script 46).

## Comparison of the two texts (2026-10-31)

Sentence-level comparison: the two texts describe the same design, but are
worded and organised differently (OSF template questions vs. numbered
sections). Content that differs:

| Point | Registered (OSF) | `preregistration_amendment.md` | Status |
|---|---|---|---|
| QC-FC criterion | tighten FD iteratively until non-significant | "tighten FD threshold" | deviation, decision 011 |
| H4a/b tails | one-tailed (three places) | §3 one-tailed, §6 table "All two-tailed" | as registered, decision 005 |
| Influential observations | standardised ANCOVA residuals \|z\| > 3.5 → rerun without them | not mentioned | run (script 46) |
| Coding, missing data | binary group and sex; covariates untransformed, not centred; listwise exclusion | not mentioned | as registered |
| Foreknowledge | FD traces and carpet plots seen before registration | "fMRIPrep preprocessing has been applied" | — |
| Deviations from CQUJR, seed details, 7-network collapse for H2, references | not in the form | §2, §4.2, §6, §7 | detail only |

Stratification by primary substance (exploratory, if subgroup N ≥ 10) is in
both texts.

## Influential observations (primary analysis, N=64)

No participant exceeds |z| = 3.5 for any of the 12 confirmatory outcomes
(largest: H2b DMN–SN, `sub-21`, z = 3.25; all others |z| ≤ 2.82), so no
analysis is rerun and every result equals the primary one. Outputs:
`outputs/confirmatory/sensitivity_influential/`; residuals are internally
studentised (`stats.influential_subjects`).

**Note (2026-11-16).** The largest residual per outcome quoted above and in
the SI table is written by `scripts/60_reporting/64_influential_residuals.py`
to `outputs/reporting/influential_residuals.tsv` (`stats.studentised_residuals`,
the same model as `influential_subjects`); script 46 is unchanged.
