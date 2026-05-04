"""
H3 — Seed-based FC of emotional-processing regions (CQUJR-preregistered).

Seeds: bilateral amygdala (HO combined), dACC (SalVAttn parcels), DLPFC (CON parcels),
       mPFC (DN_A parcels), PCC (DN_A parcels).

Tests:
    H3-primary: mean seed-to-ROI Fisher-z for each seed -> HO target regions
                (ACC, frontal medial cortex, frontal pole, MFG, amygdala,
                 fusiform, parahippocampal). FDR across 5 seeds.
    H3-supplementary: seed-to-voxel maps via FSL randomise (5000 perms, TFCE).
                      Descriptive only — not used for confirmatory inference.

Inputs:
    outputs/06_seed_fc/sub-*_task-rest_seed-{amygdala,dACC,DLPFC,mPFC,PCC}_metric-pearson_seedfc.tsv

Outputs:
    outputs/confirmatory/h3_seed_emotional/group_seed-{label}_desc-roi_stats.tsv
    outputs/confirmatory/h3_seed_emotional/group_seed-{label}_desc-wholebrain_tfce.nii.gz

See: preregistration_amendment.md §3 H3
"""
