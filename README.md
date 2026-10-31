# psychedelics-rs-fc

Resting-state fMRI functional connectivity analysis comparing naturalistic
psychedelic users (N=33) vs. non-users (N=34), from Orłowski et al. (2025,
*Human Brain Mapping*).

Preregistration amendment: https://osf.io/28mjc (registered 2026-06-24),
amending the original preregistration https://doi.org/10.17605/OSF.IO/CQUJR

## Status

- **Preprocessing (§4.1) — done.** Confound regression, FD-based scrubbing,
  bandpass filtering, visual QC diagnostics.
- **Motion QC (§4.1) — done.** QC-FC criterion, distance-dependence,
  between-group motion check / matching. Groups are already motion-matched
  (N=67, no exclusions needed).
- **FC computation (§4.2-4.3)** — parcellation and FC matrices done; seed
  timeseries (`scripts/20_fc/22_seed_timeseries.py`, needed for H3/H4) not yet
  built.
- **Confirmatory (H1-H4) and exploratory (E1-E6) analyses** — not yet
  implemented (docstring stubs only).

See `docs/analysis_log.md` for dated result entries and
`docs/decisions/` for non-trivial analysis choices made along the way.

## Getting started

See `CONTRIBUTING.md` for environment setup, the full pipeline run order,
and repo conventions. In short:

```bash
conda env create -f environment.yml
conda activate psychedelics-rs-fc
pip install -e .
cp config/config.template.yaml config/config.yaml   # fill in your local paths
pytest tests/
```

## Contact

PI: Karolina Finc — karolinafinc@gmail.com