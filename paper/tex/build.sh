#!/bin/bash
# Rebuild v13: data -> figures/tables -> sections/*.md -> body.tex -> refs.bib -> main.pdf ; prints errors only
# usage: build.sh [final|A]   (A = layout test with coder A's numbers)
cd "$(dirname "$0")"; SRC=${1:-final}
PY=${PYTHON:-python3}
$PY make_reuse.py >/dev/null && $PY make_results.py $SRC | tail -1 && $PY md2tex.py $SRC && $PY make_bib.py || exit 1
tectonic -X compile main.tex --keep-logs --keep-intermediates 2>&1 | grep -E "^error|^! |Missing character|undefined on input|Overfull .hbox .[0-9]{2,}" | sort | uniq -c | head -20
pdfinfo main.pdf | grep Pages
