# Manuscript

Manuscript and Supplementary Information for the preregistered analysis of
resting-state functional connectivity in naturalistic psychedelic users
(OSF 28mjc). The analysis code, outputs and figures are in the parent
directory of this repository (github.com/human-network-lab/psychedelics-rs-fc);
this folder was its own repository (kfinc/psychedelics-rs-fc-paper) until
2026-11-07 and keeps its history.

```bash
make si-tables # table bodies of the SI and Tables 1-2 from ../outputs* (supplement/make_tables.py)
make numbers   # numbers.tex: every result the text quotes, as a macro (make_numbers.py)
make check-numbers  # no hand-typed result left in Results, Discussion, Methods, SI text
make figures   # copy the PDF figures into figures/ for a standalone bundle (the build reads ../reports/figures)
make           # supplement.pdf, then main.pdf (it cites SI labels)
make watch     # rebuild main.pdf on every save
```

`make si-tables numbers ANALYSIS=/path/to/deposit` rebuilds the tables and
numbers from the derived-data deposit (`make deposit --with-participants` in
the analysis repository) instead of `../outputs*`. The PDFs need a TeX
distribution with `latexmk` and REVTeX 4.2.

Results, Discussion, Methods and the SI text quote results only through the macros of
`numbers.tex` (`$d = \HthreeDmin$--$\HthreeDmax$`); `make_numbers.py` also stops with the
sentence when a statement in words ("three passed FDR correction") no longer
matches the outputs. Design constants (thresholds, priors, versions) stay as
text and are listed in `check_numbers.py`.

## Supplementary Information, as built

Labels `tab:s-*` and `fig:s-*`; `main.tex` cites them through `xr-hyper`, so
the numbers below follow `supplement.tex` automatically.

| Item | Number | Label |
|---|---|---|
| Implementation choices and added analyses | Table S1 | `tab:s-operationalisation` |
| Seeds, targets, overlap | Table S2 | `tab:s-regions` |
| Motion QC path, FD 0.5 / 0.3 / 0.2 mm | Table S3, Fig. S1 | `tab:s-motion`, `fig:s-motion` |
| All 12 confirmatory tests, BF for four prior widths | Table S4 | `tab:s-confirmatory` |
| H2 collapsed labels, H3 overlap included, H4a/b two-tailed | Table S5 | `tab:s-alternative` |
| Per-hypothesis figures H1–H4 | Figs. S2–S5 | `fig:s-h1` … `fig:s-h4` |
| H3 per-target d (the values of Fig. 3b) | Table S6 | `tab:s-h3targets` |
| H3 seed-to-voxel map (mPFC); peaks per seed | Fig. S6, Table S7 | `fig:s-wholebrain`, `tab:s-wholebrain` |
| p FDR per test and variant; forest plot | Table S8, Fig. S7 | `tab:s-sensitivity`, `fig:s-sensitivity` |
| Schaefer 400 and Power 264 in full | Table S9 | `tab:s-atlases` |
| Influential observations | Table S10 | `tab:s-influential` |
| E1–E2 | Table S11, Fig. S8 | `tab:s-e1e2`, `fig:s-e1e2` |
| E3, E4 | Tables S12–S13, Figs. S9–S10 | `tab:s-e3`, `tab:s-e4`, `fig:s-e3`, `fig:s-e4` |
| E3–E4 with the plan's inputs; PERS-S | Tables S14–S15 | `tab:s-e3e4plan`, `tab:s-e3e4pers` |
| E5, E6 | Tables S16–S17, Figs. S11–S12 | `tab:s-e5`, `tab:s-e6`, `fig:s-e5`, `fig:s-e6` |
| COBIDAS checklist | Table S18 | `tab:s-cobidas` |

Built from kfinc/preprint-template (REVTeX, two columns).
