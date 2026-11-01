# 003 — Motion threshold FD 0.5 mm and the QC-FC criterion

> **Update 2026-10-30 (decision 011):** the primary analysis now applies the
> literal criterion's consequence — FD tightened to 0.3 mm on the
> preregistered cohort (N=64). The "deviation" status below no longer holds
> for the primary analysis; the FD 0.5 analyses are sensitivity runs.

**Date:** implementation 2026-07-15 (before any group-level result);
recorded 2026-10-30 after the repository audit (`docs/audit_2026-10-29.md`).

## Decision

- Scrubbing threshold FD > 0.5 mm plus the following volume, as
  preregistered (§4.1). This is the primary pipeline.
- Motion QC item 1 is implemented as the edge-wise QC-FC diagnostic
  (Power et al., 2014; Parkes et al., 2018): Spearman correlation between
  each edge's FC and mean FD across subjects, reported as the fraction of
  edges significant at α = 0.05 (uncorrected), together with the
  QC-FC–distance correlation of item 3 (`scripts/30_qc/31`, `36`).
- The literal §4.1 wording (Spearman correlation between each
  participant's mean FC and mean FD) is reported alongside, in
  `outputs/qc/qcfc_summary.tsv` (`mean_fc_fd_rho`, `mean_fc_fd_p`):
  N=67 ρ = 0.39, p = 0.001; N=62 ρ = 0.27, p = 0.036.
- FD 0.3 mm (the value of `preprocessing.fd_threshold_strict`) is run as a
  sensitivity analysis of H1–H4, with its own config and output folder
  (`config/config_fd03.yaml`, `outputs_fd03/`).

## Status: deviation from the registered preregistration

Read literally, item 1 is significant at N=62 and its consequence
("tighten FD threshold") is not applied to the primary analysis. This is
reported in the manuscript as a deviation, with the FD 0.3 mm sensitivity
results next to the primary ones.

## Rationale

- The edge-wise diagnostic was adopted when the QC was implemented (July
  2026, see `docs/analysis_log.md` 2026-07-15), before any group result
  existed, as the standard pipeline-evaluation metric (Ciric et al., 2017;
  Parkes et al., 2018). A single correlation between participant mean FC
  and mean FD carries no information about where or how motion
  contaminates the connectome.
- The edge-wise metrics responded to the motion exclusions of decisions
  008–009 (significant edges 14.06 % → 6.24 %, distance r −0.127 →
  −0.044), which is the evidence those exclusions rest on.
- Mean FD is a covariate in every confirmatory ANCOVA, and the groups are
  motion-matched (Welch p = 0.47, N=62), so residual motion–FC
  association is adjusted at the group level.
- Without global signal regression (decision 001) a positive correlation
  between participant mean FC and mean FD is expected even after
  cleaning; the sensitivity run shows whether the conclusions depend on it.

## Implementation

- `preprocessing.fd_threshold: 0.5` → `confounds.build_spike_regressors`
  (via `scripts/10_preprocessing/11_scrub_and_bandpass.py`).
- `scripts/30_qc/31_qcfc_correlation.py` → literal criterion
  (`qc.mean_fc_per_subject`, `qc.mean_fc_fd_correlation`) written to
  `qcfc_summary.tsv` next to the edge-wise metrics.
- Sensitivity run (as set up in October; since 2026-11-01 the variants are
  committed in `config/variants/` and run with `make sensitivity`, see
  decision 011): `config/config_fd03.yaml` is `config.yaml` with
  `preprocessing.fd_threshold: 0.3` and `paths.outputs: outputs_fd03/`
  (both ignored by git). `config.load_config` reads the
  `PSYCHEDELICS_RS_FC_CONFIG` environment variable when set, so the whole
  pipeline runs unchanged against the second config:

  ```bash
  export PSYCHEDELICS_RS_FC_CONFIG=config/config_fd03.yaml
  python scripts/10_preprocessing/10_confound_regression.py   # regressors live under paths.outputs
  python scripts/10_preprocessing/11_scrub_and_bandpass.py
  python scripts/20_fc/20_parcel_timeseries.py
  python scripts/20_fc/21_fc_matrix.py
  python scripts/20_fc/22_seed_timeseries.py
  python scripts/30_qc/30_motion_summary.py
  python scripts/30_qc/31_qcfc_correlation.py
  python scripts/30_qc/32_motion_match_groups.py
  python scripts/40_confirmatory/40_h1_within_dmn.py   # then 41, 42, 43
  ```

  `subjects.exclude` (decision 009) stays in force; a subject crossing
  30 % flagged volumes at FD 0.3 is additionally excluded by script 11 and
  reported in `outputs_fd03/confounds/scrub_summary.tsv`. Results go into
  `docs/analysis_log.md` as a sensitivity entry, not into the confirmatory
  tables.
