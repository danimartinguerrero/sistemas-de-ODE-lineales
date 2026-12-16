# Genera el índice (entradas.tex) y une el volumen completo con pypdf.
import pypdf, subprocess, sys, os, re, logging
from pypdf.annotations import Link
logging.getLogger("pypdf").setLevel(logging.ERROR)
ODE='/home/user/danimartinguerrero/ode/'
LOC='/home/user/sistemas-de-ODE-lineales/'
EXT=os.path.dirname(os.path.abspath(__file__))+'/externos/'  # documentos del autor incluidos tal cual
E=[ # tipo, etiqueta, título, descripción, fichero, tema al que acompaña (complementos)
 ('tema','Tema 1','Ecuaciones diferenciales de primer orden','Familias de curvas y envolventes · Campo de direcciones · Separables y lineales · Bernoulli y Riccati · Pfaff y factor integrante · Lagrange y Clairaut',ODE+'Tema 1. Ecuaciones diferenciales de primer orden.pdf',''),
 ('tema','Tema 2','Aplicaciones de las EDO de primer orden a modelos sencillos','Enfriamiento de Newton · Dinámica de poblaciones · Competición de especies · Fuerzas dependientes de la velocidad · Circuitos eléctricos',ODE+'Tema 2. Aplicaciones de las EDO de primer orden a modelos sencillos.pdf',''),
 ('tema','Tema 3','EDO de orden superior e integrales primeras del movimiento','Reducción de orden · Envolventes · Homogéneas en el grado · Sistema característico · Constantes del movimiento · Osciladores',ODE+'Tema 3. EDO de orden superior e integrales primeras.pdf',''),
 ('tema','Tema 4','EDO lineales de orden superior','Parte I: núcleo, wronskiano y funciones de Green · Parte II: fuentes, coeficientes variables y resonancia',ODE+'Tema 4. EDO lineales de orden superior (partes I y II).pdf',''),
 ('comp','Complemento','Guía de variación de las constantes','Forma normal · Wronskiano y regla de Cramer · Núcleo de Green · Reducción de orden · Seminario resuelto',LOC+'Tema 4. Guía de variación de las constantes.pdf','Tema 4'),
 ('comp','Complemento','Simetría y ansatz','Por qué probamos $\\mathrm{e}^{\\lambda x}$ en coeficientes constantes y $x^r$ en Cauchy--Euler',EXT+'Tema 4. Simetría y ansatz.pdf','Tema 4'),
 ('tema','Tema 5','EDO lineales de segundo orden con coeficientes variables','Funciones analíticas · Puntos ordinarios · Teorema de Fuchs · Frobenius · Entorno del infinito · Ecuaciones clásicas · Sturm--Liouville',ODE+'Tema 5. EDO lineales de segundo orden con coeficientes variables.pdf',''),
 ('tema','Tema 6','Sistemas de EDO lineales','Exponencial de una matriz y forma de Jordan · Autovectores generalizados · Propagador y serie de Dyson · Espacio de fases y estabilidad',ODE+'Tema 6. Sistemas de ODE lineales.pdf',''),
 ('tema','Tema 7','Transformada de Laplace','Convolución · Función de Heaviside · Delta de Dirac · Problemas de valor inicial · Circuitos y sistemas',ODE+'Tema 7. Transformada de Laplace.pdf',''),
 ('comp','Complemento','Existencia de la transformada de Laplace','Continuidad a trozos y orden exponencial · Acotación del trozo $[0,T]$ y de la cola · $\\bar f(s)\\to0$ · Ejemplos y contraejemplos',LOC+'Tema 7. Existencia de la transformada de Laplace (demostración).pdf','Tema 7'),
 ('comp','Complemento','Convolución','Lectura de la convolución · Fármacos en sangre · Teorema de convolución · Función de transferencia · Respuesta en frecuencia',EXT+'Tema 7. Convolución.pdf','Tema 7'),
 ('tema','Tema 8','Ecuaciones diferenciales ordinarias no lineales','Singularidades fijas y móviles · Riccati · Kovalevskaya y Painlevé · Propiedad de Painlevé · Algoritmo ARS · Resonancias · Osciladores y KdV',LOC+'Tema 8. EDO no lineales. Singularidades móviles y propiedad de Painlevé.pdf',''),
 ('apen','Apéndice','Ampliaciones y demostraciones','Integrales primeras · Matriz compañera · Cadenas de Jordan · Exponencial de una matriz · Cayley--Hamilton · Fuentes y resonancia · Orden exponencial',LOC+'Complemento. Ampliaciones y demostraciones.pdf',''),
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

PRE=2  # portada + índice
pag=PRE+1; rows=[]
for t,lab,tit,desc,f,padre in E:
    n=len(pypdf.PdfReader(f).pages); rows.append((t,lab,tit,desc,f,pag,n,padre)); pag+=n
total=pag-1
if sys.argv[1]=='indice':
    with open('entradas.tex','w') as o:
        for t,lab,tit,desc,f,p,n,padre in rows:
            o.write(f'\\entrada{{{t}}}{{{lab}}}{{{tit}}}{{{desc}}}{{{p}}}{{{padre}}}\n')
            if lab=='Tema 4':
                o.write(f'\\subentrada{{Parte I · Estructura de las soluciones y funciones de Green}}{{{p}}}\n')
                o.write(f'\\subentrada{{Parte II · Coeficientes indeterminados, Cauchy--Euler y oscilador forzado}}{{{p+29}}}\n')
        o.write(f'\\def\\paginastotales{{{total}}}\n')
    print('total',total)
else:
    w=pypdf.PdfWriter()
    front=pypdf.PdfReader('build/portada_indice.pdf')
    w.append(front,outline_item='Portada e índice general',import_outline=False)
    for t,lab,tit,desc,f,p,n,padre in rows:
        name=(f'Complemento al {padre}. ' if t=='comp' else lab+'. ')+re.sub(r'\$.*?\$','',tit).replace('--','–')
        w.append(explicitar(f),outline_item=name,import_outline=True)
    # enlaces del índice: localizar cada fila por su número de página en el margen derecho
    import xml.etree.ElementTree as ET
    xml=subprocess.run(['pdftotext','-f','2','-l','2','-bbox','build/portada_indice.pdf','-'],capture_output=True,text=True).stdout
    words=[(float(m.group(1)),float(m.group(2)),float(m.group(3)),float(m.group(4)),m.group(5)) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',xml)]
    H=float(front.pages[1].mediabox.height)
    targets=[(r[5]) for r in rows]
    sub=[rows[3][5],rows[3][5]+29]
    wanted=[]
    for r in rows:
        wanted.append(r[5])
        if r[1]=='Tema 4': wanted+=sub
    xr=max(x1 for x0,y0,x1,y1,s in words)
    used=set(); count=0
    for x0,y0,x1,y1,s in sorted(words,key=lambda t:t[1]):
        if s.isdigit() and x1>xr-30 and int(s) in wanted and (int(s),y0) not in used:
            pnum=int(s); used.add((pnum,y0))
            rect=(70,H-y1-2,x1+2,H-y0+2)
            w.add_annotation(1,Link(rect=rect,target_page_index=pnum-1))
            count+=1
    # pypdf escribe el destino como número de página; se sustituye por la referencia a la página (destino válido)
    for ip in range(1,PRE):
        for an in w.pages[ip].get('/Annots') or []:
            a=an.get_object(); d=a.get('/Dest')
            if d is not None and isinstance(d[0],NumberObject):
                a[NameObject('/Dest')]=ArrayObject([w.pages[int(d[0])].indirect_reference,NameObject('/Fit')])
    w.add_metadata({'/Title':'Ecuaciones Diferenciales Ordinarias. Apuntes formalizados','/Author':'Daniel Martín Guerrero','/Subject':'Grado en Física, Universidad de Salamanca, curso 2026/2027'})
    w.page_mode='/UseOutlines'
    out=LOC+'Ecuaciones Diferenciales Ordinarias. Apuntes completos.pdf'
    with open(out,'wb') as fh: w.write(fh)
    print('enlaces',count,'páginas',len(w.pages))
