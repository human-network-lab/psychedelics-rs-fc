# 011 — Primary analysis follows the preregistered motion path (FD 0.3 mm, N=64)

**Date:** 2026-10-30, after the N=62 confirmatory results (2026-10-29) and
the repository audit. Replaces decision 009 as the definition of the
primary cohort.

## Decision

The primary confirmatory analysis is the one the preregistration itself
leads to (§4.1):

1. First pass at FD 0.5 mm, exclusion only by the > 30 % flagged-volume
   rule: nobody crosses it, N=67.
2. Motion QC item 1 (Spearman correlation between participants' mean FC
   and mean FD) is significant at N=67 (ρ = 0.39, p = 0.001); its
   preregistered consequence is a tighter FD threshold.
3. At FD 0.3 mm the > 30 % rule removes `sub-27` (59.4 %), `sub-45`
   (50.6 %) and `sub-06` (35.0 %): **N=64, 32 users / 32 non-users**.
4. Between-group motion check (item 2): Welch p = 0.58, no matching needed.

No post-hoc criterion enters the primary analysis. The mean-FD and peak-FD
criteria of decisions 008–009 are reported as flags and used only in a
sensitivity analysis.

| Variant | FD | Exclusions | N | Role | Local folder |
|---|---|---|---|---|---|
| preregistered path | 0.3 | > 30 % rule | 64 | **primary** | `outputs/` |
| preregistered cohort, first pass | 0.5 | > 30 % rule (nobody) | 67 | sensitivity | `outputs_n67/` |
| decision 009 cohort | 0.5 | + mean FD ≥ 0.2, peak FD ≥ 5 | 62 | sensitivity | `outputs_fd05/` |
| decision 009 cohort, FD 0.3 | 0.3 | as above | 62 | sensitivity | `outputs_fd03/` |

Added after this note: `outputs_fd02/` (FD 0.2, motion path only, N=57; see
below) and `outputs_nosdc/` (decision 017). The complete table is in README.

Results: `docs/analysis_log.md`, entries of 2026-10-30 (primary) and
2026-10-29 (N=62).

## Status: deviation from the registered text — tightening stops at FD 0.3 mm

PI decision, 2026-10-31. The registered form on OSF
([28mjc](https://osf.io/28mjc), analysis plan, motion QC item 1) tightens the
FD threshold "iteratively until QC–FC is non-significant"; the local
`preregistration/preregistration_amendment.md` (§4.1) says only "If
significant, tighten FD threshold." The primary analysis stops at FD 0.3 mm
(N=64), the first tightening step.

| FD (mm) | N (users / non-users) | ρ (mean FC, mean FD) | p | QC-FC edges | Welch p |
|---|---|---|---|---|---|
| 0.5 | 67 (33 / 34) | 0.39 | 0.001 | 14.1 % | |
| 0.3 | 64 (32 / 32) | 0.33 | 0.009 | 9.6 % | 0.58 |
| 0.2 | 57 (28 / 29) | 0.32 | 0.016 | 6.1 % | 0.70 |

FD 0.15 would leave N=34 and FD 0.1 N=6 (> 30 % rule only).

Reasons: the criterion stops responding to the threshold after 0.3 mm
(ρ 0.33 → 0.32) while each further step removes participants, so the
iteration does not reach a non-significant criterion before the sample is
lost. Groups do not differ in motion (Welch p = 0.58), mean FD is a
covariate in every confirmatory model, and the edge-wise QC-FC fraction
falls from 14.1 % to 9.6 %. The remaining mean FC–mean FD association is
expected without GSR (decision 001).

Timing: the iterative clause was found when the registered form was
checked on 2026-10-30, after the confirmatory analyses at FD 0.3 mm had
been run; the FD 0.2 run is QC only (`docs/analysis_log.md`).

Methods / deviations table (draft):

> The registered rule tightens the FD threshold iteratively until the
> QC–FC criterion is non-significant. The criterion did not change beyond
> FD 0.3 mm (ρ = 0.33 at 0.3 mm, 0.32 at 0.2 mm, where 10 participants
> exceeded the 30 % rule; FD 0.15 mm would leave N = 34), so tightening
> stopped at 0.3 mm. This was decided after the confirmatory analyses at
> FD 0.3 mm had been run.

## Rationale

The visual QC that motivated decision 009 identified five subjects with
noisy data. Three of them are removed by the preregistered rule once the
threshold is tightened, as the preregistration requires here; the other two
(`sub-21`, `sub-57`, about 19 % flagged volumes) stay, with their high-motion
volumes regressed out. The decision 009 cohort shows the effect of removing
them as well.

## Consequences for the results

All four variants give the same conclusions for H1, H2 and H4. For H3 the
amygdala, mPFC and PCC effects are similar in all four (d 0.51–0.68,
uncorrected p < 0.05); the FDR-corrected p is 0.043–0.045 in the primary
analysis, 0.037–0.042 at N=67 and 0.054–0.058 in the two N=62 variants.

## Implementation

`config/config.template.yaml` holds the primary values (`fd_threshold: 0.3`,
`subjects.exclude: []`). The > 30 % rule is applied by script 11 (no cleaned
BOLD) and, since 2026-10-30, at the cohort level by
`participants.build_analysis_cohort` and scripts 31–32 (column `excluded`
of `motion_summary.tsv`).

Sensitivity variants are committed in `config/variants/` (`fd05.yaml`,
`n67.yaml`, `fd03.yaml`, `fd02.yaml`, since 2026-11-01; before that they
were local, git-ignored copies `config_*.yaml` with the same values). Each
inherits `config/config.yaml` through `base:` and overrides only
`subjects.exclude`, `preprocessing.fd_threshold` and `paths.outputs`.
Denoising, timeseries and FC depend only on the FD threshold, so a variant
that shares the threshold with another run sets `paths.upstream`; script
`00_setup/03_link_upstream.py` links those folders and only scripts 30–32
and 40–43 are recomputed. `make sensitivity` runs every variant in `config/variants/`
(`make sensitivity-n67` etc. for one).

Folder history: until 2026-10-30 `outputs/` held the FD 0.5 / N=62
analysis; it is now `outputs_fd05/`, and log entries before 2026-10-30 that
name `outputs/` refer to it.

Robustness atlases (Schaefer 400, Power 264; §4.2) and the descriptive
seed-to-voxel maps (script 44) were run for the primary analysis on
2026-10-30 (`docs/analysis_log.md`); not run for the N=67 variant.
