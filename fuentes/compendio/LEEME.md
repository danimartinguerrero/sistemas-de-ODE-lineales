# Volumen completo de la asignatura

1. `portada_asignatura.py` genera `../figuras/portada_asignatura.png` (atractor de Lorenz).
2. `python3 generar.py indice` calcula la paginación y escribe `entradas.tex`.
3. Compilar `portada_indice.tex` desde esta carpeta: `TEXINPUTS=..: lualatex -output-directory=build portada_indice.tex` (dos pasadas).
4. `python3 generar.py unir` une portada e índice con los PDF de los temas sin modificarlos
   (los destinos nombrados se convierten en destinos explícitos para que los enlaces y marcadores
   de cada tema no choquen entre sí) y añade marcadores y enlaces del índice.

Los PDF de los temas se leen del repositorio ODE (`/home/user/danimartinguerrero/ode`); los
complementos del tema 4 son la guía de variación de las constantes y «Simetría y ansatz».
