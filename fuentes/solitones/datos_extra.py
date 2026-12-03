import numpy as np, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'datos')
# u_t + u u_x = 0, u(x,0)=F: curvas parametricas x = xi + F(xi) t
xi=np.linspace(-6,10,800); F=np.exp(-xi**2/2)
cols=[xi]+[c for tt in (0,1.0,1.65,3.0) for c in (xi+F*tt,F)]
np.savetxt(os.path.join(D,'burgers.dat'),np.c_[tuple(cols)],fmt='%.6g',header='xi x0 u0 x1 u1 x2 u2 x3 u3',comments='')
print('ruptura en t* =',1/np.max(-np.gradient(F,xi)))
# frente de Nagumo u=1/(1+exp((x-ct)/sqrt2))
z=np.linspace(-10,10,400)
np.savetxt(os.path.join(D,'nagumo.dat'),np.c_[z,1/(1+np.exp(z/np.sqrt(2)))],fmt='%.6g',header='z u',comments='')
