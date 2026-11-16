ANALYSIS ?= ..
LATEXMK = latexmk -pdf -interaction=nonstopmode -halt-on-error

all: main.pdf supplement.pdf

# main.tex cites SI labels (xr-hyper), so the SI is built first.
main.pdf: main.tex preprint.sty apa-doi.bst references.bib numbers.tex $(wildcard sections/*.tex tables/*.tex figures/*) supplement.pdf
	$(LATEXMK) main.tex

supplement.pdf: supplement.tex preprint.sty apa-doi.bst references.bib numbers.tex $(wildcard supplement/*.tex supplement/tables/*.tex figures/*)
	$(LATEXMK) supplement.tex

watch:  ## rebuild on every save
	$(LATEXMK) -pvc main.tex

si-tables:  ## regenerate the SI tables and Tables 1-2 from the analysis outputs
	python3 supplement/make_tables.py $(ANALYSIS)

numbers:  ## regenerate numbers.tex, the results quoted in the text, from the analysis outputs
	python3 make_numbers.py $(ANALYSIS)

check-numbers:  ## no hand-typed result in Results, Discussion, Methods and the SI text
	python3 check_numbers.py

figures:  ## copy the PDF figures from the analysis repository
	cp $(ANALYSIS)/reports/figures/*.pdf figures/

clean:
	latexmk -C

.PHONY: all si-tables numbers check-numbers figures watch clean
