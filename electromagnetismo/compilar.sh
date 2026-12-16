#!/bin/bash
# Compila un .tex con LuaLaTeX (dos pasadas) en build/ y lo informa.
cd "$(dirname "$0")"
f="$1"; n="${f%.tex}"; mkdir -p build
for i in 1 2; do TEXINPUTS=".:$(pwd):$(pwd)/figuras//:" lualatex -interaction=nonstopmode -halt-on-error -output-directory=build "$f" >/dev/null 2>&1 || { grep -n "^!" -A8 "build/$(basename $n).log" | head -30; exit 1; }; done
echo "$(basename $n): $(pdfinfo build/$(basename $n).pdf | awk '/^Pages/{print $2}') págs, overfull: $(grep -c 'Overfull' build/$(basename $n).log), undefined: $(grep -c 'undefined' build/$(basename $n).log)"
