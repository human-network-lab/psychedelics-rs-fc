ANALYSIS ?= ../psychedelics-rs-fc
LATEXMK = latexmk -pdf -interaction=nonstopmode -halt-on-error

main.pdf: main.tex preprint.sty apa-doi.bst references.bib $(wildcard sections/*.tex figures/*)
	$(LATEXMK) main.tex

watch:  ## rebuild on every save
	$(LATEXMK) -pvc main.tex

figures:  ## copy the PDF figures from the analysis repository
	cp $(ANALYSIS)/reports/figures/*.pdf figures/

clean:
	latexmk -C

.PHONY: figures watch clean
