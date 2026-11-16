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
make figures   # copy the PDF figures from ../reports/figures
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

Built from kfinc/preprint-template (REVTeX, two columns).
