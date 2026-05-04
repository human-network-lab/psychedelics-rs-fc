"""
H1 — Within-DMN functional connectivity (CQUJR-preregistered).

Tests:
    H1a: mean within-DN_A FC (Schaefer 200, 17-network)
    H1b: Fisher-z FC between mPFC and PCC seeds (DN_A parcels)

FDR correction across {H1a, H1b}. Two-tailed.
Reports: Cohen's d, 95% CI, BF (JZS, r in {0.3, 0.5, sqrt(2)/2, 1.0}), TOST (SESOI d=0.5).
Primary test: ANCOVA (age, sex, mean FD). Fallback: Welch's t / permutation (see decision 006).

Inputs:
    outputs/04_fc_matrices/sub-*_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv

Outputs:
    outputs/confirmatory/h1_within_dmn/group_desc-h1a_stats.tsv
    outputs/confirmatory/h1_within_dmn/group_desc-h1b_stats.tsv

See: preregistration_amendment.md §3 H1
"""
