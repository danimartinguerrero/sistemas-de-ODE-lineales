#!/bin/bash
# Genera en build/temas/ los Temas 4, 5 y 6 en versión clara.
#  - Los PDF oscuros originales (repositorio electro) se convierten con claro.py.
#  - Las segundas partes de los Temas 5 y 6 se compilan desde tema5/ y tema6/.
# Uso: herramientas/temas.sh RUTA_AL_REPOSITORIO_ELECTRO
set -e
cd "$(dirname "$0")/.."
E="${1:?ruta al repositorio electro}"
mkdir -p build/temas
./compilar.sh tema5/Tema5_parte2.tex
./compilar.sh tema6/Tema6_parte2.tex
python3 herramientas/claro.py --texto-negro "$E/Tema 4. Materiales dieléctricos (oscuro).pdf" build/temas/T4.pdf
python3 herramientas/claro.py --texto-negro "$E/Tema 5. Energía y fuerzas parte 1 oscuro (2).pdf" build/temas/T5_p1.pdf
python3 herramientas/claro.py --texto-negro --mapa-suave=1206x906 "$E/Tema6_TeoriaPotencial_ParteI.pdf" build/temas/T6_p1.pdf
# los azules de la paleta oscura pasan al azul petróleo del curso
for t in T4 T5_p1 T6_p1; do
  python3 herramientas/tono.py build/temas/$t.pdf build/temas/${t}_t.pdf && mv build/temas/${t}_t.pdf build/temas/$t.pdf
done
# pies de figura que nombran colores del original oscuro
python3 herramientas/pies.py build/temas/T6_p1.pdf build/temas/T6_p1_t.pdf && mv build/temas/T6_p1_t.pdf build/temas/T6_p1.pdf
# portadas de los Temas 4 y 5 con el diseño común
bash herramientas/portadas45.sh
python3 - <<'PY'
from pypdf import PdfWriter
for t, partes in {"T5": ["build/temas/T5_p1.pdf", "build/Tema5_parte2.pdf"],
                  "T6": ["build/temas/T6_p1.pdf", "build/Tema6_parte2.pdf"]}.items():
    w = PdfWriter()
    for p in partes:
        w.append(p)
    w.write(f"build/temas/{t}.pdf")
print("ok")
PY
