import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.optimize import brentq
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A']
cm=LinearSegmentedColormap.from_list('g',cols)
S=3.0
c0=np.array([1,1,1.])
n=np.array([1,1,1.])/np.sqrt(3)
e1=np.array([1,-1,0.])/np.sqrt(2); e2=np.cross(n,e1)
def loop(P,N=600):
    th=np.linspace(0,2*np.pi,N)
    pts=[]
    for t in th:
        d=np.cos(t)*e1+np.sin(t)*e2
        # boundary: first coordinate hits 0
        rmax=min([-c0[i]/d[i] for i in range(3) if d[i]<0])
        f=lambda r: np.prod(c0+r*d)-P
        r=brentq(f,0,rmax*(1-1e-12))
        pts.append(c0+r*d)
    return np.array(pts)
# view projection
az,el=np.radians(20),np.radians(18)
R=np.array([-np.sin(az),np.cos(az),0]); Up=np.array([-np.sin(el)*np.cos(az),-np.sin(el)*np.sin(az),np.cos(el)])
def proj(p):
    p=np.atleast_2d(p)
    return p@R, p@Up
fig=plt.figure(figsize=(10,4.6),facecolor='black')
ax=fig.add_axes([0,0,1,1]); ax.set_facecolor('black'); ax.axis('off')
# axes
for v in np.eye(3):
    U,V=proj(np.array([[0,0,0],3.45*v])); ax.plot(U,V,color='#2E3036',lw=0.8)
# plane triangle
T=np.array([[S,0,0],[0,S,0],[0,0,S],[S,0,0]]); U,V=proj(T)
ax.fill(U,V,color='#0E1014',zorder=0); ax.plot(U,V,color='#3A3E46',lw=0.8)
# surface xyz=P0 wireframe (faint)
P0=0.42
for xx in np.linspace(0.18,3.0,16):
    y=np.linspace(0.12,3.0,300); z=P0/(xx*y); m=(z<=3.0)
    U,V=proj(np.c_[np.full(m.sum(),xx),y[m],z[m]]); ax.plot(U,V,color='#8FA3D6',lw=0.35,alpha=0.20,zorder=1)
for yy in np.linspace(0.18,3.0,16):
    x=np.linspace(0.12,3.0,300); z=P0/(x*yy); m=(z<=3.0)
    U,V=proj(np.c_[x[m],np.full(m.sum(),yy),z[m]]); ax.plot(U,V,color='#8FA3D6',lw=0.35,alpha=0.20,zorder=1)
Ps=np.linspace(0.02,0.97,26)
for k,P in enumerate(Ps):
    L=loop(P); U,V=proj(L)
    ax.plot(U,V,color=cm(k/(len(Ps)-1)),lw=1.0,alpha=0.9,zorder=2)
L=loop(P0); U,V=proj(L)
for lw,al in [(7,0.05),(4.5,0.09),(2.6,0.18)]:
    ax.plot(U,V,color='white',lw=lw,alpha=al)
ax.plot(U,V,color='white',lw=1.5)
U,V=proj(c0); ax.plot(U,V,'o',color='white',ms=3)
ax.set_aspect('equal'); ax.autoscale(); 
ax.margins(0.02)
fig.savefig('portada_t3.png',dpi=260,facecolor='black',bbox_inches='tight',pad_inches=0.05)
