#!/usr/bin/env bash
# Uso: ./compilar.sh documento.tex [dir_build]
set -u
TEX="$1"; BUILD="${2:-build}"; NAME="$(basename "$TEX" .tex)"
mkdir -p "$BUILD"
for i in 1 2; do
  lualatex -interaction=nonstopmode -halt-on-error -output-directory="$BUILD" "$TEX" > "$BUILD/pass$i.log" 2>&1 || { echo "ERROR en pasada $i"; grep -n -A6 "^!" "$BUILD/$NAME.log" | head -40; exit 1; }
done
cp "$BUILD/$NAME.pdf" "$(dirname "$TEX")/"
LOG="$BUILD/$NAME.log"
echo "Páginas: $(pdfinfo "$BUILD/$NAME.pdf" | awk '/Pages/{print $2}')"
echo "Desbordes > 1pt:"; grep -E "Overfull \\\\hbox \(([1-9][0-9]*\.[0-9]+|[1-9])pt" "$LOG" -A1 | head -30 || true
echo "Overfull vbox:"; grep -c "Overfull \\\\vbox" "$LOG" || true
echo "Referencias indefinidas:"; grep -E "undefined|Undefined" "$LOG" | sort -u | head || true
echo "Fuentes:"; grep -E "Font shape|not available|substitut" "$LOG" | sort -u | head || true
rm -f "$BUILD"/hoja-*.png
pdftoppm -r 45 -png "$BUILD/$NAME.pdf" "$BUILD/hoja"
