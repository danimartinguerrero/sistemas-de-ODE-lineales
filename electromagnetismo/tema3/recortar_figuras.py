"""Extrae las figuras del PDF original del Tema 3 como PDF vectoriales.
Uso: python3 recortar_figuras.py   (crea figuras/figNN.pdf)"""
import re, pymupdf as fitz
d = fitz.open('original.pdf')
out = []
for i, p in enumerate(d):
    blocks = [b for b in p.get_text('blocks') if b[4].strip()]
    caps = []
    for b in blocks:
        m = re.match(r'Figura\s+(\d+)\.', b[4].strip())
        if m: caps.append((int(m.group(1)), b))
    for n, cb in caps:
        y_cap = cb[1]
        tope = 66
        for b in blocks:
            if b[3] < y_cap - 1 and (b[2] - b[0]) > 330 and b is not cb and not re.match(r'\(?[a-d]\)', b[4].strip()):
                # bloque de texto ancho por encima: párrafo o pie anterior
                if len(b[4]) > 60 or re.match(r'(Figura|Tabla)', b[4].strip()):
                    tope = max(tope, b[3] + 3)
        r = fitz.Rect(66, tope, 529, y_cap - 3)
        doc = fitz.open(); pg = doc.new_page(width=r.width, height=r.height)
        pg.show_pdf_page(pg.rect, d, i, clip=r)
        doc.save('figuras/fig%02d.pdf' % n); out.append((n, i + 1, [round(v) for v in r]))
for o in out: print(o)
