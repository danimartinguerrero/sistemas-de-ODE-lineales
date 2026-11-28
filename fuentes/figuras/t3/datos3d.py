import numpy as np, sys
from scipy.optimize import brentq
out=sys.argv[1]
c0=np.array([1,1,1.]); n=np.array([1,1,1.])/np.sqrt(3)
e1=np.array([1,-1,0.])/np.sqrt(2); e2=np.cross(n,e1)
def loop(P,N=241):
    pts=[]
    for t in np.linspace(0,2*np.pi,N):
        d=np.cos(t)*e1+np.sin(t)*e2
        rmax=min([-c0[i]/d[i] for i in range(3) if d[i]<0])
        r=brentq(lambda r: np.prod(c0+r*d)-P,0,rmax*(1-1e-12)); pts.append(c0+r*d)
    return np.array(pts)
for P in [0.1,0.3,0.5,0.7,0.9]:
    np.savetxt(f'{out}/t3_p6_{int(P*10)}.dat',loop(P),fmt='%.5f',header='x y z',comments='')
a=1.0; I1=0.5
for k,I2 in enumerate([-1.0,-0.5,0.0,0.5,1.0]):
    u=np.linspace(0.5,3.0,120); w=2*a*I1+I2/u
    x=(u+w)/2; y=(u-w)/2; z=I1*u
    np.savetxt(f'{out}/t3_p5_{k}.dat',np.c_[x,y,z],fmt='%.5f',header='x y z',comments='')
    print(I2, x.min(),x.max(),y.min(),y.max(),z.max())
