"""Figuras de la presentación «Solitones». Todas las soluciones son exactas (verificadas con SymPy)
salvo la dispersión lineal (FFT), los picones (EDO de Hamilton) y el modelo SIR (diferencias finitas).
Los mapas de color se guardan sin ejes; los ejes los pone pgfplots en la presentación."""
import numpy as np, pickle, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from scipy.integrate import solve_ivp
from scipy.special import erf
from sympy import symbols, lambdify, diff, log, exp as sexp, Add, Mul, Pow, Symbol, Integer, Rational
import sympy

D = os.path.dirname(os.path.abspath(__file__))
FIG, DAT = os.path.join(D, 'figuras'), os.path.join(D, 'datos')
cols = ['#000000', '#1B3A56', '#5AA9E6', '#4FC1C0', '#7BC47F', '#D6B25E', '#E08A4C', '#D9605A', '#F2D3B0']
POS = LinearSegmentedColormap.from_list('pos', cols)
MIX = LinearSegmentedColormap.from_list('mix', [(0.0, '#6E7BA0'), (0.3, '#2A3147'), (0.5, '#000000'),
      (0.56, '#1B3A56'), (0.64, '#5AA9E6'), (0.71, '#4FC1C0'), (0.78, '#7BC47F'), (0.85, '#D6B25E'),
      (0.91, '#E08A4C'), (0.96, '#D9605A'), (1.0, '#F2D3B0')])


def mapa(Z, ext, nombre, vmin=None, vmax=None, cmap=None, w=900):
    """Guarda Z (filas = eje vertical, de abajo arriba) como imagen sin ejes."""
    vmax = Z.max() if vmax is None else vmax
    if vmin is None:
        vmin = min(Z.min(), -1e-9)
    if vmin < 0:
        norm, cm = TwoSlopeNorm(vmin=vmin, vcenter=0, vmax=vmax), (cmap or MIX)
    else:
        norm, cm = plt.Normalize(vmin, vmax), (cmap or POS)
    h = int(w * Z.shape[0] / Z.shape[1])
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.imshow(Z, origin='lower', extent=ext, aspect='auto', cmap=cm, norm=norm, interpolation='bicubic')
    fig.savefig(os.path.join(FIG, nombre + '.png'), dpi=100, facecolor='black')
    plt.close(fig)


def guarda(nombre, cab, *cols_):
    np.savetxt(os.path.join(DAT, nombre + '.dat'), np.c_[cols_], fmt='%.6g', header=cab, comments='')


# ------------------------------------------------------------------ dispersión lineal  u_t + u_xxx = 0
x = np.linspace(-30, 30, 4096, endpoint=False); k = 2 * np.pi * np.fft.fftfreq(x.size, x[1] - x[0])
u0 = np.exp(-x ** 2)
U = [np.real(np.fft.ifft(np.fft.fft(u0) * np.exp(1j * k ** 3 * tt))) for tt in (0, 0.5, 2.0)]
m = (x > -12) & (x < 6)
guarda('dispersiva', 'x u0 u05 u2', x[m], *[u[m] for u in U])

# ------------------------------------------------------------------ KdV: dos solitones
xs, ts, K1, K2 = symbols('x t k1 k2')
tau = 1 + sexp(2 * K1 * (xs - 4 * K1 ** 2 * ts)) + sexp(2 * K2 * (xs - 4 * K2 ** 2 * ts)) + \
    ((K1 - K2) / (K1 + K2)) ** 2 * sexp(2 * K1 * (xs - 4 * K1 ** 2 * ts)) * sexp(2 * K2 * (xs - 4 * K2 ** 2 * ts))
fu = lambdify((xs, ts, K1, K2), diff(log(tau), xs, 2), 'numpy')
def ukdv(X, T, k1=1.0, k2=0.6):
    with np.errstate(over='ignore', invalid='ignore'):
        V = fu(X, T, k1, k2)
    return np.nan_to_num(V)
