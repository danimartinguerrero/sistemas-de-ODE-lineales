import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'mathtext.fontset':'cm','font.family':'serif','font.serif':['DejaVu Serif'],
  'text.color':'#ECECEC','axes.labelcolor':'#ECECEC','xtick.color':'#9CA0A8','ytick.color':'#9CA0A8',
  'axes.edgecolor':'#9CA0A8','font.size':11})
cols=['#5AA9E6','#4FC1C0','#7BC47F','#D6B25E','#E08A4C','#D9605A','#8FA3D6','#5AA9E6']
cyc=LinearSegmentedColormap.from_list('cyc',cols)
out='/home/user/sistemas-de-ODE-lineales/fuentes/figuras/t5/'
def portrait(ax,f,lim=1.4,poles=(),title=None,N=700):
    t=np.linspace(-lim,lim,N); X,Y=np.meshgrid(t,t); Z=X+1j*Y
    with np.errstate(all='ignore'): W=f(Z)
    A=(np.angle(W)+np.pi)/(2*np.pi)
    mod=np.log(np.abs(W)+1e-300); shade=0.86+0.14*((mod/np.log(2))%1)   # isolíneas de módulo suaves
    rgb=cyc(A)[...,:3]*shade[...,None]*0.92
    ax.imshow(rgb,extent=(-lim,lim,-lim,lim),origin='lower',interpolation='bilinear')
    for p in poles: ax.plot(p.real,p.imag,'x',color='white',ms=8,mew=1.8)
    ax.set_xlabel(r'$\mathrm{Re}\,z$'); 
    if title: ax.set_title(title,fontsize=11,color='#ECECEC',pad=6)
    for s in ax.spines.values(): s.set_linewidth(0.6)
    ax.tick_params(width=0.6,length=3,labelsize=9)
fig,axs=plt.subplots(1,3,figsize=(10.2,3.75),facecolor='black')
fs=[(lambda z:1/z,[0j],r'(a) $1/z$: polo simple'),(lambda z:1/z**2,[0j],r'(b) $1/z^2$: polo doble'),
    (lambda z:1/(z**2*(z-1)),[0j,1+0j],r'(c) $1/[z^2(z-1)]$')]
for ax,(f,p,tt) in zip(axs,fs):
    ax.set_facecolor('black'); portrait(ax,f,1.4,p,tt); ax.set_xticks([-1,0,1]); ax.set_yticks([-1,0,1])
axs[0].set_ylabel(r'$\mathrm{Im}\,z$')
fig.tight_layout(w_pad=1.6)
fig.savefig(out+'polos.png',dpi=240,facecolor='black')
# colorbar
fig,ax=plt.subplots(figsize=(4.2,0.95),facecolor='black'); ax.set_facecolor('black')
g=np.linspace(0,1,512)[None,:]; ax.imshow(cyc(g)[...,:3]*0.92,extent=(-np.pi,np.pi,0,1),aspect='auto')
ax.set_yticks([]); ax.set_xticks([-np.pi,0,np.pi]); ax.set_xticklabels([r'$-\pi$',r'$0$',r'$\pi$'])
ax.set_xlabel(r'$\arg f(z)$',labelpad=2)
for s in ax.spines.values(): s.set_linewidth(0.6)
fig.tight_layout(); fig.savefig(out+'barra_arg.png',dpi=240,facecolor='black')
# 1/(1+z^2)
fig,ax=plt.subplots(figsize=(4.3,4.3),facecolor='black'); ax.set_facecolor('black')
portrait(ax,lambda z:1/(1+z**2),2.1,[1j,-1j])
th=np.linspace(0,2*np.pi,300); ax.plot(np.cos(th),np.sin(th),color='white',lw=1.2,ls=(0,(4,3)))
ax.plot([-1,1],[0,0],color='white',lw=3.2,solid_capstyle='butt')
ax.text(-0.52,1.08,r'$+\mathrm{i}$',color='white',fontsize=11); ax.text(-0.52,-1.22,r'$-\mathrm{i}$',color='white',fontsize=11)
ax.text(1.12,-0.62,r'$R=1$',color='white',fontsize=11)
ax.set_ylabel(r'$\mathrm{Im}\,z$'); ax.set_xticks([-2,-1,0,1,2]); ax.set_yticks([-2,-1,0,1,2])
fig.tight_layout(); fig.savefig(out+'radio_complejo.png',dpi=240,facecolor='black')
