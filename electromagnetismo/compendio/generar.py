# Volumen completo de Electromagnetismo I: índice (entradas.tex) y unión con pypdf.
#   python3 generar.py indice   -> entradas.tex (paginación del volumen)
#   python3 generar.py unir     -> «Electromagnetismo I. Apuntes completos.pdf» en la raíz del repositorio
import pypdf, subprocess, sys, os, re, logging
from pypdf.annotations import Link
logging.getLogger("pypdf").setLevel(logging.ERROR)
AQUI=os.path.dirname(os.path.abspath(__file__))
B=os.path.join(AQUI,'..','build')+'/'
C=B+'complementos/'
RAIZ=os.path.abspath(os.path.join(AQUI,'..','..'))+'/'
E=[ # tipo, etiqueta, título, descripción, fichero, tema al que acompaña (complementos), subentradas [(texto, desplazamiento)]
 ('tema','Tema 0','Herramientas matemáticas para el electromagnetismo','Operadores diferenciales · Teoremas integrales · Coordenadas curvilíneas · Delta de Dirac',B+'tema0/Tema0.pdf','',[]),
 ('comp','Complemento','Expresiones matemáticas','Formulario de la asignatura: coordenadas, operadores, identidades e integrales',C+'formulario_t0.pdf','Tema 0',[]),
 ('tema','Tema 1','Leyes básicas de la electrostática en el vacío','Ley de Coulomb · Campo eléctrico · Ley de Gauss · Potencial · Condiciones de contorno',B+'tema1/Tema1.pdf','',[]),
 ('comp','Complemento','Guía de métodos: leyes básicas de la electrostática','Formulario de trabajo y métodos de resolución',C+'guia_t1.pdf','Tema 1',[]),
 ('comp','Complemento','Cuestiones de fondo','Simetría, integrales, referencias de potencial y multipolos',C+'cuestiones_t1.pdf','Tema 1',[]),
 ('comp','Complemento','Distribuciones básicas','Resolución breve: anillo, disco, esfera, cáscara y cilindro',C+'distribuciones.pdf','Tema 1',[]),
 ('comp','Complemento','Divergencia de $\\hat{\\boldsymbol R}/R^{2}$ y la delta de Dirac','Por qué $\\nabla\\cdot(\\hat{\\boldsymbol R}/R^{2})=4\\pi\\,\\delta^{3}(\\boldsymbol R)$',C+'delta_dirac.pdf','Tema 1',[]),
 ('comp','Complemento','Hilo infinito: límites de la integral en $\\pm\\infty$','Problema 1.3',C+'hilo_infinito.pdf','Tema 1',[]),
 ('tema','Tema 2','Desarrollo multipolar','Dipolo eléctrico · Polarización · Desarrollo multipolar del potencial · Error de truncamiento',B+'tema2/Tema2.pdf','',[]),
 ('tema','Tema 3','Conductores en equilibrio electrostático','Conductor perfecto · Presión electrostática · Cavidades · Capacidad · Condensadores',B+'tema3/Tema3.pdf','',[]),
 ('comp','Complemento','Guía de métodos: conductores en equilibrio','Repaso teórico, coeficientes y métodos de resolución',C+'guia_t3.pdf','Tema 3',[]),
 ('tema','Tema 4','Materiales dieléctricos','Polarización y carga ligada · Vector desplazamiento · Medios lineales · Interfaces',B+'temas/T4.pdf','',[]),
 ('tema','Tema 5','Energía y fuerzas','Energía de cargas y del campo · Sistemas de conductores · Trabajos virtuales · Dieléctricos',B+'temas/T5.pdf','',
   [('Parte 1 · Energía en el vacío y fuerzas sobre conductores',0),('Parte 2 · Energía y fuerzas en presencia de dieléctricos','T5_p1')]),
 ('tema','Tema 6','Teoría del potencial','Poisson y Laplace · Identidades de Green · Unicidad · Imágenes · Separación de variables',B+'temas/T6.pdf','',
   [('Parte I · Green, unicidad e imágenes',0),('Parte II · Más imágenes y separación de variables','T6_p1')]),
 ('apen','Apéndice','Formulario','Electrostática en el vacío y en medios materiales, Temas 1--6',C+'formulario.pdf','',[]),
]

