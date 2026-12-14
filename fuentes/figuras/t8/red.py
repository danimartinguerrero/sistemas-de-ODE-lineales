# Red de polos en el plano complejo t de x = A sn(w t, k) para dos condiciones iniciales x(0)=0, x'(0)=v
import numpy as np
from scipy.special import ellipk
for m in (0.5,0.15):
    k=np.sqrt(m); w=1/np.sqrt(1+m); A=w*k; v=A*w
    K=ellipk(m); Kp=ellipk(1-m)
    P=[]
    for p in range(-6,7):
        for q in range(-3,3):
            z=(2*p*K+1j*(2*q+1)*Kp)/w
            if abs(z.real)<=9.2 and abs(z.imag)<=8.2: P.append(z)
    print(f'm={m} k={k:.4f} w={w:.4f} A={A:.4f} v={v:.4f} 4K/w={4*K/w:.3f} 2K/w={2*K/w:.3f} 2Kp/w={2*Kp/w:.3f}')
    np.savetxt(f'datos/red_m{m}.dat',np.c_[[z.real for z in P],[z.imag for z in P]],fmt='%.4f')
