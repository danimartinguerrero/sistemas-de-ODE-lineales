"""Vistas 3D sobre fondo negro (portada y lump fundamental)."""
import numpy as np, pickle, os, matplotlib, sympy
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sympy import symbols, lambdify, diff, log
D=os.path.dirname(os.path.abspath(__file__))
POS=LinearSegmentedColormap.from_list('p',['#0B1622','#1B3A56','#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A','#F2D3B0'])
x,y,t=symbols('x y t',real=True)
taus=pickle.load(open(os.path.join(D,'datos','taus.pkl'),'rb'))
def campo(nm,tq,R,n=260,vel=0.25):
    T=eval(taus[nm],{**sympy.__dict__,'x':x,'y':y,'t':t})
    f=lambdify((x,y,t),diff(log(T),x,2),'numpy')
    X,Y=np.meshgrid(np.linspace(-R,R,n),np.linspace(-R,R,n))
    return X,Y,f(X,Y+vel*tq,tq+0*X)
def render(X,Y,V,nombre,elev,azim,size=(10,5.2),zs=0.55,lw=0.0):
    fig=plt.figure(figsize=size,facecolor='black'); ax=fig.add_axes([-0.12,-0.25,1.24,1.5],projection='3d')
    ax.set_facecolor('black'); ax.set_axis_off()
    c=POS(np.clip(V/V.max(),0,1)**0.55)
    ax.plot_surface(X,Y,V,facecolors=c,rstride=1,cstride=1,linewidth=lw,antialiased=True,shade=False)
    # malla tenue
    ax.plot_wireframe(X,Y,V,rstride=10,cstride=10,color='#8FA3D6',linewidth=0.2,alpha=0.22)
    ax.view_init(elev=elev,azim=azim); ax.set_box_aspect((1,1,zs))
    p=os.path.join(D,'figuras',nombre); fig.savefig(p,dpi=220,facecolor='black'); plt.close(fig)
    from PIL import Image
    im=Image.open(p).convert('RGB'); a=np.asarray(im).sum(2)>30; ys,xs=np.nonzero(a)
    m=20; im.crop((max(xs.min()-m,0),max(ys.min()-m,0),min(xs.max()+m,im.width),min(ys.max()+m,im.height))).save(p)
X,Y,V=campo('30',-90,28,n=320); render(X,Y,V,'portada_solitones.png',24,-140,zs=0.7)
X,Y,V=campo('00',0,7,n=220); render(X,Y,V,'lump00_3d.png',30,-55,size=(6,4.6),zs=0.6)
