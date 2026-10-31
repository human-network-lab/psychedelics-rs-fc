# 008 — Peak-FD review flag (post-hoc, deviates from preregistration)

> **Update 2026-10-30 (decision 011):** the flag is reported, and used for
> exclusion only in the decision 009 sensitivity analysis; the primary
> analysis excludes by the preregistered > 30 % rule alone.

## Decision

Flag (do not auto-exclude) any subject with a single-volume FD >= 5mm
anywhere in the run, for manual PI review. Threshold:
`preprocessing.fd_threshold_peak` in `config.yaml`.

## Status: deviation from the registered preregistration

**This criterion is not in the preregistration amendment.** §4.1 only
specifies two motion-related exclusion mechanisms: per-volume scrubbing
(FD > 0.5mm + subsequent volume flagged) and per-subject exclusion at >30%
flagged volumes. A rare, brief, very large motion spike can pass both of
those checks — the spike itself gets scrubbed via its spike regressor, and
one or two flagged volumes out of 500 is nowhere near the 30% threshold —
while still representing a real data quality concern.

This addition needs to be reported as a preregistration deviation in the
eventual manuscript, not folded in silently as if it were part of the
original plan.

## Rationale

Discovered visually: `sub-57`'s carpet plot (`outputs/qc/qc_plots/`,
generated during preprocessing QC) showed dramatic motion spikes clearly
visible against the rest of the run. Motion summary confirms peak FD =
8.5mm for that subject (vs. a sample max of ~0.3mm mean FD and generally
sub-1mm peaks for everyone else — see `outputs/qc/motion_summary.tsv`).
PI decision: any subject with peak FD >= 5mm should be flagged for
case-by-case review before deciding whether to exclude.

## Implementation

- `src/psychedelics_rs_fc/qc.py:max_framewise_displacement`
- `scripts/30_qc/30_motion_summary.py` — adds `max_fd` and `high_peak_motion`
  columns to `outputs/qc/motion_summary.tsv`; prints flagged subjects
- **Flag only** — no automatic exclusion. If review leads to excluding a
  subject, that needs its own decision entry (numbered after this one) with
  the specific rationale, and should propagate through
  `config/participants.tsv` / `config.yaml`'s `subjects.exclude` list.

## Current result (N=67)

1 subject flagged: `sub-57` (peak FD = 8.502mm). Not yet excluded — pending
PI review.
