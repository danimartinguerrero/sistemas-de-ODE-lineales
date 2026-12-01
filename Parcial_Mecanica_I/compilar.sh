#!/bin/bash
# Uso: ./compilar.sh documento.tex [dir_build]
set -e
TEX="$1"; B="${2:-build}"; N="${TEX%.tex}"
mkdir -p "$B"
for i in 1 2; do lualatex -interaction=nonstopmode -halt-on-error -output-directory="$B" "$TEX" > "$B/$N.out.log" 2>&1 || { tail -40 "$B/$N.out.log"; exit 1; }; done
cp "$B/$N.pdf" .
echo "Desbordes >1pt:"; grep -E "Overfull" "$B/$N.log" | awk '{gsub(/[()pt]/,"",$3); if ($3+0>1) print}' || true
echo "Indefinidas:"; grep -c -E "undefined" "$B/$N.log" || true
echo "Fuentes:"; grep -E "Font shape .* (undefined|substituted)" "$B/$N.log" | sort -u || true
rm -f "$B"/hoja-*.png; pdftoppm -r 60 -png "$N.pdf" "$B/hoja"
