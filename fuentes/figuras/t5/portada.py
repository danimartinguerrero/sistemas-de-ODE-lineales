import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A']
cm=LinearSegmentedColormap.from_list('g',cols)
fig=plt.figure(figsize=(10,4.4),facecolor='black'); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor('black'); ax.axis('off')
th=np.linspace(0,2*np.pi,800)
# pencil of circles through ±i: centre (c,0), radius sqrt(1+c^2)
cs=np.linspace(-3.2,3.2,41)
for k,c in enumerate(cs):
    R=np.sqrt(1+c*c); col=cm(k/(len(cs)-1))
    ax.plot(c+R*np.cos(th),R*np.sin(th),color=col,lw=0.75,alpha=0.85)
# orthogonal family (Apollonian circles around ±i): centre (0,b), radius sqrt(b^2-1), |b|>1
for b in np.concatenate([np.linspace(1.04,3.5,12),-np.linspace(1.04,3.5,12)]):
    R=np.sqrt(b*b-1); ax.plot(R*np.cos(th),b+R*np.sin(th),color='#8FA3D6',lw=0.45,alpha=0.28)
# real axis + highlighted disc for x0=0.9
ax.plot([-7,7],[0,0],color='#2E3036',lw=0.8)
c=0.9; R=np.sqrt(1+c*c)
for lw,al in [(7,0.05),(4.5,0.09),(2.6,0.18)]: ax.plot(c+R*np.cos(th),R*np.sin(th),color='white',lw=lw,alpha=al)
ax.plot(c+R*np.cos(th),R*np.sin(th),color='white',lw=1.5)
ax.plot([c-R,c+R],[0,0],color='white',lw=2.6,solid_capstyle='round')
ax.plot(c,0,'o',color='white',ms=4)
for yy in (1,-1):
    for ms,al in [(16,0.08),(10,0.18)]: ax.plot(0,yy,'o',color='#D6B25E',ms=ms,alpha=al)
    ax.plot(0,yy,'o',color='#D6B25E',ms=5)
ax.set_xlim(-6.2,6.2); ax.set_ylim(-2.75,2.75); ax.set_aspect('equal')
fig.savefig('/home/user/sistemas-de-ODE-lineales/fuentes/figuras/portada_t5.png',dpi=260,facecolor='black')
