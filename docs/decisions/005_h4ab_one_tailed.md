# 005 — H4a and H4b are tested one-tailed (users > non-users)

**Date:** 2026-10-30, checked against the registered text after all
confirmatory results were computed. The registration fixes the choice; no
result entered it.

## Decision

H4a (caudate → SMN_B) and H4b (putamen → SMN_B) are tested one-tailed for
increased coupling in users. H4c (thalamus → SMN_B) and all other
confirmatory tests are two-tailed. BF₀₁ for H4a/b is one-sided; FDR is
applied over {H4a, H4b, H4c} with these p-values.

## Source: the registered amendment

The amendment is registered on OSF as its own registration,
[osf.io/28mjc](https://osf.io/28mjc) ("Resting-state functional connectivity
in naturalistic psychedelic users", OSF Preregistration, 2026-06-24, no
updates as of 2026-10-30). CQUJR has no update that points to it. The
registered form states the tails in three places:

- Hypotheses: H4a and H4b carry a "directional prediction of increased
  coupling in users"; H4c is a null-replication test.
- Analysis plan: "H4a–H4b (directional): One-tailed test for increased
  coupling in users […] H4c (thalamus): two-tailed".
- Inference criteria: "All tests are two-tailed except H4a and H4b
  (one-tailed, directional prediction of increased coupling in users)."

`preregistration/preregistration_amendment.md` (committed on the day of
registration) says the same in §3, but its deviations table (§6) reads
"Testing direction: All two-tailed". That row is not part of the registered
form; the registered text decides.

## Consequences for the results

The conclusions do not depend on the tail. In the primary analysis (N=64)
H4a/b are not significant either way (p FDR 0.977 one-tailed, 0.574
two-tailed). The tail changes the Bayesian reading for the caudate, whose
point estimate is in the opposite direction (d = −0.32): one-sided BF₀₁ 8.1
(moderate evidence against the predicted increase), two-sided BF₀₁ 2.0
(inconclusive). Putamen: 4.7 vs 3.8.

## Implementation

`scripts/40_confirmatory/43_h4_subcortical.py` runs H4a/b with
`alternative="greater"` and writes the same family two-tailed to
`group_desc-h4twotailed_stats.tsv`, reported as a sensitivity result.
The file name of this note was `005_two_tailed_h4ab_directional_prior.md`
while it was empty; it was renamed when the decision was recorded.
