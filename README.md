# psychedelics-rs-fc

Resting-state fMRI functional connectivity analysis comparing naturalistic
psychedelic users (N=33) vs. non-users (N=34), from Orłowski et al. (2025,
*Human Brain Mapping*).

Preregistration amendment: https://osf.io/28mjc (registered 2026-06-24),
amending the original preregistration https://doi.org/10.17605/OSF.IO/CQUJR.
The registered text is mirrored verbatim in
`preregistration/osf_28mjc_registered.md`; every deviation or addition is
listed in `docs/deviations.md`.

## Status

- **Preprocessing and motion QC (§4.1) — done.** Confound regression,
  FD-based spike regression, band-pass filtering; QC-FC criterion,
  distance dependence, between-group motion check. Primary analysis:
  FD 0.3 mm, > 30 % flagged-volume rule, **N=64** (32 users, 32 non-users;
  `docs/decisions/011`).
- **Confirmatory analyses H1–H4 (§3) — done**, with permutation tests,
  Bayes factors and equivalence tests; robustness with Schaefer 400 and
  Power 264 (§4.2); H3 seed-to-voxel maps (descriptive).
- **Sensitivity analyses** — N=67 (FD 0.5), N=62 (decision 009 cohort),
  FD 0.2 (QC only); see `docs/decisions/011`.
- **Exploratory analyses E1–E6** — not yet implemented (docstring stubs).

Results: `docs/analysis_log.md` (dated entries, newest first). Analysis
choices: `docs/decisions/`.

## Running the analysis

```bash
conda env create -f environment.yml
conda activate psychedelics-rs-fc
pip install -e ".[dev]"
cp config/config.template.yaml config/config.yaml   # fill in your local paths
make test                                            # unit tests and lint
make all                                             # full preregistered pipeline
make robustness wholebrain                           # Schaefer 400 / Power 264; seed-to-voxel maps
make exploratory                                     # E1-E6
make sensitivity                                     # motion-path variants (config/variants/)
make kernel notebooks                                # results notebooks and figures
```

Scripts in `scripts/` are numbered in run order and grouped by stage
(`00_setup`, `10_preprocessing`, `20_fc`, `30_qc`, `40_confirmatory`,
`50_exploratory`); `make qc-plots` adds optional visual QC. The
sensitivity variants (`config/variants/*.yaml`) inherit `config/config.yaml`
and change only the FD threshold, the exclusion list and the output folder
(decision 011). `environment.lock.yml` records the exact package
versions used for the reported results. Setup details and conventions:
`CONTRIBUTING.md`.

## Checking a copy of the data

`docs/input_manifest.tsv` lists every input file of the reported results
(fMRIPrep outputs, behavioural table, participant sheet, E6 atlases) with its
size and SHA-256 checksum, relative to the folders set in
`config/config.yaml`. With the data in place, `make check-inputs` confirms
that a copy is identical to the one behind the article.

## Atlases

The Schaefer (2018) and Harvard–Oxford atlases and the Power (2011)
coordinates are fetched by nilearn.
The two subcortical atlases used in E6 are not redistributed here; place them
in the folder set as `paths.atlases` in `config/config.yaml`:

- `saranathan2021/`: thalamic nuclei atlas of Saranathan et al. (2021,
  *Scientific Data*, https://doi.org/10.1038/s41597-021-01062-y), MNI
  maximum-probability maps of the left and right thalamus
  (`Atlas-Thalamus_space-MNI_hemi-{left,right}_label-AllNuclei_desc-MaxProb.nii.gz`).
  Restricted access on Zenodo (https://doi.org/10.5281/zenodo.5499504,
  version 4.3); the authors grant access on request.
- `tian2020/`: Melbourne Subcortex Atlas of Tian et al. (2020, *Nature
  Neuroscience*, https://doi.org/10.1038/s41593-020-00711-6), scale S3, 3T,
  MNI152NLin2009cAsym (`Tian_Subcortex_S3_3T_2009cAsym.nii.gz`,
  `Tian_Subcortex_S3_3T_label.txt`), from https://github.com/yetianmed/subcortex.

## Results notebooks

`notebooks/00` draws the main-text figures (study design, all confirmatory
tests); `notebooks/01–11` present every result as in the manuscript: sample, motion
QC, H1–H4, sensitivity analyses and the exploratory analyses E1–E6. They only
read what the scripts wrote to `outputs/` and the variant folders `outputs_*/`
(nothing is recomputed), run in
under a minute (`make notebooks`, after `make kernel` once) and write the
figures to `reports/figures/` (SVG, PNG, PDF) and the tables to `reports/tables/`.
The executed notebooks are committed, so the results can be read on GitHub
without running anything.

## Licence and citation

MIT (`LICENSE`). To cite the code, see `CITATION.cff`.

## Contact

PI: Karolina Finc — karolinafinc@gmail.com
