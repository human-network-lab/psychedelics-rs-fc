LATEXMK = latexmk -pdf -interaction=nonstopmode -halt-on-error

main.pdf: main.tex preprint.sty references.bib $(wildcard sections/*.tex figures/*)
	$(LATEXMK) main.tex

watch:  ## rebuild on every save
	$(LATEXMK) -pvc main.tex

clean:
	latexmk -C

.PHONY: watch clean
