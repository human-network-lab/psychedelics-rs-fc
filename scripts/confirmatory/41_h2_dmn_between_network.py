"""
H2 — DMN-anchored between-network FC (CQUJR-preregistered).

Tests:
    H2a: mean FC between DMN and CON (Yeo 7-network Schaefer labels)
    H2b: mean FC between DMN and SN  (Yeo 7-network Schaefer labels)

FDR correction across {H2a, H2b}. Two-tailed.
Reports: Cohen's d, 95% CI, BF (JZS), TOST (SESOI d=0.5).
Note: CQUJR "CEN" maps onto CON in Yeo 7-network.

Inputs:
    outputs/04_fc_matrices/sub-*_task-rest_atlas-schaefer200-7networks_metric-pearson_fc.tsv

Outputs:
    outputs/confirmatory/h2_dmn_between/group_desc-h2a-dmn-con_stats.tsv
    outputs/confirmatory/h2_dmn_between/group_desc-h2b-dmn-sn_stats.tsv

See: preregistration_amendment.md §3 H2
"""
