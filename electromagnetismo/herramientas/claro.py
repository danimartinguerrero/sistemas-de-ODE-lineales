# Versión clara (para imprimir) de los apuntes oscuros de Electromagnetismo I, con la paleta
# de la asignatura: cada color de la paleta oscura (y sus mezclas con el fondo o con el fondo
# de las cajas) se lleva a su color homólogo de la paleta clara; el resto (figuras, imágenes,
# grises intermedios) se transforma invirtiendo la luminosidad en OKLab conservando el tono.
#
#   python3 claro.py entrada.pdf salida.pdf
import sys, zlib
import numpy as np
import pikepdf

def _lin(c):  return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def _gam(c):  return np.where(c <= 0.0031308, 12.92*c, 1.055*np.clip(c, 0, None)**(1/2.4)-0.055)
M1 = np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
M2 = np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])
M2i, M1i = np.linalg.inv(M2), np.linalg.inv(M1)

def invertir(rgb, umbral=0.07):
    lab = (np.cbrt(_lin(rgb) @ M1.T)) @ M2.T
    L, ab = lab[..., :1], lab[..., 1:]
    Ln = np.interp(L, [0.0, umbral, max(0.17, umbral+0.05), 0.30, 0.50, 0.70, 0.80, 0.94, 1.0],
                      [1.0, 1.0, 0.965, 0.90, 0.72, 0.45, 0.34, 0.15, 0.08])
    ab = ab*1.12
    out = None
    for _ in range(8):
        lin = ((np.concatenate([Ln, ab], -1) @ M2i.T)**3) @ M1i.T
        bad = ((lin < -1e-4) | (lin > 1+1e-4)).any(-1, keepdims=True)
        out = lin
        if not bad.any(): break
        ab = np.where(bad, ab*0.85, ab)
    return np.clip(_gam(np.clip(out, 0, 1)), 0, 1)

def invertir_suave(rgb):
    """Mapas de color pensados para fondo negro (negro -> azul -> crema): inversión monótona y
    comprimida de la luminosidad (L -> 1 - 0.6 L) para que el fondo quede claro y el extremo alto
    no se vuelva casi negro; el tono se conserva."""
    lab = (np.cbrt(_lin(rgb) @ M1.T)) @ M2.T
    L, ab = lab[..., :1], lab[..., 1:]
    Ln = 1.0 - 0.6*L
    out = None
    for _ in range(8):
        lin = ((np.concatenate([Ln, ab], -1) @ M2i.T)**3) @ M1i.T
        bad = ((lin < -1e-4) | (lin > 1+1e-4)).any(-1, keepdims=True)
        out = lin
        if not bad.any(): break
        ab = np.where(bad, ab*0.85, ab)
    return np.clip(_gam(np.clip(out, 0, 1)), 0, 1)

MAPAS = set()   # --mapa-suave=AxB[,CxD]: tamaños de las imágenes que son mapas de color

h = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)])/255
# ---- paleta: oscuro -> claro (Electromagnetismo I) ----
FONDOS = {'000000': 'FFFFFF', '0E1014': 'F2F5F8'}
ACENTOS = {
    '20B4CE': '0B6F82', '5AA9E6': '0B6F82',             # acento principal: azul petróleo
    'A48BFA': '5B3BB0', '8FA3D6': '5B3BB0',             # violeta
    'F0B429': 'A35F0C', 'D6B25E': 'A35F0C',             # cobre
    'FF6B6B': 'B2302B', 'E5534B': 'B2302B',             # rojo
    '5B8CFF': '2B53C2', '4ADE80': '1B7A44',             # azul, verde
}
FIJOS = {'EBEBEB': '1C2028', 'ECECEC': '1C2028', 'C9D1D9': '343B47', '2E3036': 'CDD3DB',
         '9CA2AC': '5B6270', '9CA0A8': '5B6270', '1C2433': 'E3E9F7', '2C3549': 'C9D3EE'}

