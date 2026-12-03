#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p build
for i in 1 2; do lualatex -interaction=nonstopmode -halt-on-error -output-directory=build Solitones.tex > build/out.txt 2>&1 || { grep -n "^!" -A5 build/out.txt | head -30; exit 1; }; done
echo "Overfull: $(grep -c 'Overfull' build/Solitones.log || true)"; grep 'Overfull' build/Solitones.log | head; pdfinfo build/Solitones.pdf | grep Pages
