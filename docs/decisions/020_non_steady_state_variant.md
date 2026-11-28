# 020 — Sensitivity variant with regressors for the non-steady-state volumes

**Date:** 2026-11-21, after the confirmatory results. Not registered;
reported as an added sensitivity analysis.

## Context

fMRIPrep marks initial volumes acquired before the signal reached a steady
state with `non_steady_state_outlier*` columns in the confounds table. In the
primary cohort (N = 64) seven participants have such columns: sub-12 two
volumes, sub-13, sub-26, sub-29, sub-39, sub-47 and sub-62 one each, eight
volumes in all. The registered confound model (24 motion parameters, 5 + 5
aCompCor components, cosine drift, FD spike regressors) does not mention
them, and `confounds.build_confound_regressors` discarded the sample mask in
which nilearn returns them, so the volumes stayed in the primary analysis.
Found on 2026-11-21 while the Methods were checked for the handling of
initial volumes.

## Decision

1. The primary analysis stays as registered.
2. A sensitivity variant adds one regressor per non-steady-state volume,
   which removes it from the fit as a spike regressor does:
   `config/variants/nonsteady.yaml` (`preprocessing.non_steady_state: true`,
   N = 64), denoising and connectivity recomputed, run with
   `make sensitivity-nonsteady`. It is reported with the other variants
   (Supplementary sensitivity tables and forest plot) and in the Methods.

## Result

Same three participants excluded by the 30 % rule, N = 64. No conclusion
changed: every test kept its FDR and equivalence outcome, and the largest
change in Cohen's d was 0.017. H3 amygdala d 0.58 → 0.59, mPFC 0.68 → 0.69,
PCC 0.58 → 0.59, p_FDR 0.045/0.043/0.045 → 0.040 each; dACC, putamen and
thalamus stay equivalent between groups (TOST p 0.031 → 0.036, 0.043 → 0.047,
0.029 → 0.032). Details in `docs/analysis_log.md` (2026-11-21).
