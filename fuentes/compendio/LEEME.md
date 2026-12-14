# Volumen completo de la asignatura

1. `portada_asignatura.py` genera `../figuras/portada_asignatura.png` (atractor de Lorenz).
2. `python3 generar.py indice` calcula la paginación y escribe `entradas.tex`.
3. Compilar `portada_indice.tex` desde esta carpeta: `TEXINPUTS=..: lualatex -output-directory=build portada_indice.tex` (dos pasadas).
4. `python3 generar.py unir` une portada e índice con los PDF de los temas sin modificarlos
   (los destinos nombrados se convierten en destinos explícitos para que los enlaces y marcadores
   de cada tema no choquen entre sí) y añade marcadores y enlaces del índice.

Los PDF de los temas 1–7 se leen del repositorio ODE (`/home/user/danimartinguerrero/ode`); el tema 8,
la demostración de existencia de la transformada de Laplace, la guía de variación de las constantes y el
apéndice de ampliaciones y demostraciones se compilan en este repositorio (`fuentes/`). Los documentos del
autor que se incluyen tal cual («Simetría y ansatz», «Convolución») están en `externos/`.

Orden del volumen: temas 1–4 · complementos al tema 4 · temas 5–7 · complementos al tema 7 · tema 8 · apéndice.
Cada complemento lleva en `generar.py` el tema al que acompaña (último campo de cada entrada).

## Versión para imprimir

`python3 imprimible.py "<volumen>.pdf" "<volumen> (versión para imprimir).pdf"` (requiere `pikepdf`)
convierte el volumen al fondo blanco: invierte la luminosidad de cada color en OKLab conservando el
tono, tanto en los operadores de color del PDF como en las imágenes incrustadas. Texto, fórmulas y
figuras vectoriales siguen siendo vectoriales; paginación, enlaces y marcadores no cambian.
