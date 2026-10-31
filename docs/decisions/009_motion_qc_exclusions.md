# 009 — Motion QC exclusions: sub-06, sub-21, sub-27, sub-45, sub-57

> **Update 2026-10-30 (decision 011):** this cohort (N=62) is no longer the
> primary analysis. The primary analysis follows the preregistered motion
> path (FD 0.3 mm, > 30 % rule only, N=64), which removes `sub-06`,
> `sub-27` and `sub-45`; the N=62 cohort is reported as a sensitivity
> analysis. The text below describes the decision as taken in July.

## Decision

Exclude 5 subjects from the primary analysis cohort based on the peak-FD
and mean-FD review criteria introduced in
`docs/decisions/008_peak_fd_review_flag.md`:

- `preprocessing.fd_threshold_peak` (5mm) — flags `sub-57` (peak FD 8.50mm)
- `preprocessing.fd_threshold_mean_max` (0.2mm) — flags `sub-06` (0.216mm),
  `sub-21` (0.203mm), `sub-27` (0.286mm), `sub-45` (0.230mm), `sub-57`
  (0.305mm)

Union of both criteria = 5 subjects (`sub-57` triggers both). Recorded in
`config.yaml`'s `subjects.exclude` list (and, since 2026-10-30, in the
committed `config/config.template.yaml`), which downstream group-level
scripts (`31_qcfc_correlation.py`, `32_motion_match_groups.py`, and future
FC/confirmatory scripts) filter out before computing anything.

## Status: further deviation from the registered preregistration

Builds on the deviation already noted in decision 008. §4.1 only specifies
FD>0.5mm scrubbing + the 30%-flagged-volumes exclusion — neither a peak-FD
nor a mean-FD subject-level exclusion is in the preregistration. **This
needs to be reported as a deviation in the manuscript**, with the rationale
below.

## Rationale

Two distinct motion failure modes were visible in the carpet-plot QC
(`notebooks/01-ia-qc-review.ipynb`) that the preregistered criteria (per-
volume scrubbing + 30% flagged-volume exclusion) don't catch:

1. A rare, extreme motion spike that gets scrubbed at the volume level but
   doesn't push the subject's flagged-volume fraction anywhere near 30%
   (`sub-57`: 11.8% flagged, nowhere near the threshold, despite one 8.5mm
   spike).
2. Persistently elevated motion throughout the whole scan, with no single
   catastrophic spike (`sub-06`, `sub-21`, `sub-27`, `sub-45`: mean FD
   0.20-0.29mm, peak FD well under the 5mm peak threshold).

Both are real data-quality concerns that the existing criteria pass through
silently. The two new thresholds are complementary — only `sub-57` overlaps
between them — and together catch both failure modes.

## Consequence

Primary analysis cohort becomes **N=62** (down from N=67): 30 users (was
33), 32 non-users (was 34). All 5 excluded subjects happen to be male
(`sub-06` nonusers/37M, `sub-21` users/37M, `sub-27` nonusers/38M, `sub-45`
users/36M, `sub-57` users/27M) — worth keeping in mind for sex-balance
checks, though this looks incidental rather than a systematic pattern (5
subjects is too few to tell). Re-ran motion QC (`21`, `22`, `23`, `24`) on
the reduced sample — see `docs/analysis_log.md` for the updated numbers.
`config/participants.tsv` and the fMRIPrep derivatives for the 5 excluded
subjects are left untouched (they had usable, quality-checked data — this
is a cohort-composition decision, not a "never had data" exclusion like
`sub-54`/`sub-64` in decision 007).