Xg, Tg = np.meshgrid(np.linspace(-16, 16, 900), np.linspace(-3, 3, 600))
mapa(ukdv(Xg, Tg), None, 'kdv2_xt', vmin=0, vmax=1.0)
xx = np.linspace(-16, 16, 1200)
guarda('kdv2_perfiles', 'x tm2 tm05 t0 t05 t2', xx, *[ukdv(xx, tt) for tt in (-2.0, -0.5, 0.0, 0.5, 2.0)])
# desfase: posiciones de los picos frente a las trayectorias libres
d1 = np.log(((1 - 0.6) / (1 + 0.6)) ** 2) / (2 * 1.0)      # desplazamiento del soliton rapido
d2 = np.log(((1 - 0.6) / (1 + 0.6)) ** 2) / (2 * 0.6)
print('KdV desfases (rapido, lento):', d1, d2)

# ------------------------------------------------------------------ Peregrine  i u_t + u_xx + 2|u|^2 u = 0
def per(X, T):
    Dn = 1 + 4 * X ** 2 + 16 * T ** 2
    u = np.exp(2j * T) * (1 - 4 * (1 + 4j * T) / Dn)
    return np.abs(u) ** 2
Xg, Tg = np.meshgrid(np.linspace(-4, 4, 800), np.linspace(-1.2, 1.2, 500))
mapa(per(Xg, Tg), None, 'peregrine_xt', vmin=0, vmax=9)

# ------------------------------------------------------------------ Picones de Camassa-Holm (EDO de Hamilton)
def rhs(t, z):
    xq, p = z[:2], z[2:]
    E = np.exp(-np.abs(xq[:, None] - xq[None, :]))
    S = np.sign(xq[:, None] - xq[None, :])
    return np.r_[E @ p, p * ((S * E) @ p)]
sol = solve_ivp(rhs, (0, 16), [-6.0, 0.0, 2.0, 1.0], max_step=0.01, rtol=1e-10, atol=1e-12, dense_output=True)
tt = np.linspace(0, 16, 400); Z = sol.sol(tt)
guarda('picones_traj', 't x1 x2 p1 p2', tt, *Z)
xg = np.linspace(-10, 30, 1600)
cabe, cc = [], []
for tq in (0.0, 5.0, 12.0):
    z = sol.sol(tq)
    p1 = z[2] * np.exp(-np.abs(xg - z[0])); p2 = z[3] * np.exp(-np.abs(xg - z[1]))
    cc += [p1, p2, p1 + p2]
guarda('picones_perfiles', 'x a1 a2 a b1 b2 b c1 c2 c', xg, *cc)
print('picones: H inicial/final', 0.5 * sum(sol.y[2 + i, 0] * sol.y[2 + j, 0] * np.exp(-abs(sol.y[i, 0] - sol.y[j, 0])) for i in range(2) for j in range(2)),
      0.5 * sum(sol.y[2 + i, -1] * sol.y[2 + j, -1] * np.exp(-abs(sol.y[i, -1] - sol.y[j, -1])) for i in range(2) for j in range(2)))

# ------------------------------------------------------------------ KP: soliton de línea y dos solitones (X)
def kp(X, Y, T, sols):
    """u = (ln tau)_xx; sols = [(k, p)], tau con N<=2; derivadas numéricas espectrales en x."""
    th = [2 * k * (X + p * Y - (4 * k ** 2 + 3 * p ** 2) * T) for k, p in sols]
    if len(sols) == 1:
        ta = np.logaddexp(0, th[0])
    else:
        (k1, p1), (k2, p2) = sols
        A = (4 * (k1 - k2) ** 2 - (p1 - p2) ** 2) / (4 * (k1 + k2) ** 2 - (p1 - p2) ** 2)
        ta = np.logaddexp(np.logaddexp(0, th[0]), np.logaddexp(th[1], np.log(A) + th[0] + th[1]))
    dx = X[0, 1] - X[0, 0]
    return np.gradient(np.gradient(ta, dx, axis=1), dx, axis=1)
