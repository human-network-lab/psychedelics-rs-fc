# 004 — FDR within hypothesis families, no correction across families

**Date:** decided in the preregistration amendment (2026-06-24, §3 "Error
control across all confirmatory hypotheses"); recorded here 2026-10-30.

## Decision

Benjamini–Hochberg FDR at α = 0.05 is applied within each confirmatory
family and not across families:

| Family | Tests |
|---|---|
| H1 | H1a, H1b |
| H2 | H2a, H2b |
| H3 | the five seeds (amygdala, dACC, DLPFC, mPFC, PCC) |
| H4 | H4a, H4b, H4c |

Sensitivity variants (H2 collapsed labels, H3 overlap included, H4 two-
tailed, robustness atlases, FD 0.3 mm, N=67) are corrected within their own
copy of the family, never pooled with the primary tests.

## Status: as preregistered

## Rationale

H1–H4 are conceptually distinct families targeting different networks and
structures (Rothman, 1990; Rubin, 2021); every hypothesis is tested
independently, without gatekeeping (§3). The FDR-corrected p of the ANCOVA
is the confirmatory decision; the permutation p, Bayes factors and TOST are
reported uncorrected next to it.

## Implementation

`stats.fdr_correct` (BH via statsmodels) called by `stats.compare_family`
once per family in scripts 40–43; columns `ancova_p` and `p_fdr` in every
`group_desc-h*_stats.tsv`. Exploratory analyses (E1–E6) define their own
correction when they are run.
