# 001 — No global signal regression

**Date:** decided in the preregistration amendment (2026-06-24, §4.1 and
§6); recorded here 2026-10-30.

## Decision

Global signal regression (GSR) is not applied at any stage. The confound
model is 24 head motion parameters, aCompCor (top 5 WM + top 5 CSF
components), cosine drift regressors and one spike regressor per flagged
volume (§4.1; `confounds.build_confound_regressors`,
`confounds.build_spike_regressors`).

## Status: as preregistered

## Rationale

Psychedelics may alter the global BOLD signal through 5-HT2A mechanisms
(§4.1). In a trait-level comparison of users and non-users the global
signal may carry part of the group difference, and regressing it out would
remove it and shift every correlation by a subject-specific amount.

## Consequences

- H4 is built around this choice: Girn et al. (2026) found the caudate and
  putamen effects without GSR and the thalamic effect mainly with GSR, so
  H4a/b carry a directional prediction and H4c is a null-replication test
  (§3 H4; decision 005).
- Without GSR, mean FC is expected to correlate positively with mean FD
  across subjects; this bears on the literal QC-FC criterion
  (decision 003). Mean FD is a covariate in every confirmatory model.

## Implementation

`preprocessing.apply_gsr: false` in the config (documentation only; the
strategy passed to nilearn `load_confounds` in `confounds.py` has no
`global_signal` component).
