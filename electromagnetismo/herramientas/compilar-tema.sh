#!/bin/bash
# Compila un tema con fuentes propias (tema0, tema1, tema2, tema3...):
#   herramientas/compilar-tema.sh tema1
# Salida en build/<tema>/. Ejecuta lualatex + biber + lualatex x2.
set -e
cd "$(dirname "$0")/.."
RAIZ=$(pwd)
T=$1
MAIN=$(ls $T/Tema*.tex | head -1)
BASE=$(basename "$MAIN" .tex)
OUT=$RAIZ/build/$T
mkdir -p "$OUT"
cd $T
export TEXINPUTS=".:$RAIZ:$RAIZ/figuras//:"
run() { lualatex -interaction=nonstopmode -halt-on-error -output-directory="$OUT" "$BASE.tex" >/dev/null || { grep -n -A8 "^!" "$OUT/$BASE.log" | head -40; exit 1; }; }
run
if grep -q "addbibresource" "$BASE.tex"; then biber --quiet --input-directory="$OUT" --output-directory="$OUT" "$BASE" >/dev/null || true; fi
run
run
echo "$T: $(pdfinfo "$OUT/$BASE.pdf" | awk '/^Pages/{print $2}') págs, overfull=$(grep -c 'Overfull' "$OUT/$BASE.log"), undefined=$(grep -c 'undefined' "$OUT/$BASE.log")"
