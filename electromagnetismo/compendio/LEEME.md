# Volumen completo de Electromagnetismo I

1. `python3 portada_asignatura.py` genera `../figuras/portadas/portada_asignatura.pdf` (campo de tres cargas).
2. `python3 generar.py indice` calcula la paginación y escribe `entradas.tex`.
3. Compilar la portada y el índice desde esta carpeta (dos pasadas):
   `TEXINPUTS=".:..:../figuras//:../complementos:" lualatex -output-directory=build portada_indice.tex`
4. `python3 generar.py unir` une portada e índice con los temas y complementos de `../build/`
   (destinos nombrados convertidos en explícitos, marcadores y enlaces del índice) y escribe
   `Electromagnetismo I. Apuntes completos.pdf` en la raíz del repositorio.

Antes hay que tener compilados los temas (`../build/tema0..3/`, `herramientas/temas.sh` para los Temas 4–6)
y los complementos (`herramientas/compilar-compl.sh <nombre>`).
Si el índice cambia de número de páginas, repetir los pasos 2–4 (generar.py lee las páginas previas del PDF compilado).

Orden: Tema 0 · Expresiones matemáticas · Tema 1 · guía de métodos, cuestiones de fondo, distribuciones,
delta de Dirac e hilo infinito · Tema 2 · Tema 3 · guía de métodos · Tema 4 · Tema 5 (partes 1 y 2) ·
Tema 6 (partes I y II) · Formulario (apéndice).
