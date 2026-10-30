# 011 — Confirmatory analyses also run on the preregistered cohort (N=67)

**Date:** 2026-10-30, after the N=62 confirmatory results (2026-10-29).

## Decision

H1–H4 are run a second time on the cohort defined by the preregistered
exclusion rule alone (> 30 % flagged volumes, §4.1; nobody crosses it), that
is without the post-hoc motion exclusions of decisions 008–009. The same
scripts, the same statistics, the same FDR families (decision 004), a
separate config and output folder. Results: `docs/analysis_log.md`
2026-10-30.

## Status: reporting the preregistered analysis next to a deviation

The preregistration chose the > 30 % rule and did not adopt a mean-FD
exclusion (Parkes et al., 2018, mean FD > 0.2 mm) because of its cost at
N = 67 (session of 2026-06-24). Decision 009 introduced exactly that
criterion, together with a peak-FD criterion, after visual QC. With a
post-hoc exclusion the analysis specified by the preregistration has to be
reportable as well; this run provides it.

**Open:** which cohort the manuscript presents as primary. Decision 009
made N=62 primary; the preregistration defines N=67. The two cohorts give
the same conclusions for H1, H2 and H4 and differ for H3 (FDR threshold
crossed at N=67, not at N=62). The choice and its wording are the PI's.

## Implementation

`config/config_n67.yaml` = `config.yaml` with `subjects.exclude: []` and
`paths.outputs: outputs_n67/` (ignored by git, like `config_fd03.yaml`).
Denoising, timeseries, FC and seed FC do not depend on the cohort, so
`outputs_n67/{confounds,cleaned,timeseries,fc,seed_timeseries,seed_fc}` are
symbolic links to the primary `outputs/` folders; only the cohort-dependent
steps are recomputed:

```bash
export PSYCHEDELICS_RS_FC_CONFIG=config/config_n67.yaml
python scripts/qc/20_motion_summary.py
python scripts/qc/21_qcfc_correlation.py
python scripts/qc/22_motion_match_groups.py
python scripts/confirmatory/40_h1_within_dmn.py   # then 41, 42, 43
```

No file under `outputs/` is written by these steps (checked after the run).
Not re-run at N=67: the robustness atlases (Schaefer 400, Power 264) and
the descriptive seed-to-voxel maps (script 44).
