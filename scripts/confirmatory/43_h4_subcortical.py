"""
H4 — Subcortical seed-based FC: caudate, putamen, thalamus (NEW — this amendment).

Motivation: Girn et al. (2026) mega-analysis. No GSR pipeline (see decision 001).

Tests:
    H4a (caudate -> SMN_B):  directional prior — increased coupling in users.
    H4b (putamen -> SMN_B):  directional prior — increased coupling in users.
    H4c (thalamus -> SMN_B): null-replication test. Primary quantity: BF01.

Seeds: bilateral caudate / putamen / whole-thalamus (Harvard-Oxford, 50% threshold).
Target: SMN_B parcels (Schaefer 200, 17-network).
FDR correction across {H4a, H4b, H4c}.

Inputs:
    outputs/06_seed_fc/sub-*_task-rest_seed-{caudate,putamen,thalamus}_metric-pearson_seedfc.tsv

Outputs:
    outputs/confirmatory/h4_subcortical/group_seed-caudate_desc-smnb_stats.tsv
    outputs/confirmatory/h4_subcortical/group_seed-putamen_desc-smnb_stats.tsv
    outputs/confirmatory/h4_subcortical/group_seed-thalamus_desc-smnb_stats.tsv

See: preregistration_amendment.md §3 H4
"""
