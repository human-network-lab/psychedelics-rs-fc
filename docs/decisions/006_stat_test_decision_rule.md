# 006 — Statistical test for the confirmatory hypotheses

**Date:** decided in the preregistration amendment (2026-06-24, §3
"Statistical test decision rule", §4.4); recorded here 2026-10-30.

## Decision

The same test for every confirmatory outcome, chosen in advance and not
conditional on the data:

- **Primary:** ANCOVA, outcome ~ group + age + sex + mean FD (OLS); the
  group coefficient's t and p.
- **Sensitivity:** permutation test of the same group t, 10,000
  permutations (seed 42), reported next to the ANCOVA.
- **Reported for every test:** Cohen's d with 95% CI, JZS Bayes factor for
  r ∈ {0.3, 0.5, √2/2, 1.0}, TOST equivalence test with SESOI d = 0.5.

## Status: as preregistered

An earlier draft (May 2026) used a conditional rule (Shapiro–Wilk, then
Welch or permutation). It was dropped before registration: a data-dependent
choice of test was judged too error-prone. The section heading
"decision rule" in the amendment is a remnant of that draft.

The second sensitivity model of §4.4, with meditation hours as an
additional covariate, is run by `scripts/40_confirmatory/45_sensitivity_meditation.py`
(meditation hours from Orłowski et al., 2026; decision 014).

## Implementation details not specified by the preregistration

- d, BF and TOST use the unadjusted group difference; the ANCOVA and the
  permutation test are covariate-adjusted.
- Permutations shuffle the group column with covariates fixed
  (Draper–Stoneman). Freedman–Lane is the usual recommendation (Winkler et
  al., 2014); with covariates balanced across groups the difference is
  negligible. One sentence in Methods.
- The JZS Bayes factor is integrated numerically so that the one-sided BF
  needed for H4a/b is available; the two-sided value matches
  `pingouin.bayesfactor_ttest` (tested).

`stats.compare_groups` / `stats.compare_family`; positive effects mean
users > non-users.
