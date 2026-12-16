"""Desplaza el tono de los azules de un PDF hacia el azul petróleo del curso.
Uso: python3 tono.py entrada.pdf salida.pdf [grados]   (por defecto -22)
Reescribe los operadores rg/RG (y sc/SC de 3 componentes) de las páginas y
de los Form XObject; deja intactas imágenes y sombreados."""
import sys, colorsys, pikepdf

def gira(rgb, d):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    hd = h * 360
    if s > 0.12 and 185 <= hd <= 235:
        peso = 1.0 if 195 <= hd <= 228 else 0.5
        h = ((hd + d * peso) % 360) / 360
    return colorsys.hls_to_rgb(h, l, s)

def proceso(obj, d, vistos):
    if obj.objgen in vistos: return
    vistos.add(obj.objgen)
    ops = []
    for operands, op in pikepdf.parse_content_stream(obj):
        o = str(op)
        if o in ('rg', 'RG') or (o in ('sc', 'SC', 'scn', 'SCN') and len(operands) == 3 and all(isinstance(x, (int, float, pikepdf.objects.Object)) for x in operands)):
            try:
                rgb = [float(x) for x in operands]
                operands = [round(v, 4) for v in gira(rgb, d)]
            except Exception:
                pass
        ops.append((operands, op))
    obj.write(pikepdf.unparse_content_stream(ops))
    res = obj.get('/Resources')
    if res is not None and '/XObject' in res:
        for k, x in res.XObject.items():
            if x.get('/Subtype') == '/Form':
                proceso(x, d, vistos)

ent, sal = sys.argv[1], sys.argv[2]
d = float(sys.argv[3]) if len(sys.argv) > 3 else -22
pdf = pikepdf.open(ent)
vistos = set()
for p in pdf.pages:
    p.contents_coalesce()
    proceso(p.Contents, d, vistos)
    for k, x in p.Resources.get('/XObject', {}).items():
        if x.get('/Subtype') == '/Form':
            proceso(x, d, vistos)
pdf.save(sal)