from pypdf.generic import ArrayObject, NameObject, NumberObject, NullObject, DictionaryObject, TextStringObject
import io
def explicitar(path):
    """Copia del PDF con todos los destinos nombrados sustituidos por destinos explícitos de página
    (los temas comparten nombres como 'section.1' y chocarían al unirlos). El contenido no cambia."""
    r=pypdf.PdfReader(path); w=pypdf.PdfWriter(clone_from=r)
    nd=w._get_named_destinations()
    def expl(name):
        d=nd.get(str(name))
        if d is None: return None
        arr=ArrayObject([d.page if not isinstance(d.page,int) else w.pages[d.page].indirect_reference, NameObject(d.typ)])
        for v in (d.left,d.top,d.zoom) if d.typ=='/XYZ' else ():
            arr.append(NullObject() if (v is None or isinstance(v,NullObject)) else v)
        return arr
    def fix(obj):
        if '/Dest' in obj and not isinstance(obj['/Dest'],ArrayObject):
            a=expl(obj['/Dest']); 
            if a is not None: obj[NameObject('/Dest')]=a
        if '/A' in obj:
            A=obj['/A'].get_object()
            if A.get('/S')=='/GoTo' and not isinstance(A.get('/D'),ArrayObject):
                a=expl(A['/D'])
                if a is not None: A[NameObject('/D')]=a
    for p in w.pages:
        for an in p.get('/Annots',[]) or []:
            fix(an.get_object())
    def walk(item):
        while item is not None:
            it=item.get_object(); fix(it)
            if '/First' in it: walk(it['/First'])
            item=it.get('/Next')
    if '/Outlines' in w._root_object and '/First' in w._root_object['/Outlines']:
        walk(w._root_object['/Outlines']['/First'])
    buf=io.BytesIO(); w.write(buf); buf.seek(0)
    return pypdf.PdfReader(buf)


def npag(f): return len(pypdf.PdfReader(f).pages)
FRONT=AQUI+'/build/portada_indice.pdf'
PRE=npag(FRONT) if os.path.exists(FRONT) else 2   # portada + índice
pag=PRE+1; rows=[]
for t,lab,tit,desc,f,padre,subs in E:
    n=npag(f); ss=[(s, pag+(d if isinstance(d,int) else npag(B+'temas/'+d+'.pdf'))) for s,d in subs]
    rows.append((t,lab,tit,desc,f,pag,n,padre,ss)); pag+=n
total=pag-1
if sys.argv[1]=='indice':
    with open(AQUI+'/entradas.tex','w') as o:
        for t,lab,tit,desc,f,p,n,padre,ss in rows:
            o.write(f'\\entrada{{{t}}}{{{lab}}}{{{tit}}}{{{desc}}}{{{p}}}{{{padre}}}\n')
            for s,q in ss: o.write(f'\\subentrada{{{s}}}{{{q}}}\n')
        o.write(f'\\def\\paginastotales{{{total}}}\n')
    print('previas',PRE,'total',total)
else:
    w=pypdf.PdfWriter()
    front=pypdf.PdfReader(FRONT)
    w.append(front,outline_item='Portada e índice general',import_outline=False)
    for t,lab,tit,desc,f,p,n,padre,ss in rows:
        limpio=tit.replace('$\\hat{\\boldsymbol R}/R^{2}$','R̂/R²').replace('$\\pm\\infty$','±∞').replace('--','–')
        name=(f'Complemento al {padre}. ' if t=='comp' else lab+'. ')+limpio
        w.append(explicitar(f),outline_item=name,import_outline=True)
    # enlaces del índice: cada número de página del margen derecho de las páginas del índice
    wanted=set()
    for r in rows:
        wanted.add(r[5]); wanted.update(q for s,q in r[8])
    count=0
    for ip in range(1,PRE):
        xml=subprocess.run(['pdftotext','-f',str(ip+1),'-l',str(ip+1),'-bbox',FRONT,'-'],capture_output=True,text=True).stdout
        words=[(float(m.group(1)),float(m.group(2)),float(m.group(3)),float(m.group(4)),m.group(5)) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',xml)]
        H=float(front.pages[ip].mediabox.height)
        xr=max(x1 for x0,y0,x1,y1,s in words)
        for x0,y0,x1,y1,s in words:
            if s.isdigit() and x1>xr-30 and int(s) in wanted:
                w.add_annotation(ip,Link(rect=(70,H-y1-2,x1+2,H-y0+2),target_page_index=int(s)-1)); count+=1
    # pypdf escribe el destino como número de página; se sustituye por la referencia a la página (destino válido)
    for ip in range(1,PRE):
        for an in w.pages[ip].get('/Annots') or []:
            a=an.get_object(); d=a.get('/Dest')
            if d is not None and isinstance(d[0],NumberObject):
                a[NameObject('/Dest')]=ArrayObject([w.pages[int(d[0])].indirect_reference,NameObject('/Fit')])
    w.add_metadata({'/Title':'Electromagnetismo I. Apuntes formalizados','/Author':'Daniel Martín Guerrero','/Subject':'Grado en Física, Universidad de Salamanca, curso 2026/2027'})
    w.page_mode='/UseOutlines'
    out=RAIZ+'Electromagnetismo I. Apuntes completos.pdf'
    with open(out,'wb') as fh: w.write(fh)
    print('enlaces',count,'páginas',len(w.pages))
