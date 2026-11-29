import numpy as np
from scipy import special, integrate
out='/home/user/sistemas-de-ODE-lineales/fuentes/figuras/datos/'
# Airy series fundamental system
x=np.linspace(-8,2.2,700)
Ai,Aip,Bi,Bip=special.airy(x)
c1=special.airy(0)[0]; c2=-special.airy(0)[1]
# y1,y2 from Ai,Bi: Ai=c1 y1 - c2 y2 ; Bi=sqrt3 (c1 y1 + c2 y2)
y1=(Ai+Bi/np.sqrt(3))/(2*c1); y2=(Bi/np.sqrt(3)-Ai)/(2*c2)
np.savetxt(out+'t5_airy.dat',np.c_[x,y1,y2,Ai,Bi],fmt='%.6f',header='x y1 y2 Ai Bi',comments='')
# Gaussian & Dawson-type
x=np.linspace(-5,5,401)
D=special.dawsn(x/np.sqrt(2))*np.sqrt(2)
np.savetxt(out+'t5_dawson.dat',np.c_[x,np.exp(-x**2/2),D,np.exp(-x**2/2)+D],fmt='%.6f',header='x y1 y2 ys',comments='')
# Bessel
x=np.linspace(0.02,20,800)
np.savetxt(out+'t5_bessel.dat',np.c_[x,special.jv(0,x),special.jv(1,x),special.jv(2,x),special.jv(0.5,x),special.jv(-0.5,x)],fmt='%.6f',header='x J0 J1 J2 Jh Jmh',comments='')
# Bessel 1/3 solutions near 0 (exercise 7)
x=np.linspace(0.005,12,700)
np.savetxt(out+'t5_bessel13.dat',np.c_[x,special.jv(1/3,x),special.jv(-1/3,x)],fmt='%.6f',header='x Jp Jm',comments='')
print(c1,c2)
# Frobenius ejemplo x^2y''+xy'+(x^3-1)y=0: y1 = x sum a_k x^k (r=1), y2 = x^{-1} sum (r=-1, a2=0)
def frob(r,N=80):
    a=np.zeros(N); a[0]=1
    for k in range(3,N): a[k]=-a[k-3]/((k+r)**2-1)
    return a
xs=np.linspace(0.08,3.2,500)
a1=frob(1); a2=frob(-1)
Y1=np.array([X*np.polyval(a1[::-1],X) for X in xs]); Y2=np.array([np.polyval(a2[::-1],X)/X for X in xs])
np.savetxt(out+'t5_frob1.dat',np.c_[xs,Y1,Y2],fmt='%.6f',header='x y1 y2',comments='')
