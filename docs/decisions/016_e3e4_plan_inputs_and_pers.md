# 016 — E3–E4: the analysis plan's FC inputs and emotional reactivity (PERS-S)

**Date:** 2026-11-05. Written and committed before any of the correlations
below were computed. The confirmatory results (H3 included) and the
registered E3–E4 results were known. Primary analysis cohort (N=64,
decision 011).

## Context

Paweł Orłowski (co-author; data collection, Orłowski et al., 2026) commented
on the draft manuscript (e-mail, 2026-11-05): E3–E4 use the H1, H2 and H4
indices but not H3, and the H3 regions could be related to the emotional
reactivity questionnaire collected in the same survey.

- The registered text (osf.io/28mjc) lists six FC inputs for E3–E4: h1a,
  h2a, h2b, h4a, h4b, h4c. Decision 014 used this list.
- The analysis plan the registration refers to for details (vault
  `Projects/psychedelics-rs-fc/plan.md`, April 2026, Analysis 4) lists more:
  H1b, the H3 seed ROI means and the mean of the three Girn pairs (the
  plan's E6, registered E5), all "preregistered FC inputs (no post-hoc
  cluster selection, to avoid circularity)".
- The Perth Emotional Reactivity Scale, short form (PERS-S; Preece et al.,
  2019) was part of the survey (Orłowski et al., 2026, Methods and Table 1);
  `participants_data_final.csv` (OSF 46gmu) has its positive and negative
  reactivity scores (`PERS_Pos`, `PERS_Neg`; maximum 45) for all 67
  participants, none missing. Neither the registration nor the plan names it.

## Decision

1. The registered E3–E4 are unchanged: same inputs, same behaviour, same
   FDR families, same output files.
2. **Plan list (per analysis plan, not in the registered list).** E3–E4
   are repeated with the FC inputs the plan names and the registered list
   omits: `h1b`; the five H3 outcomes `amygdala`, `dACC`, `DLPFC`, `mPFC`,
   `PCC` (each seed's mean FC with its target set, the quantity tested in
   Table 2; all five seeds, not only those that passed FDR); and `e5` (mean
   of the three Girn pairs). The plan's "mean FC within each seed's ROI" is
   read as the confirmatory H3 outcome of each seed. Behaviour as in E3
   (users: lifetime psychedelic experiences, PIQ AMP, PIQ GAP, lifetime
   meditation hours) and E4 (full sample: lifetime psychedelic experiences,
   0 for non-users; lifetime meditation hours). Spearman's ρ and partial
   Spearman's ρ (age, sex, mean FD), each analysis its own BH-FDR family:
   `e3plan` 7 × 4 = 28 pairs, `e4plan` 7 × 2 = 14 pairs.
3. **PERS-S (added, in neither the registration nor the plan).** Positive
   and negative emotional reactivity (`pers_pos`, `pers_neg`) are
   correlated with the five H3 outcomes only, the pairing that motivates the
   question (emotional-processing regions and self-reported emotional
   reactivity): within users (`e3pers`, 5 × 2 = 10 pairs) and in the full
   sample (`e4pers`, 10 pairs), same correlations, covariates and FDR rule.
   As in E4, group is not a covariate in the full sample, so a correlation
   there can partly carry a group difference in both variables; Table 1
   shows PERS-S by group (median and interquartile range, Mann–Whitney U,
   as for meditation).
4. All of the above is exploratory and labelled as in point 2 or 3 wherever
   it is reported. With N = 32 users, a two-tailed test at α = 0.05 has 80 %
   power for |ρ| ≈ 0.48; with N = 64, for |ρ| ≈ 0.34.

## Implementation

`scripts/50_exploratory/52_e3_bb_users.py` and `53_e4_bb_full.py` write the
registered families as before (`group_desc-e3_stats.tsv`,
`group_desc-e4_stats.tsv`) and the new ones next to them
(`group_desc-e3plan_stats.tsv`, `group_desc-e3pers_stats.tsv`,
`group_desc-e4plan_stats.tsv`, `group_desc-e4pers_stats.tsv`).
`participants.load_behaviour` reads `PERS_Pos` and `PERS_Neg`.

## Addendum (2026-11-05, after the first run)

`e4plan` drops lifetime psychedelic experiences and keeps lifetime
meditation hours only (7 pairs). Lifetime use is 0 for every non-user, so
its full-sample correlation restates the group difference already tested in
H1–H4 together with the within-user ranking already tested in `e3plan`; it
answers no question of its own. The dose-dependence test is the within-user
correlation (`e3plan`). The reason is the design, not the result, but the
change was made after the first run had shown that these were the
smallest p values of the family (H3 mPFC, PCC and amygdala, p_FDR
0.056–0.104), so it removes apparent effects rather than adding them. The
registered E4 keeps lifetime use, as registered. Nothing else changes.

## References

Orłowski, P., Domagalik, A., & Bola, M. (2026). Investigating emotional
reactivity in experienced users of psychedelics: A cross-sectional fMRI
study. *Human Brain Mapping*, *47*(5), e70522. https://doi.org/10.1002/hbm.70522

Preece, D., Becerra, R., & Campitelli, G. (2019). Assessing emotional
reactivity: Psychometric properties of the Perth Emotional Reactivity Scale
and the development of a short form. *Journal of Personality Assessment*,
*101*(6), 589–597. (As cited by Orłowski et al., 2026.)
