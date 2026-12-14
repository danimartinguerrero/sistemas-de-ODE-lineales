# Portada de «Ampliaciones y demostraciones»: trayectorias y = e^{At} y0 para tres matrices
# (nodo estrella A=-I, nodo impropio con un bloque de Jordan, foco), con la paleta de los apuntes.
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.linalg import expm
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A']
cm=LinearSegmentedColormap.from_list('g',cols)
mats=[np.array([[-1,0],[0,-1.]]),np.array([[-1,1.4],[0,-1.]]),np.array([[-0.25,-1],[1,-0.25]])]
fig=plt.figure(figsize=(10.4,5.0),facecolor='black')
for k,A in enumerate(mats):
    ax=fig.add_axes([k/3+0.01,0.02,1/3-0.02,0.96]); ax.set_facecolor('black'); ax.axis('off')
    n=26
    for i,th in enumerate(np.linspace(0,2*np.pi,n,endpoint=False)):
        y0=2.6*np.array([np.cos(th),np.sin(th)])
        ts=np.linspace(0,9,700) if k!=2 else np.linspace(0,14,1100)
        Y=np.array([expm(A*t)@y0 for t in ts])
        ax.plot(Y[:,0],Y[:,1],color=cm(i/n),lw=0.9,alpha=0.9,solid_capstyle='round')
        # flecha
        j=60 if k!=2 else 90
        ax.annotate('',xy=Y[j+4],xytext=Y[j],arrowprops=dict(arrowstyle='-|>',color=cm(i/n),lw=0.8,mutation_scale=8))
    for ms,al in [(16,0.08),(10,0.18)]: ax.plot(0,0,'o',color='white',ms=ms,alpha=al,mec='none')
    ax.plot(0,0,'o',color='white',ms=3.5,mec='none')
    ax.set_xlim(-2.9,2.9); ax.set_ylim(-2.9,2.9); ax.set_aspect('equal')
fig.savefig('/home/user/sistemas-de-ODE-lineales/fuentes/figuras/portada_ampliaciones.png',dpi=260,facecolor='black')
