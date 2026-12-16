#!/bin/bash
# Compila un complemento: herramientas/compilar-compl.sh guia_t1
# Salida en build/complementos/. Ejecuta lualatex x2 (x3 si hay índice).
set -e
cd "$(dirname "$0")/.."
RAIZ=$(pwd)
B=$1
OUT=$RAIZ/build/complementos
mkdir -p "$OUT"
cd complementos
export TEXINPUTS=".:$RAIZ:$RAIZ/figuras//:"
run() { lualatex -interaction=nonstopmode -halt-on-error -output-directory="$OUT" "$B.tex" >/dev/null || { grep -n -A8 "^!" "$OUT/$B.log" | head -40; exit 1; }; }
run; run; run
echo "$B: $(pdfinfo "$OUT/$B.pdf" | awk '/^Pages/{print $2}') págs, overfull=$(grep -c 'Overfull' "$OUT/$B.log"), undefined=$(grep -c 'undefined' "$OUT/$B.log")"
