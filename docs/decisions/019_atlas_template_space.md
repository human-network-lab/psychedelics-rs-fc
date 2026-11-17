# 019 — Atlases in the template space of the data: overlap check and sensitivity variant

**Date:** 2026-11-17, after the confirmatory results and before any atlas in
MNI152NLin2009cAsym has been applied to the data. Not registered; an added
sensitivity analysis, with one rule for changing the primary analysis fixed
in advance.

## Context

The BOLD data are in MNI152NLin2009cAsym (fMRIPrep, native 3 mm grid). The
Schaefer 2018 and Harvard–Oxford atlases are fetched through nilearn in FSL's
MNI152NLin6Asym and resampled to the BOLD grid by nearest neighbour on the
image affines, without a template-to-template warp (Methods, Functional
connectivity; audit 2026-10-29, §1.3). Both templates average the same 152
brains but were built with different nonlinear registration, so a region can
sit slightly off its structure in the data. The offset is the same for every
participant and cannot by itself create a group difference, but it can blur
regions, most of all small subcortical ones. Iga Adamska-Stolarczyk raised
the question on 2026-11-17.

The registration names the atlases (Schaefer 200; Harvard–Oxford, 50 %
threshold), not their template space. TemplateFlow distributes the same
atlases in MNI152NLin2009cAsym: Schaefer 2018 (200 and 400 parcels, 7 and 17
networks) and Harvard–Oxford cortical and subcortical at the same thresholds.

The H3 effects lie near the FDR threshold (p_FDR 0.045–0.058 across
variants), so the choice between the two versions must not depend on group
results. This decision fixes it before either the overlap or the variant is
computed.

## Decision

1. **Atlases.** Schaefer 2018, 200 parcels, 17 and 7 networks, and
   Harvard–Oxford cortical and subcortical at the 50 % threshold, in
   MNI152NLin2009cAsym at 2 mm, from TemplateFlow. Stored in
   `paths.atlases/templateflow/` with checksums in `docs/input_manifest.tsv`,
   as for the E6 atlases. Label tables are checked against the nilearn
   versions before use. Seeds, targets and network sets are defined by name,
   as now (`seeds.py`, scripts 40–43), and decision 010 applies unchanged.

2. **Overlap, computed first.** On the BOLD grid, for every unit that enters
   a confirmatory test, before the decision 010 split: H1, the DN_A set and
   the mPFC and PCC sets; H2, the DMN, CON and SN sets of the 7-network
   labels; H3, the five seeds and the seven targets; H4, the caudate, putamen
   and thalamus seeds and the SMN_B set. For each unit, *containment* is the
   share of its voxels in the current version that lie in the same unit in
   the 2009cAsym version. Dice is reported alongside, descriptively. No group
   data are read in this step. Output: `outputs/qc/atlas_space_overlap.tsv`.

3. **Rule, fixed now.** Each unit gets its own reference: the mean
   containment of the unit in the current version with itself shifted by one
   voxel of the BOLD grid (3 mm), over the six axis directions. If every unit
   has a containment at or above its reference, the primary analysis stays as
   it is and the 2009cAsym version is run as a sensitivity variant. If any
   unit falls below its reference, the confirmatory analysis as a whole moves
   to the 2009cAsym atlases, with an entry in the deviations table, and the
   current version becomes the sensitivity variant. The whole analysis
   switches, not single tests, so that all hypotheses rest on one set of
   atlases. The reference means that a mismatch between the templates is
   tolerated up to one voxel of the data; it adapts to the size and shape of
   each unit, which a single fixed share would not. The outcome of the rule
   is written into this file and committed before step 4.

4. **Variant.** `config/variants/tpl2009c.yaml` (outputs in
   `outputs_tpl2009c/`; denoised data linked from `outputs/`): the primary
   cohort, denoising, covariates and tests, with the 2009cAsym atlases
   (`parcellation.atlas_space`); scripts 20–22, QC and 40–43. The statistical
   logic of 40–43 is unchanged. Reported with the other variants
   (Supplementary sensitivity table and forest plot), the overlap table in
   the SI, one sentence in Methods and one in Results.

5. **Not covered.** The Schaefer 400 and Power 264 robustness runs,
   exploratory analyses E1–E6, the whole-brain seed-to-voxel maps and QC-FC
   stay as run. If the rule in 3 moves the primary analysis, the Schaefer 400
   run is repeated in 2009cAsym as well; Power 264 stays, its coordinates
   come from an older template (analysis log, 2026-10-29).

## Result

**Overlap (2026-11-17, script 39, before the variant).** The TemplateFlow
Schaefer parcels match nilearn's by label value (every parcel's best spatial
match has the same value); the names differ only because TemplateFlow's table
comes from an earlier Schaefer release, so nilearn's names are used. Every
Harvard–Oxford label used keeps its FSL value. Containment ranged from 0.83
(SN, dACC) to 0.97 (thalamus); every unit was above its one-voxel reference,
which ranged from 0.57 (parahippocampal) to 0.82 (thalamus). The margins were
smallest in the cortical parcel sets (DN_A 0.84 against 0.77, SN 0.83 against
0.77, dACC 0.83 against 0.78). The amygdala kept 0.92 of its voxels
(reference 0.69, Dice 0.90). Under rule 3 the primary analysis stays and the
2009cAsym version runs as a sensitivity variant. Table:
`outputs/qc/atlas_space_overlap.tsv`.

**Variant (2026-11-17, `make sensitivity-tpl2009c`, N = 64).** Every
conclusion of H1–H4 is unchanged. H3: the amygdala, mPFC and PCC pass FDR
correction as in the primary analysis (d 0.59, 0.69, 0.62 against 0.58, 0.68,
0.58; p_FDR 0.041, 0.033, 0.033 against 0.045, 0.043, 0.045); DLPFC and dACC
do not. H1 and H2: no test passes correction; DMN–SN BF₀₁ 3.31 (3.26). H4:
caudate and putamen BF₀₁ 8.73 and 4.30 against the predicted increase (8.08,
4.66), thalamus BF₀₁ 3.70 (3.91). Two equivalence tests cross 0.05: dACC
TOST p 0.061 (primary 0.031) and thalamus 0.053 (0.029), while their Bayes
factors still favour no difference (3.62, 3.70); putamen stays equivalent
(0.033). The same borderline behaviour of the TOST at d = ±0.5 shows in the
other variants (putamen 0.043 → 0.051 without the two uncorrected runs,
decision 017).