Xg, Yg = np.meshgrid(np.linspace(-20, 20, 900), np.linspace(-20, 20, 900))
mapa(kp(Xg, Yg, 0.0, [(0.7, 0.5)]), None, 'kp_linea', vmin=0, vmax=0.5)
UX = kp(Xg, Yg, 0.0, [(0.5, 1.2), (0.5, -1.2)])
mapa(UX, None, 'kp_x', vmin=0, vmax=UX.max())
print("KP A12 =", (0 - 2.4 ** 2) / (4 * 1.0 ** 2 - 2.4 ** 2), ' max u =', UX.max())

# ------------------------------------------------------------------ Black-Scholes (call europea)
S = np.linspace(0.01, 2.2, 400); Kst, r, sg = 1.0, 0.05, 0.3
def call(S, tau):
    if tau == 0: return np.maximum(S - Kst, 0)
    d1 = (np.log(S / Kst) + (r + sg ** 2 / 2) * tau) / (sg * np.sqrt(tau)); d2 = d1 - sg * np.sqrt(tau)
    N = lambda z: 0.5 * (1 + erf(z / np.sqrt(2)))
    return S * N(d1) - Kst * np.exp(-r * tau) * N(d2)
guarda('black_scholes', 'S c0 c025 c1 c3', S, *[call(S, ta) for ta in (0, 0.25, 1.0, 3.0)])

# ------------------------------------------------------------------ SIR con difusión (diferencias finitas)
L, Nx = 100.0, 400; xg = np.linspace(-L / 2, L / 2, Nx); dx = xg[1] - xg[0]
Sv = np.ones(Nx); Iv = 0.05 * np.exp(-xg ** 2 / 4); Rv = np.zeros(Nx)
beta, gam, d_, DS, DI, DR, dt = 1.0, 0.3, 0.0, 1.0, 1.0, 1.0, 0.004
lap = lambda f: (np.roll(f, 1) + np.roll(f, -1) - 2 * f) / dx ** 2
hist = []; tq = np.arange(0, 60, dt)
for n, tv in enumerate(tq):
    if n % 50 == 0: hist.append(Iv.copy())
    Sv, Iv, Rv = (Sv + dt * (-beta * Sv * Iv + DS * lap(Sv)),
                  Iv + dt * (beta * Sv * Iv - gam * Iv + DI * lap(Iv)),
                  Rv + dt * (gam * Iv + DR * lap(Rv)))
    for f in (Sv, Iv, Rv): f[0], f[-1] = f[1], f[-2]
H = np.array(hist)
mapa(H, None, 'sir_xt', vmin=0, vmax=H.max())
print('SIR: velocidad teórica 2*sqrt(D(beta-gamma)) =', 2 * np.sqrt(1.0 * (beta - gam)))

# ------------------------------------------------------------------ Lumps de KP-BII (tau exacto)
x_, y_, t_ = symbols('x y t', real=True)
taus = pickle.load(open(os.path.join(DAT, 'taus.pkl'), 'rb'))
VENT = {'00': 7, '10': 18, '20': 20, '30': 22, '11': 16, '21': 22, 'dos': 28}
for nm, s_ in taus.items():
    T = eval(s_, {**sympy.__dict__, 'x': x_, 'y': y_, 't': t_})
    f = lambdify((x_, y_, t_), diff(log(T), x_, 2), 'numpy')
    R = VENT[nm]; vel = 0 if nm == 'dos' else 0.25          # sistema comóvil  Y = y - t/4
    Xg, Yg = np.meshgrid(np.linspace(-R, R, 700), np.linspace(-R, R, 700))
    Vs = [f(Xg, Yg + vel * tq, tq + 0 * Xg) for tq in (-60, 0, 60)]
    g = lambda V: np.sign(V) * np.abs(V) ** 0.6                 # escala de color no lineal
    vmax = max(g(V).max() for V in Vs)
    for i, V in enumerate(Vs):
        mapa(g(V), None, f'lump{nm}_{i}', vmin=-vmax * 0.45, vmax=vmax, w=600)
print('figuras generadas')
