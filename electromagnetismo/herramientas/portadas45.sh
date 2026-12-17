#!/bin/bash
# Compila las portadas de los Temas 4 y 5 (carpeta portadas/) con el diseño de los
# demás temas y sustituye con ellas la primera página de los PDF convertidos.
# La ilustración del Tema 4 (figuras/portadas/portada_t4.png) es la del original.
set -e
cd "$(dirname "$0")/.."
R=$(pwd); mkdir -p build/portadas
for t in portada_t4 portada_t5; do
  (cd portadas && TEXINPUTS=".:$R:$R/figuras//:$R/complementos:" \
     lualatex -interaction=nonstopmode -halt-on-error -output-directory="$R/build/portadas" $t.tex >/dev/null) \
     || { grep -A6 "^!" build/portadas/$t.log | head -20; exit 1; }
done
python3 - <<'PY'
import pikepdf
for destino, portada in [("build/temas/T4.pdf", "build/portadas/portada_t4.pdf"),
                         ("build/temas/T5_p1.pdf", "build/portadas/portada_t5.pdf")]:
    with pikepdf.open(destino, allow_overwriting_input=True) as pdf, pikepdf.open(portada) as src:
        pdf.pages[0] = src.pages[0]
        pdf.save(destino)
print("portadas 4 y 5 sustituidas")
PY
