"""Lumps de la ecuación KP-BII  (4u_xt+u_xxxy+8u_x u_xy+4u_xx u_y)_x - u_yyy = 0,  u = (ln tau)_x.
tau es un determinante de Gram: m_ij = A_i B_j [ e^{xi(K)+zeta(L)}/(K+L) ] e^{-xi-zeta}, L = conj(K),
xi(K) = K x + i K^2 y - (i/2) K^4 t.  Se verifica la ecuación con SymPy."""
from sympy import *
x,y,t=symbols('x y t',real=True)
def xi(k): return k*x+I*k**2*y-I*k**4/2*t
def zeta(l): return l*x-I*l**2*y+I*l**4/2*t
def tau(blocks):
    """blocks: lista de (kappa, orden n). Determinante de Gram con derivadas de orden n."""
    syms=[(symbols(f'K{i}'),symbols(f'L{i}')) for i in range(len(blocks))]
    N_=len(blocks); M=zeros(N_,N_)
    for i,(ki,ni) in enumerate(blocks):
        for j,(kj,nj) in enumerate(blocks):
            K,_=syms[i]; _,L=syms[j]
            G=exp(xi(K)+zeta(L))/(K+L)
            e=diff(G,K,ni,L,nj)/(factorial(ni)*factorial(nj))
            e=simplify(e*exp(-xi(K)-zeta(L)))
            M[i,j]=e.subs({K:ki,L:conjugate(kj)})
    T=expand(M.det())
    return expand(re(T)) if im(T).equals(0) else T
def E(u): return diff(4*diff(u,x,t)+diff(u,x,3,y)+8*diff(u,x)*diff(u,x,y)+4*diff(u,x,2)*diff(u,y),x)-diff(u,y,3)
k=Rational(1,2)
CASOS={'00':[(k,1)],'10':[(k,2)],'20':[(k,3)],'30':[(k,4)],'11':[(k,1),(k,3)],'21':[(k,1),(k,4)],
       'dos':[(Rational(1,2)+I/4,1),(Rational(1,2)-I/4,1)]}
if __name__=='__main__':
    import pickle
    out={}
    for n,b in CASOS.items():
        T=tau(b); T=nsimplify(expand(T))
        r=E(diff(log(T),x))
        val=[N(r.subs({x:a,y:c,t:d}),6) for a,c,d in [(0.3,0.2,0.1),(1.1,-0.5,0.4)]]
        print(n,'residuo',val)
        out[n]=srepr(T)
    pickle.dump(out,open('datos/taus.pkl','wb'))
