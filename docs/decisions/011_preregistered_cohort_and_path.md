# 011 — Confirmatory analyses also run as preregistered (N=67; FD 0.3 mm, N=64)

**Date:** 2026-10-30, after the N=62 confirmatory results (2026-10-29).

## Decision

H1–H4 are run a second time on the cohort defined by the preregistered
exclusion rule alone (> 30 % flagged volumes, §4.1; nobody crosses it), that
is without the post-hoc motion exclusions of decisions 008–009. The same
scripts, the same statistics, the same FDR families (decision 004), a
separate config and output folder.

Followed one step further, the preregistration itself tightens the motion
handling: its QC-FC criterion (§4.1 item 1) is significant at N=67
(ρ = 0.39, p = 0.001), and its consequence is a tighter FD threshold. At
FD 0.3 mm the > 30 % rule removes `sub-06`, `sub-27`, `sub-45`, giving
N=64 (32/32). This **preregistered path** is run as well.

| Variant | FD | Exclusions | N | Folder |
|---|---|---|---|---|
| preregistered path | 0.3 | > 30 % flagged only | 64 | `outputs_prereg/` |
| preregistered cohort, FD 0.5 | 0.5 | > 30 % flagged only (nobody) | 67 | `outputs_n67/` |
| decision 009 (current primary) | 0.5 | + mean FD ≥ 0.2, peak FD ≥ 5 | 62 | `outputs/` |
| decision 009, FD 0.3 (decision 003) | 0.3 | as above | 62 | `outputs_fd03/` |

Results: `docs/analysis_log.md`, two entries of 2026-10-30.

## Status: reporting the preregistered analysis next to a deviation

The preregistration chose the > 30 % rule and did not adopt a mean-FD
exclusion (Parkes et al., 2018, mean FD > 0.2 mm) because of its cost at
N = 67 (session of 2026-06-24). Decision 009 introduced exactly that
criterion, together with a peak-FD criterion, after visual QC. With a
post-hoc exclusion the analysis specified by the preregistration has to be
reportable as well; this run provides it.

**Open:** which variant the manuscript presents as primary. Decision 009
made N=62 primary; the preregistration leads to the FD 0.3 mm, N=64 path.
All four variants give the same conclusions for H1, H2 and H4. For H3 the
amygdala, mPFC and PCC effects are similar in all four (d 0.51–0.68,
uncorrected p < 0.05) and cross the FDR line at N=64 and N=67 (p FDR
0.037–0.045), not at N=62 (0.054–0.058). The choice and its wording are
the PI's.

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

The preregistered path is the same with `config/config_prereg.yaml`
(= `config_fd03.yaml` with `subjects.exclude: []` and `paths.outputs:
outputs_prereg/`, upstream folders linked to `outputs_fd03/`).

No file under `outputs/` or `outputs_fd03/` is written by these steps
(checked after each run). The > 30 % rule is applied at the cohort level by
`participants.build_analysis_cohort` and scripts 21–22 (column `excluded`
of `motion_summary.tsv`), since 2026-10-30.
Not re-run for N=67 or N=64: the robustness atlases (Schaefer 400, Power 264) and
the descriptive seed-to-voxel maps (script 44).