def mapear(c):
    key = '%02X%02X%02X' % tuple(int(round(v*255)) for v in c)
    if key in FIJOS: return h(FIJOS[key])
    if key in FONDOS: return h(FONDOS[key])
    if key in ACENTOS: return h(ACENTOS[key])
    best = None
    for P, Pc in ACENTOS.items():          # mezcla alfa·acento + (1-alfa)·fondo
        p = h(P)
        for B, Bc in FONDOS.items():
            b = h(B); d = p - b
            a = float(np.clip(np.dot(c - b, d)/np.dot(d, d), 0, 1))
            r = np.abs(c - (b + a*d)).max()
            if a > 0.04 and (best is None or r < best[0]): best = (r, a, h(Pc), h(Bc))
    if best and best[0] < 6/255:
        r, a, pc, bc = best
        return bc + a*(pc - bc)
    return invertir(c)

TEXTO_NEGRO = False   # --texto-negro: texto negro (invisible en el original oscuro) -> color del texto
FG = h('1C2028')

def color_ops(instrs):
    nuevo = []
    negro, pila = False, []          # ¿el color de relleno original es negro?
    actual, relleno = None, None     # color de relleno vigente y el del último relleno pintado
    for operands, op in instrs:
        o = str(op)
        if o == 'q': pila.append((negro, actual))
        elif o == 'Q' and pila: negro, actual = pila.pop()
        elif o in ('rg', 'g', 'k', 'sc', 'scn'):
            negro = all(abs(float(x)) < 1e-4 for x in operands) if o in ('rg', 'g') else False
            actual = ('%02X%02X%02X' % tuple(int(round(float(x)*255)) for x in operands)) if o == 'rg' and len(operands) == 3 else None
        elif o in ('f', 'F', 'f*', 'B', 'B*', 'b', 'b*'):
            relleno = actual
        if TEXTO_NEGRO and negro and o in ('Tj', 'TJ', "'", '"'):
            # texto negro sobre la pestaña de color de una caja (su fondo acaba de pintarse con un
            # acento): en claro la pestaña es oscura, así que el texto va en blanco
            col = h('FFFFFF') if relleno in ACENTOS else FG
            nuevo.append(pikepdf.ContentStreamInstruction([pikepdf.Object.parse(f'{v:.4f}'.encode()) for v in col], pikepdf.Operator('rg')))
            nuevo.append(pikepdf.ContentStreamInstruction(operands, op))
            nuevo.append(pikepdf.ContentStreamInstruction([1, 1, 1], pikepdf.Operator('rg')))
            continue
        if o in ('rg', 'RG') and len(operands) == 3:
            c = mapear(np.array([float(x) for x in operands]))
            operands = [pikepdf.Object.parse(f'{v:.4f}'.encode()) for v in c]
        elif o in ('g', 'G') and len(operands) == 1:
            v = float(operands[0]); c = mapear(np.array([v, v, v]))
            if np.ptp(c) < 1e-3:
                operands = [pikepdf.Object.parse(f'{c[0]:.4f}'.encode())]
            else:
                op = pikepdf.Operator('rg' if o == 'g' else 'RG')
                operands = [pikepdf.Object.parse(f'{x:.4f}'.encode()) for x in c]
        nuevo.append(pikepdf.ContentStreamInstruction(operands, op))
    return nuevo

def imagen(obj):
    pim = pikepdf.PdfImage(obj)
    im = pim.as_pil_image()
    if im.mode not in ('RGB', 'L'): im = im.convert('RGB')
    a = np.asarray(im).astype(float)/255
    if im.mode == 'L': a = np.repeat(a[..., None], 3, -1)
    flat = a.reshape(-1, 3); res = np.empty_like(flat)
    suave = (int(obj.Width), int(obj.Height)) in MAPAS
    for i in range(0, len(flat), 400000):
        res[i:i+400000] = invertir_suave(flat[i:i+400000]) if suave else invertir(flat[i:i+400000], umbral=0.16)
    b = (res.reshape(a.shape)*255+0.5).astype(np.uint8)
    obj.write(zlib.compress(b.tobytes(), 6), filter=pikepdf.Name.FlateDecode)
    obj.ColorSpace = pikepdf.Name.DeviceRGB
    obj.BitsPerComponent = 8
    for k in ('/DecodeParms', '/Decode'):
        if k in obj: del obj[k]

