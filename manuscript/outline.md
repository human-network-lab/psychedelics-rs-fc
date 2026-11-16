# Outline

Agreed 2026-10-31. Main text (`main.tex`, `sections/`) and Supplementary
Information (`supplement.tex`, `supplement/`) are written in parallel; this
file is the split between them. Numbers come only from
`../psychedelics-rs-fc/outputs/` and `reports/tables/`.

## Argument

Question: do the network signatures of acute psychedelic effects persist as
trait differences in long-term naturalistic users (≥ 30 days abstinent)?
In a preregistered test (OSF 28mjc) on an independent dataset (Orłowski et
al., 2025), they do not. Within-DMN (H1) and DMN between-network FC (H2) do
not differ; for subcortical–sensorimotor FC (H4) the data favour the absence
of the predicted increase; the transmodal–unimodal signature of Girn et al.
(2026) is null in the exploratory analyses (E5, E6). The one difference is
H3: amygdala, mPFC and PCC seeds are more strongly coupled with
emotional-processing targets in users, a moderate effect that is sensitive
to the parcellation. The text reads the results as a constraint (most such
effects, if present, are smaller than d = 0.5) and says "absent" only where
the Bayes factors and TOST allow it.

## Main text

Order: Introduction, Results, Discussion, Methods (Betzel preprint style).

1. **Abstract** — written last.
2. **Introduction** (4–5 paragraphs)
   1. Acute effects on large-scale networks; the mega-analytic picture (Girn et al., 2026).
   2. Post-acute persistence and the trait question: Barrett et al. (2020), Siegel et al. (2024); EEG null in users (Wójcik et al., 2026, preprint); task fMRI in this cohort (Orłowski et al., 2026).
   3. Few independent datasets and analytic flexibility (McCulloch et al., 2022) → preregistration, Bayes factors, equivalence tests.
   4. This study and what it found.
3. **Results**
   1. Sample and motion — Table 1; one paragraph on the QC-FC path.
   2. Overview — Fig. 1 (`fig-00a_study-design`), Fig. 2 (`fig-00b_confirmatory-overview`), Table 2 (all 12 confirmatory tests).
   3. H1 within-DMN.
   4. H2 DMN between-network.
   5. H4 subcortical–sensorimotor.
   6. H3 seed-based FC of emotional-processing regions — Fig. 3 (`fig-00c_h3-detail`).
   7. Robustness — one paragraph (`table-07`).
   8. Exploratory E1–E6 — text only.
4. **Discussion** (about 5 paragraphs): summary; what the nulls allow us to say (MDE d ≈ 0.70, TOST, BF, EEG); H3 and its limits; acute signature vs trait; limitations (cross-sectional, self-selection, primary substance unknown, no GSR, residual QC-FC, deviations).
5. **Methods**: preregistration and timeline; participants; acquisition and fMRIPrep; denoising; parcellation, networks, seeds; FC indices H1–H4; statistics (ANCOVA, permutations, d, BF, TOST, FDR families); exploratory analyses in brief; deviations table (`docs/deviations.md` on `origin/main` of the analysis repo; deviation 4 = stratification by primary substance not run, because the primary substance was not collected — confirmed by the Orłowski team 2026-11-01, kfinc/psychedelics-rs-fc#12).
6. **Statements**: data and code availability.

## Supplementary Information

- Full operationalisation table (`docs/deviations.md`), including points 1a–h of the code review of 2026-10-31.
- Seed parcel lists (decision 013); seed–target overlap (decision 010).
- Motion QC path (`table-02`, `fig-02`), flagged volumes per group as a count (registered wording).
- Per-hypothesis figures `fig-03` – `fig-06`.
- H3 with overlap included; whole-brain seed-to-voxel maps (`fig-05c`) with peak table.
- H4a/b two-tailed; H2 with collapsed 17-network labels.
- Sensitivity and robustness (`table-07`, `fig-07`): + meditation, N = 67, N = 62 (FD 0.5, 0.3), Schaefer 400, Power 264, influential observations.
- Bayes factors for r ∈ {0.3, 0.5, √2/2, 1.0}.
- Exploratory E1–E6 (`fig-08` – `fig-11`, tables 08–11).
- COBIDAS checklist.
- `fig-05b_h3-targets`: the per-target d of Fig. 3b as a table (Fig. 3b now shows them on the brain).

SI numbering as built in `supplement.tex` (2026-11-04; labels `tab:s-*`,
`fig:s-*`, so `xr-hyper` with `\externaldocument{supplement}` in `main.tex`
would let the main text use `\cref` instead of fixed numbers):

| Item | Number | Label |
|---|---|---|
| Implementation choices and added analyses | Table S1 | `tab:s-operationalisation` |
| Seeds, targets, overlap | Table S2 | `tab:s-regions` |
| Motion QC path, FD 0.5 / 0.3 / 0.2 mm | Table S3, Fig. S1 | `tab:s-motion`, `fig:s-motion` |
| All 12 confirmatory tests, BF for four r | Table S4 | `tab:s-confirmatory` |
| H2 collapsed labels, H3 overlap included, H4a/b two-tailed | Table S5 | `tab:s-alternative` |
| Per-hypothesis figures H1–H4 | Figs. S2–S5 | `fig:s-h1` … `fig:s-h4` |
| H3 per-target d (values of Fig. 3b) | Table S6 | `tab:s-h3targets` |
| H3 seed-to-voxel map (mPFC); peaks per seed | Fig. S6, Table S7 | `fig:s-wholebrain`, `tab:s-wholebrain` |
| p FDR per test and variant; forest plot | Table S8, Fig. S7 | `tab:s-sensitivity`, `fig:s-sensitivity` |
| Schaefer 400 and Power 264 in full | Table S9 | `tab:s-atlases` |
| Influential observations | Table S10 | `tab:s-influential` |
| E1–E2, E3, E4, E5, E6 | Tables S11–S15, Figs. S8–S12 | `tab:s-e1e2` … `tab:s-e6` |
| COBIDAS checklist (where each item is reported) | Table S16 | `tab:s-cobidas` |

## Open (Karolina)

- Final title (working title = the registered one).
- Decision 013 (dACC/DLPFC parcels; primary 7-network labels for H2): needed when the Methods paragraph is written.
- Whether the exploratory results get a small table in the main text.

## To verify while writing

- Direction of acute effects for the H3 seed–target pairs (the registered interpretation rule depends on it).
- Overlap between the Wójcik et al. (2026) sample and this cohort (unverified).
- Methods references without vault notes (≈ 18; via /librarian before Methods).
