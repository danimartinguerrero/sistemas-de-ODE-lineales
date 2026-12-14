# Versión para imprimir (fondo blanco) de cualquier PDF con el estilo oscuro de los apuntes.
#
# Invierte la luminosidad de cada color en el espacio perceptual OKLab conservando el tono
# (negro -> blanco, texto claro -> casi negro, azul claro -> azul oscuro, dorado -> ocre...).
# Se aplica a los operadores de color de los flujos de contenido (rg, RG, g, G) y, píxel a
# píxel, a las imágenes incrustadas (portadas, figuras de matplotlib, logotipo). El texto, las
# fórmulas y los trazados siguen siendo vectoriales, y los enlaces y marcadores no cambian.
#
#   python3 imprimible.py entrada.pdf salida.pdf
import sys, io, zlib
import numpy as np
import pikepdf
from PIL import Image

# ---------- color ----------
def _lin(c):  return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def _gam(c):  return np.where(c <= 0.0031308, 12.92*c, 1.055*np.clip(c, 0, None)**(1/2.4)-0.055)
M1 = np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
M2 = np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])
M2i, M1i = np.linalg.inv(M2), np.linalg.inv(M1)

def transformar(rgb, umbral=0.07):
    """rgb: array (...,3) en [0,1]. Devuelve el color 'claro' equivalente."""
    lab = (np.cbrt(_lin(rgb) @ M1.T)) @ M2.T
    L, ab = lab[..., :1], lab[..., 1:]
    # curva de luminosidad: fondos oscuros -> casi blanco, texto claro -> casi negro
    # (los fondos de las cajas quedan muy claros, y el texto, en un negro suave que no es 100 % tinta)
    Ln = np.interp(L, [0.0, umbral, max(0.17, umbral+0.05), 0.30, 0.50, 0.70, 0.80, 0.94, 1.0],
                      [1.0, 1.0, 0.965, 0.90, 0.72, 0.45, 0.34, 0.15, 0.08])
    # croma: algo más de saturación al oscurecer, para que el color se siga leyendo
    ab = ab*1.12
    out = None
    for _ in range(8):                       # recorte de gama reduciendo croma
        lms = (np.concatenate([Ln, ab], -1) @ M2i.T)**3
        lin = lms @ M1i.T
        bad = ((lin < -1e-4) | (lin > 1+1e-4)).any(-1, keepdims=True)
        out = lin
        if not bad.any(): break
        ab = np.where(bad, ab*0.85, ab)
    return np.clip(_gam(np.clip(out, 0, 1)), 0, 1)

# ---------- flujos de contenido ----------
def color_ops(instrs):
    nuevo = []
    for operands, op in instrs:
        o = str(op)
        if o in ('rg', 'RG') and len(operands) == 3:
            c = transformar(np.array([float(x) for x in operands]))
            operands = [pikepdf.Object.parse(f'{v:.4f}'.encode()) for v in c]
        elif o in ('g', 'G') and len(operands) == 1:
            v = float(operands[0]); c = transformar(np.array([v, v, v]))
            operands = [pikepdf.Object.parse(f'{c[0]:.4f}'.encode())]
        nuevo.append(pikepdf.ContentStreamInstruction(operands, op))
    return nuevo

def imagen(pdf, obj):
    if obj.get('/Subtype') != '/Image': return
    pim = pikepdf.PdfImage(obj)
    im = pim.as_pil_image()
    if im.mode not in ('RGB', 'L'):
        im = im.convert('RGB')
    a = np.asarray(im).astype(float)/255
    if im.mode == 'L':
        a = np.repeat(a[..., None], 3, -1)
    # por bloques para no agotar memoria en las portadas grandes
    flat = a.reshape(-1, 3); res = np.empty_like(flat)
    for i in range(0, len(flat), 400000):
        res[i:i+400000] = transformar(flat[i:i+400000], umbral=0.16)  # halos muy tenues de las figuras -> blanco
    b = (res.reshape(a.shape)*255+0.5).astype(np.uint8)
    obj.write(zlib.compress(b.tobytes(), 6), filter=pikepdf.Name.FlateDecode)
    obj.ColorSpace = pikepdf.Name.DeviceRGB
    obj.BitsPerComponent = 8
    for k in ('/DecodeParms', '/Decode'):
        if k in obj: del obj[k]

def main(entrada, salida):
    pdf = pikepdf.open(entrada)
    vistas = set()
    for n, page in enumerate(pdf.pages):
        page.contents_coalesce()
        page.Contents.write(pikepdf.unparse_content_stream(color_ops(pikepdf.parse_content_stream(page))))
        for _, x in page.Resources.get('/XObject', {}).items():
            key = x.objgen
            if key in vistas: continue
            vistas.add(key)
            if x.get('/Subtype') == '/Image':
                imagen(pdf, x)
            elif x.get('/Subtype') == '/Form':
                x.write(pikepdf.unparse_content_stream(color_ops(pikepdf.parse_content_stream(x))))
        if n % 40 == 0: print('página', n+1, flush=True)
    pdf.save(salida, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
