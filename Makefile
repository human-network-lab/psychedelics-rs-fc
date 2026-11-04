ANALYSIS ?= ../psychedelics-rs-fc
LATEXMK = latexmk -pdf -interaction=nonstopmode -halt-on-error

all: main.pdf supplement.pdf

# main.tex cites SI labels (xr-hyper), so the SI is built first.
main.pdf: main.tex preprint.sty apa-doi.bst references.bib $(wildcard sections/*.tex figures/*) supplement.pdf
	$(LATEXMK) main.tex

supplement.pdf: supplement.tex preprint.sty apa-doi.bst references.bib $(wildcard supplement/*.tex figures/*)
	$(LATEXMK) supplement.tex

watch:  ## rebuild on every save
	$(LATEXMK) -pvc main.tex

si-tables:  ## regenerate the SI tables from the analysis outputs
	python3 supplement/make_tables.py $(ANALYSIS)

figures:  ## copy the PDF figures from the analysis repository
	cp $(ANALYSIS)/reports/figures/*.pdf figures/

clean:
	latexmk -C

.PHONY: all si-tables figures watch clean
