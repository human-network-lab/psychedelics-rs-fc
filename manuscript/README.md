# Manuscript

Manuscript and Supplementary Information for the preregistered analysis of
resting-state functional connectivity in naturalistic psychedelic users
(OSF 28mjc). The analysis code, outputs and figures are in the parent
directory of this repository (github.com/human-network-lab/psychedelics-rs-fc);
this folder was its own repository (kfinc/psychedelics-rs-fc-paper) until
2026-11-07 and keeps its history.

```bash
make si-tables # SI table bodies from ../outputs* (supplement/make_tables.py)
make figures   # copy the PDF figures from ../reports/figures
make           # supplement.pdf, then main.pdf (it cites SI labels)
make watch     # rebuild main.pdf on every save
```

Built from kfinc/preprint-template (REVTeX, two columns).
