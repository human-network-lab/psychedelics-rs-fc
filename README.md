# preprint-template

Two-column LaTeX template for preprints, in the REVTeX style of the Betzel lab
preprints (`revtex4-2`, `reprint`, A4, numbered references in citation order).

```bash
make         # main.pdf
make watch   # rebuild on every save
make clean
```

- `main.tex`: title, authors, abstract and the order of sections
- `preprint.sty`: fonts (Latin Modern), link colour, DOI links, `\cref`,
  `\beginsupplement` for S-numbered figures and tables
- `sections/`: one file per section; `statements.tex` holds data and code
  availability, acknowledgements, contributions and competing interests
- `figures/`: PDF figures, included by file name
- `references.bib`: BibTeX, style `unsrtnat`

Requires TeX Live with REVTeX and `latexmk`. New preprint: "Use this template"
on GitHub, or `gh repo create <name> --private --template kfinc/preprint-template`.
