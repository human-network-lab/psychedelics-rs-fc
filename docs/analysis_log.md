# Analysis log

One entry per result that feeds into the paper (per CLAUDE.md). Newest first.

---

## 2026-07-15 — Preprocessing + Motion QC complete (§4.1)

**Sample:** N=67 (33 users, 34 non-users). `sub-54` and `sub-64` excluded
before any processing — never had usable fMRIPrep derivatives (see
`docs/decisions/007_participant_exclusions.md`). Demographics match the
preregistration §2.2 report almost exactly (users 15M/18F, age 29.0±5.2 —
exact; non-users 16M/18F, age 29.5±7.5 vs. reported 7.6).

**Pipeline run:** `scripts/setup/01_make_participants_tsv.py` →
`scripts/preprocessing/{10,11}` → `scripts/fc/{30,31}` →
`scripts/qc/{20,21,22}`, per the dependency order in `CONTRIBUTING.md` §5.

**Confound regression (`10_confound_regression.py`):** 24 head motion
parameters + top-5 WM + top-5 CSF aCompCor + 8 cosine high-pass drift
regressors = 42 base regressors per subject (verified exact count on real
data). No global signal regression (decision 001).

**Scrubbing + bandpass (`11_scrub_and_bandpass.py`):** FD > 0.5 mm + the
subsequent volume flagged, one spike regressor per flagged volume (Power et
al., 2014; no DVARS). Confound regression and low-pass filtering (0.1 Hz)
applied in a single nilearn call. Flagged-volume fraction ranged 0–11.8%
across subjects (highest: `sub-57`, 59/500 volumes); all well under the 30%
exclusion threshold — **0 subjects excluded** at this stage.

**Motion QC (`scripts/qc/20-24`):**
- QC-FC criterion: 14.06% of edges show a significant (uncorrected, α=0.05)
  Spearman correlation between FC and mean FD. Distribution is shifted
  positive (not centered at 0) — worth discussing with PI re: whether this
  motivates a stricter FD threshold. See `outputs/qc/qcfc_summary.tsv`,
  `outputs/qc/qcfc_diagnostics.png`.
- Distance-dependence: QC-FC vs. inter-parcel distance, Pearson r=-0.1267,
  p<0.000001 — residual distance-dependent motion contamination present but
  modest relative to typical uncleaned-data magnitudes (Parkes et al., 2018).
- Between-group motion check: Welch's t(63.0)=-0.013, p=0.9896 (non-users
  mean FD=0.1170mm, users mean FD=0.1171mm). **Groups already motion-matched
  — no exclusions needed.** Primary analysis sample = full N=67. See
  `outputs/qc/motion_match_log.tsv`, `outputs/qc/motion_matched_sample.tsv`,
  `outputs/qc/motion_match_diagnostics.png`.

**Known open items:**
- `config/config.yaml`'s `scrub_before`/`scrub_after` values (1/2) don't
  match the preregistration text (implicitly 0/1 — "the subsequent volume").
  The pipeline follows the preregistration text, not the config template;
  the template should be corrected or the discrepancy resolved with the PI.
- `scripts/fc/32_seed_timeseries.py` (needed for H3/H4) not yet built.
- Confirmatory (`40-49`) and exploratory (`50-59`) scripts are still
  docstring-only stubs.