def _colores_funcion(F, out):
    t = int(F.FunctionType)
    if t == 2:
        out += [np.array([float(v) for v in F.get(k, [0, 0, 0] if k == '/C0' else [1, 1, 1])]) for k in ('/C0', '/C1')]
    elif t == 3:
        for g in F.Functions: _colores_funcion(g, out)

def _mapear_funcion(F, f=None):
    f = f or invertir
    t = int(F.FunctionType)
    if t == 2:
        for k, d in (('/C0', [0, 0, 0]), ('/C1', [1, 1, 1])):
            c = f(np.array([float(v) for v in F.get(k, d)]))
            F[k] = pikepdf.Array([pikepdf.Object.parse(f'{v:.4f}'.encode()) for v in c])
    elif t == 3:
        for g in F.Functions: _mapear_funcion(g, f)

def sombreado(sh):
    """Degradados (esferas, halos): los pensados para fondo negro (oscuros en promedio) se invierten
    para que no queden manchas oscuras con etiquetas ilegibles; los claros (esferas metálicas) se conservan."""
    if '/Function' not in sh or sh.get('/ColorSpace') not in (pikepdf.Name.DeviceRGB,):
        return
    F = sh.Function
    if isinstance(F, pikepdf.Array) or int(F.FunctionType) not in (2, 3):
        return
    cols = []; _colores_funcion(F, cols)
    if not cols: return
    L = np.cbrt(_lin(np.array(cols)) @ M1.T) @ M2.T
    if MAPAS and int(sh.ShadingType) == 2 and L[:, 0].min() < 0.25 and L[:, 0].max() > 0.85:
        _mapear_funcion(F, invertir_suave)       # barra de color de un mapa: igual que sus imágenes
    elif L[:, 0].mean() < 0.45:
        _mapear_funcion(F)

def recursos(res, vistas):
    if not res: return
    for _, sh in res.get('/Shading', {}).items():
        if sh.objgen == (0, 0):          # objeto directo: no compartido, se trata siempre
            sombreado(sh)
        elif sh.objgen not in vistas:
            vistas.add(sh.objgen); sombreado(sh)
    for _, pat in res.get('/Pattern', {}).items():
        if pat.objgen in vistas: continue
        vistas.add(pat.objgen)
        if '/Shading' in pat and pat.Shading.objgen not in vistas:
            vistas.add(pat.Shading.objgen); sombreado(pat.Shading)
        if '/Resources' in pat: recursos(pat.Resources, vistas)
    for _, x in (res.get('/XObject', {}) if res else {}).items():
        if x.objgen in vistas: continue
        vistas.add(x.objgen)
        if x.get('/Subtype') == '/Image': imagen(x)
        elif x.get('/Subtype') == '/Form':
            x.write(pikepdf.unparse_content_stream(color_ops(pikepdf.parse_content_stream(x))))
            recursos(x.get('/Resources'), vistas)

def main(entrada, salida):
    pdf = pikepdf.open(entrada)
    vistas = set()
    for page in pdf.pages:
        page.contents_coalesce()
        page.Contents.write(pikepdf.unparse_content_stream(color_ops(pikepdf.parse_content_stream(page))))
        recursos(page.Resources, vistas)
    pdf.save(salida, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    TEXTO_NEGRO = '--texto-negro' in sys.argv
    for a in sys.argv:
        if a.startswith('--mapa-suave='):
            MAPAS.update(tuple(int(v) for v in t.split('x')) for t in a.split('=', 1)[1].split(','))
    main(args[0], args[1])
