import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.collections import LineCollection
from scipy.integrate import solve_ivp
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A']
cm=LinearSegmentedColormap.from_list('g',cols)
s,r,b=10,28,8/3
f=lambda t,u:[s*(u[1]-u[0]),u[0]*(r-u[2])-u[1],u[0]*u[1]-b*u[2]]
T=np.linspace(0,60,60000)
sol=solve_ivp(f,(0,60),[1,1,1],t_eval=T,rtol=1e-10,atol=1e-12)
x,y,z=sol.y[:,3000:]
# slight rotation for depth
X=(x+y)/np.sqrt(2); Z=0.82*z
fig=plt.figure(figsize=(10,5.2),facecolor='black'); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor('black'); ax.axis('off')
pts=np.c_[X,Z].reshape(-1,1,2); seg=np.concatenate([pts[:-1],pts[1:]],axis=1)
c=(X-X.min())/(X.max()-X.min())
lc=LineCollection(seg,cmap=cm,array=c[:-1],linewidths=0.45,alpha=0.85); ax.add_collection(lc)
# highlighted white trajectory piece with glow
i0,i1=20000,23500
for lw,al in [(6,0.05),(3.8,0.09),(2.2,0.2)]: ax.plot(X[i0:i1],Z[i0:i1],color='white',lw=lw,alpha=al)
ax.plot(X[i0:i1],Z[i0:i1],color='white',lw=1.1)
ax.plot(X[i1],Z[i1],'o',color='white',ms=4)
# fixed points
for xs in (np.sqrt(b*(r-1)),-np.sqrt(b*(r-1))):
    Xs=np.sqrt(2)*xs
    for ms,al in [(14,0.08),(8,0.2)]: ax.plot(Xs,0.82*(r-1),'o',color='#D6B25E',ms=ms,alpha=al)
    ax.plot(Xs,0.82*(r-1),'o',color='#D6B25E',ms=3.5)
ax.set_xlim(X.min()-2,X.max()+2); ax.set_ylim(Z.min()-1,Z.max()+1); ax.set_aspect('equal')
fig.savefig('../figuras/portada_asignatura.png',dpi=260,facecolor='black',bbox_inches='tight',pad_inches=0.02)
