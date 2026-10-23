# Paper

`main.tex` is the source of *Electromagnetism as a growing network: a reading-indexed graph of observables, models and states from Coulomb's law to quantum electrodynamics*.

## Build

```bash
python3 ../scripts/paper_tables.py   # numbers.tex and tab_*.tex from ../data/statistics.json
latexmk -pdf main.tex                # or: pdflatex, bibtex, pdflatex, pdflatex
```

Every number quoted in the text is a macro defined in `numbers.tex`, and the tables are generated, so the paper cannot drift from the data. `verify_bib.py` checks every DOI in `references.bib` against Crossref and writes `bib_verification.md`.

## Before submitting to arXiv

1. Replace the placeholders `[Author name]`, `[Affiliation]` and `[e-mail address]` in `main.tex` (and in `../CITATION.cff` and `../LICENSE`).
2. Read the paper through; the content was prepared with AI assistance and the author is responsible for it.
3. Run `./make_arxiv_bundle.sh`. It rebuilds the PDF and packs `main.tex`, `main.bbl`, `numbers.tex`, the `tab_*.tex` files and the figures into `arxiv_source.tar.gz`.
4. Upload that archive. Do not upload the PDF: arXiv rejects PDFs produced from TeX source and compiles the source itself. The `.bbl` file is included because arXiv does not run BibTeX on every submission.

Suggested categories: physics.hist-ph (History and Philosophy of Physics), cross-listed to physics.ed-ph (Physics Education).
