# Portada del tema 8: polos móviles de x = A sn(w t + phi, k), solución de x'' = -x + 2x^3,
# en el plano complejo t. Curvas de nivel de log|x| y red de polos (oro); en lavanda, la red
# de otra condición inicial (los polos se mueven).
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.special import ellipj, ellipk
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A']
cm=LinearSegmentedColormap.from_list('g',cols)
m=0.5; w=np.sqrt(1/(1+m)); A=np.sqrt(m)*w
K=ellipk(m); Kp=ellipk(1-m)
def sn(z):
    x,y=z.real,z.imag
    s,c,d,_=ellipj(x,m); s1,c1,d1,_=ellipj(y,1-m)
    den=c1**2+m*s**2*s1**2
    return (s*d1+1j*c*d*s1*c1)/den
W,H=21.0,10.1
X,Y=np.meshgrid(np.linspace(-W/2,W/2,2000),np.linspace(-H/2,H/2,960))
phi=0.35
Z=A*sn(w*(X+1j*Y)+phi)
L=np.log(np.abs(Z)+1e-12)
fig=plt.figure(figsize=(10.4,5.0),facecolor='black'); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor('black'); ax.axis('off')
lev=np.linspace(-2.6,2.0,19)
ax.contour(X,Y,L,levels=lev,cmap=cm,linewidths=0.75,alpha=0.9)
ax.plot([-W/2,W/2],[0,0],color='#2E3036',lw=0.9)
# polos: w t + phi = 2pK + i(2q+1)K'
def polos(ph):
    P=[]
    for p in range(-6,7):
        for q in range(-4,4):
            z=(2*p*K+1j*(2*q+1)*Kp-ph)/w
            if abs(z.real)<W/2-0.1 and abs(z.imag)<H/2-0.1: P.append(z)
    return np.array(P)
for z in polos(phi+0.85+0.55j):
    ax.plot(z.real,z.imag,'o',mfc='none',mec='#8FA3D6',ms=8,mew=0.9,alpha=0.6)
for z in polos(phi):
    for ms,al in [(22,0.06),(14,0.13),(9,0.25)]: ax.plot(z.real,z.imag,'o',color='#D6B25E',ms=ms,alpha=al)
    ax.plot(z.real,z.imag,'o',color='#F1D79A',ms=4.2)
# solución real sobre el eje (oscilación acotada), dibujada a escala
tt=np.linspace(-W/2,W/2,1200)
s,c,d,_=ellipj(w*tt+phi,m)
ax.plot(tt,1.0*A*s,color='white',lw=1.6,alpha=0.95)
ax.set_xlim(-W/2,W/2); ax.set_ylim(-H/2,H/2); ax.set_aspect('equal')
fig.savefig('/home/user/sistemas-de-ODE-lineales/fuentes/figuras/portada_t8.png',dpi=260,facecolor='black')
