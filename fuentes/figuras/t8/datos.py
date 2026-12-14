# Datos de las figuras del tema 8 (polo móvil de x''=-x+2x^3 y comprobación de la serie de Laurent)
import numpy as np
from scipy.integrate import quad, solve_ivp
for v in (0.8,1.0,1.3):
    t0=quad(lambda x:1/np.sqrt(v*v-x*x+x**4),0,np.inf,limit=400)[0]
    print(v,'t0=',t0)
    ev=lambda t,y: y[0]-30; ev.terminal=True
    s=solve_ivp(lambda t,y:[y[1],-y[0]+2*y[0]**3],[0,5],[0,v],events=ev,max_step=1e-3,rtol=1e-10,atol=1e-12)
    T=s.t; X=s.y[0]; m=X<=6.2
    idx=np.linspace(0,m.sum()-1,260).astype(int)
    np.savetxt(f'datos/polo_v{v:.1f}.dat',np.c_[T[m][idx],X[m][idx]],fmt='%.5f')
