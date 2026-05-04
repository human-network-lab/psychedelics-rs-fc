"""
E6 — Thalamic nuclei specificity (EXPLORATORY).

Seed-to-parcel FC from ventral (vTHA) and dorsal (dTHA) thalamic nuclei to SMN_B parcels.
Atlas: Saranathan et al. (2021) MRI-based thalamic nuclei atlas (Zenodo: 10.5281/zenodo.5499504).
Motivated by Girn et al. (2026) nucleus-specific effects and heterogeneity of whole-thalamus signal.

Inputs:
    outputs/06_seed_fc/sub-*_task-rest_seed-{vTHA,dTHA}_metric-pearson_seedfc.tsv

Outputs:
    outputs/exploratory/e6_thalamic_nuclei/group_seed-vTHA_desc-smnb_stats.tsv
    outputs/exploratory/e6_thalamic_nuclei/group_seed-dTHA_desc-smnb_stats.tsv

See: preregistration_amendment.md §3 H4c and §4.5 E6
"""
