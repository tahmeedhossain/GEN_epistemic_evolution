#!/usr/bin/env bash
# Build the paper and pack the files arXiv needs into arxiv_source.tar.gz.
set -euo pipefail
cd "$(dirname "$0")"
python3 ../scripts/paper_tables.py
rm -f main.aux main.bbl main.blg main.log main.out
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
bibtex main >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
if grep -q "\[Author name\]" main.tex; then
  echo "Warning: the author placeholders in main.tex are still unfilled." >&2
fi
figs=$(grep -o 'figures/[A-Za-z0-9_.-]*' main.tex | sort -u)
tar -czf arxiv_source.tar.gz main.tex main.bbl numbers.tex tab_*.tex $figs
echo "Wrote arxiv_source.tar.gz with:"; tar -tzf arxiv_source.tar.gz
