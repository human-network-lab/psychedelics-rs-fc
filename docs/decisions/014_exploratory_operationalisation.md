# 014 — Exploratory analyses E1–E6: operationalisation

**Date:** 2026-10-31. The choices below were agreed (PI) before the
exploratory scripts were run; the note was written the same day, after the
runs. Primary analysis cohort (N=64, decision 011).

The registered amendment (OSF 28mjc, §4.5) names E1–E6 and refers to the
analysis plan for details (vault `Projects/psychedelics-rs-fc/plan.md`,
April 2026). The plan numbers them differently (its E5 is a task-based
analysis that was dropped, its E6 is the registered E5); this repository
uses the registered numbering.

## Common to all

- Group comparisons (E1, E2, E5, E6) use the confirmatory machinery
  (`stats.compare_family`): ANCOVA with age, sex and mean FD, permutation
  test (10,000), Cohen's d, JZS Bayes factors, TOST (SESOI d = 0.5),
  two-tailed, BH-FDR within each family. The plan named a permutation
  t-test; the ANCOVA keeps the exploratory tables in the same format as
  the confirmatory ones and adjusts for motion.
- Exploratory throughout: no confirmatory inference, no correction across
  E-analyses.

## E1 — graph measures (`graph.py`, script 50)

- Graph: Fisher-z FC, negative edges and diagonal set to 0, weights kept
  (plan: weighted positive graphs, Luppi et al. 2024). Sensitivity: the
  same graph at 10 % proportional density (plan item 3). OMST filtering
  (plan item 2) and absolute weights (item 4) are not run.
- Modularity: Q of the consensus partition (Lancichinetti & Fortunato,
  2012; 100 Louvain runs, τ = 0.5; seed from `statistics.random_seed`).
  Implemented in `graph.consensus_partition` because bctpy's
  `consensus_und` fails with NumPy 2.
- Global efficiency: weighted, lengths 1/w (bctpy `efficiency_wei`).
- Mean strength: node strength averaged over nodes.
- Participation coefficient: a priori Yeo 17-network labels as the
  partition (not the data-driven modules), so that the partition is the
  same for every subject; averaged over all nodes.
- One FDR family of the four measures per graph.

## E2 — DMN participation (script 51)

Participation coefficient as in E1, averaged over DN_A parcels (DefaultA,
the DMN of H1a) and over all default-network parcels (DefaultA/B/C); one
FDR family per graph. The plan's a priori unimodal nodes are not added.

## E3–E4 — brain–behaviour (scripts 52–53)

- FC inputs as registered: h1a, h2a, h2b, h4a, h4b, h4c (values written by
  scripts 40–43). The plan's longer list (H1b, H3 ROI means, the E5 mean)
  is not used; the registered list is shorter.
- Behaviour from `participants_data_final.csv` (Orłowski et al., 2026,
  OSF 46gmu, downloaded 2026-10-31; `subjects.behaviour_csv`): lifetime
  number of psychedelic experiences (`lt_psychedelics`), PIQ subscales
  AMP and GAP (users only; the file has no PIQ total), and
  `Meditation_index`, which is lifetime meditation in hours: Orłowski et
  al. (2025) asked for practice duration, session frequency and session
  length, and report it as "Lifetime meditation in hours" (Table 1; the
  users' median 18 h, IQR 48.7, and the non-users' IQR 28 match this
  file exactly; the non-users' median is printed as 60.5 there and is
  4.67 here, most likely a typo in the table). Named `meditation_hours`
  in the code.
  Subject IDs match all 67 participants; group labels agree; one age
  differs by a year (`sub-02`: 26 in the scheduling sheet, 25 here; the
  scheduling sheet is used for covariates).
- E3 (users, N=32): 6 FC inputs × 4 measures. E4 (N=64): 6 × 2 (lifetime
  psychedelics, 0 for non-users; lifetime meditation hours).
- Spearman's ρ (registered) and partial Spearman's ρ controlling for age,
  sex and mean FD (the plan's partial correlations used age and sex; mean
  FD is added as in every FC model). FDR over all pairs of each analysis.

## E5 — transmodal–unimodal FC (script 54)

Girn et al. (2026) name networks of the Schaefer–Yeo 17-network atlas:
DN_A = DefaultA, FPN_A = ContA, VIS_A/B = VisCent/VisPeri, SMN_A/B =
SomMotA/B, DAN_A/B = DorsAttnA/B. Outcomes, following the plan:

- `e5`: mean of the three a priori pairs DN_A–VIS_B, DN_A–SMN_B,
  FPN_A–SMN_B (primary);
- `e5pair*`: the three pairs, one FDR family;
- `e5broad`: transmodal {DN_A, DN_B, FPN_A, FPN_B} × unimodal {VIS_A,
  VIS_B, SMN_A, SMN_B}; `e5broaddan` adds DAN_A/B to the unimodal side,
  since Girn et al. group DAN with the sensorimotor circuits (the plan's
  contingency); one FDR family.

## E6 — thalamic nuclei (script 55)

Ventral (vTHA) and dorsal (dTHA) thalamus to SMN_B, computed as H4c: the
mean signal of each nucleus group is correlated with every SomMotB parcel and
the Fisher-z values are averaged. Nucleus masks are resampled to the 3 mm
BOLD grid with trilinear interpolation, and a voxel goes to the group with the
highest interpolated value if it is at least 0.5 (`seeds.masks_on_grid`).
Interpolation samples each voxel at its centre, so from the 0.5 mm Saranathan
maps this is close to nearest-neighbour sampling, not a coverage fraction
(corrected 2026-11-01; the earlier wording said "by coverage"). Compared with
true coverage ≥ 50 %: vTHA 155 vs 151 voxels, dTHA 263 vs 237, 93–97 % of
voxels shared. FDR over {vTHA, dTHA} within each atlas; two-tailed.

- **Primary, as registered: Saranathan et al. (2021)**, MNI MaxProb maps
  (MNI152 2009b, 0.5 mm; Zenodo 10.5281/zenodo.5499504, access granted
  2026-10-31). vTHA = VA, VLa, VLP, VPL (the ventral motor and
  somatosensory relay nuclei); dTHA = AV, MD, Pul (anterior, mediodorsal,
  pulvinar). Not used: LGN, MGN (sensory relays), CM (intralaminar), Hb, MTT;
  VPM, CL and LD are not in the MNI maps. On the BOLD grid: vTHA 155,
  dTHA 263 voxels.
- **Sensitivity: Tian et al. (2020) subcortex S3**, MNI152 2009cAsym, 2 mm
  (github.com/yetianmed/subcortex, downloaded 2026-10-31), the thalamic
  parcellation Girn et al. (2026) used for vTHA/dTHA (their Methods: S3 for
  the thalamus). vTHA = THA-VPm, THA-VPl, THA-VAi, THA-VAs; dTHA = THA-DAm,
  THA-DAl, THA-DP (both hemispheres). The grouping is given by the parcel
  names. On the BOLD grid: vTHA 486, dTHA 322 voxels. Not registered; a
  deviation in the sense of an added analysis (docs/deviations.md).
