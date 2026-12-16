"""Datos de las figuras del Tema 6 (parte 2): equipotenciales y líneas de campo.

Cada fichero .dat tiene columnas «x y»; las curvas se separan con «nan nan»
(en pgfplots: unbounded coords=jump). Uso: python3 datos_t6.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))


def guardar(nombre, curvas, dec=4):
    with open(os.path.join(AQUI, nombre), "w") as f:
        for c in curvas:
            c = np.asarray(c)
            if len(c) < 2:
                continue
            for x, y in c:
                f.write(f"{x:.{dec}f} {y:.{dec}f}\n")
            f.write("nan nan\n")


def contornos(X, Y, F, niveles, simplificar=1):
    cs = plt.contour(X, Y, F, levels=niveles)
    curvas = []
    for segs in cs.allsegs:
        for s in segs:
            curvas.append(s[::simplificar])
    plt.close("all")
    return curvas


def linea(campo, p0, h, parar, nmax=6000, sentido=1.0):
    """Integra dr/ds = ±E/|E| con RK4 desde p0 hasta que parar(p) sea cierto."""
    p = np.array(p0, float)
    pts = [p.copy()]
    def f(q):
        e = np.array(campo(q))
        n = np.hypot(*e)
        return sentido * e / n if n > 1e-12 else np.zeros(2)
    for _ in range(nmax):
        k1 = f(p); k2 = f(p + h/2*k1); k3 = f(p + h/2*k2); k4 = f(p + h*k3)
        p = p + h/6*(k1 + 2*k2 + 2*k3 + k4)
        pts.append(p.copy())
        if parar(p) or not np.all(np.isfinite(p)):
            break
    return np.array(pts)


# ---------------------------------------------------------------- 1. Ranura
def ranura():
    a = 1.0
    nimp = np.arange(1, 400, 2)
    def phi(x, y, n=nimp):
        x = np.asarray(x)[..., None]; y = np.asarray(y)[..., None]
        return 4/np.pi*np.sum(np.exp(-n*np.pi*x/a)*np.sin(n*np.pi*y/a)/n, axis=-1)
    def campo(p):
        x, y = p
        n = nimp
        ex = 4/a*np.sum(np.exp(-n*np.pi*x/a)*np.sin(n*np.pi*y/a))
        ey = -4/a*np.sum(np.exp(-n*np.pi*x/a)*np.cos(n*np.pi*y/a))
        return ex, ey
    x = np.linspace(0.0, 1.3, 261); y = np.linspace(0, 1, 201)
    X, Y = np.meshgrid(x, y)
    F = phi(X, Y)
    guardar("ranura_equi.dat", contornos(X, Y, F, [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]))
    lineas = []
    for y0 in np.linspace(0.1, 0.9, 9):
        c = linea(campo, (0.004, y0), 0.004,
                  lambda p: p[1] <= 0.0 or p[1] >= 1.0 or p[0] >= 1.3)
        c[:, 1] = np.clip(c[:, 1], 0, 1)
        lineas.append(c)
    guardar("ranura_lineas.dat", lineas)
    # sumas parciales en x = 0
    ys = np.linspace(0, 1, 801)
    for N in (1, 3, 15):
        n = np.arange(1, 2*N, 2)
        v = 4/np.pi*np.sum(np.sin(np.outer(ys, n)*np.pi)/n, axis=1)
        guardar(f"ranura_suma{N}.dat", [np.c_[ys, v]])


# ------------------------------------------- 2. Esferas en un campo uniforme
def esfera(nombre, kin, kout, zmax=3.2, xmax=2.2, seeds=None, conductor=False):
    """φ = -E0 r cosθ + kout cosθ/r² (r>1);  φ = -kin r cosθ (r<1).  a = E0 = 1.

    Plano meridiano: z horizontal, x vertical."""
    def campo(p):
        z, x = p
        r2 = z*z + x*x; r = np.sqrt(r2)
        if r < 1:
            return (0.0, 0.0) if conductor else (kin, 0.0)
        # E = -∇φ ; φ = -z + kout z / r³
        ez = 1 - kout*(1/r**3 - 3*z*z/r**5)
        ex = kout*3*z*x/r**5
        return ez, ex
    z = np.linspace(-zmax, zmax, 641); x = np.linspace(-xmax, xmax, 441)
    Z, X = np.meshgrid(z, x)
    R = np.sqrt(Z**2 + X**2)
    F = np.where(R >= 1, -Z + kout*Z/np.maximum(R, 1e-9)**3, (np.nan if conductor else 1) * (-kin*Z))
    niv = [v for v in np.arange(-3, 3.01, 0.5) if abs(v) > 1e-9]
    if conductor:
        niv = niv + [0.0]
    guardar(f"{nombre}_equi.dat", contornos(Z, X, F, sorted(niv)))
    lineas = []
    if seeds is None:
        seeds = np.arange(-2.0, 2.01, 0.25)
    for x0 in seeds:
        if abs(x0) < 1e-9:
            continue
        c = linea(campo, (-zmax, x0), 0.01,
                  lambda p: abs(p[0]) > zmax or abs(p[1]) > xmax + 0.3
                  or (conductor and np.hypot(*p) < 1))
        if conductor and np.hypot(*c[-1]) < 1.05:
            c[-1] = c[-1]/np.hypot(*c[-1])
            lineas.append(c)
            lineas.append(np.c_[-c[::-1, 0], c[::-1, 1]])
        else:
            lineas.append(c)
    # eje
    lineas.append(np.array([[-zmax, 0], [-1, 0]]) if conductor else np.array([[-zmax, 0], [zmax, 0]]))
    if conductor:
        lineas.append(np.array([[1, 0], [zmax, 0]]))
    guardar(f"{nombre}_lineas.dat", lineas)


# ------------------------------------------- 3. Hilo a tierra en campo vertical
def hilo():
    h, R = 1.0, 0.05
    L = np.log(2*h/R)
    def phi(x, z):
        r1 = np.hypot(x, z - h); r2 = np.hypot(x, z + h)
        return z/h - np.log(r2/r1)/L
    def campo(p):
        x, z = p
        d1 = np.array([x, z - h]); d2 = np.array([x, z + h])
        r1 = d1 @ d1; r2 = d2 @ d2
        # E = -∇φ,  ∇ ln(r2/r1) = d2/r2 - d1/r1
        g = (d2/r2 - d1/r1)/L
        return (g[0], -1/h + g[1])
    xs = np.linspace(-2.6, 2.6, 521); zs = np.linspace(0, 2.6, 261)
    X, Z = np.meshgrid(xs, zs)
    F = phi(X, Z)
    F[np.hypot(X, Z - h) < R] = np.nan
    guardar("hilo_equi.dat", contornos(X, Z, F, [0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]))
    lineas = []
    for x0 in np.arange(-2.4, 2.41, 0.2):
        if abs(x0) < 1e-9:
            continue
        c = linea(campo, (x0, 2.6), 0.005,
                  lambda p: p[1] <= 0 or abs(p[0]) > 2.6 or np.hypot(p[0], p[1] - h) < R)
        c[:, 1] = np.maximum(c[:, 1], 0)
        lineas.append(c)
    # separatriz: punto de estancamiento en el eje
    zs0 = h*np.sqrt(1 - 2/L)
    lineas.append(np.array([[0, 2.6], [0, h + R]]))
    lineas.append(np.array([[0, zs0], [0, h - R]]))
    lineas.append(np.array([[0, zs0], [0, 0]]))
    guardar("hilo_lineas.dat", lineas)
    with open(os.path.join(AQUI, "hilo_estancamiento.txt"), "w") as f:
        f.write(f"{zs0:.4f}\n")


if __name__ == "__main__":
    ranura()
    esfera("esf_cond", 0.0, 1.0, conductor=True)
    esfera("esf_diel", 0.5, 0.5)                  # εr = 4: kin = 3/(εr+2), kout = (εr-1)/(εr+2)
    esfera("esf_cav", 4/3, -1/3)                   # cavidad en εr = 4
    hilo()
    print("ok")
