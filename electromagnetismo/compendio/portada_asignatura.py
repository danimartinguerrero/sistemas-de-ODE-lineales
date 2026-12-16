"""Ilustración de la portada del volumen: líneas de campo y equipotenciales de tres cargas
puntuales (+2q, -q, -q). Escribe ../figuras/portadas/portada_asignatura.pdf (fondo transparente)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figuras', 'portadas'))
import numpy as np
import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from portadas import GRAD, recortar, ACC, AZUL, LAV, ROJO, COBRE, MUTED

Q = [(2.0, np.array([-1.45, 0.0])), (-1.0, np.array([1.25, 0.85])), (-1.0, np.array([1.25, -0.85]))]
XL, YL = 3.4, 1.85

def campo(p):
    E = np.zeros(2)
    for q, c in Q:
        d = p - c; E += q * d / np.linalg.norm(d) ** 3
    return E

def potencial(X, Y):
    V = np.zeros_like(X)
    for q, c in Q:
        V += q / np.hypot(X - c[0], Y - c[1])
    return V

def linea(p0, h=0.006, nmax=6000):
    pts = [p0]; p = p0.copy()
    for _ in range(nmax):
        def f(x):
            E = campo(x); return E / np.linalg.norm(E)
        k1 = f(p); k2 = f(p + h / 2 * k1); k3 = f(p + h / 2 * k2); k4 = f(p + h * k3)
        p = p + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); pts.append(p.copy())
        if any(q < 0 and np.linalg.norm(p - c) < 0.09 for q, c in Q): break
        if abs(p[0]) > XL + 0.6 or abs(p[1]) > YL + 0.6: break
    return np.array(pts)

fig = plt.figure(figsize=(7.4, 4.0)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(-XL, XL); ax.set_ylim(-YL, YL); ax.set_autoscale_on(False); ax.set_aspect('equal'); ax.axis('off')
fig.patch.set_alpha(0); ax.patch.set_alpha(0)

# sombreado muy suave del potencial y equipotenciales
x = np.linspace(-XL, XL, 700); y = np.linspace(-YL, YL, 380); X, Y = np.meshgrid(x, y)
V = potencial(X, Y)
SOMBRA = LinearSegmentedColormap.from_list('s', ['#DCE6F7', '#FFFFFF', '#F6E6D6'])
ax.contourf(X, Y, np.arctan(V / 1.2), levels=60, cmap=SOMBRA, alpha=0.9, zorder=0)
niv = [-3, -2, -1.4, -1, -0.7, -0.45, -0.25, -0.1, 0, 0.12, 0.3, 0.55, 0.85, 1.25, 1.8, 2.6, 3.8]
EQ = LinearSegmentedColormap.from_list('eq', [AZUL, LAV, '#9AA3AF', COBRE, ROJO])
cs = ax.contour(X, Y, V, levels=niv, cmap=EQ, vmin=-3, vmax=3.8, linewidths=0.55, alpha=0.75, zorder=1)

# líneas de campo desde la carga +2q, coloreadas por el ángulo de salida
n = 30
for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n):
    p0 = Q[0][1] + 0.08 * np.array([np.cos(a), np.sin(a)])
    P = linea(p0)
    seg = np.stack([P[:-1], P[1:]], axis=1)
    t = np.linspace(0, 1, len(seg))
    col = GRAD((np.sin(a) + 1) / 2)
    for lw, al in [(3.2, 0.07), (1.0, 0.9)]:
        ax.add_collection(LineCollection(seg, colors=[col], linewidths=lw, alpha=al, zorder=2, capstyle='round'))
    # flecha a mitad de recorrido
    k = len(P) // 3
    if 5 < k < len(P) - 5 and abs(P[k, 0]) < XL - 0.1 and abs(P[k, 1]) < YL - 0.1:
        d = P[k + 3] - P[k]
        ax.annotate('', xy=P[k] + d, xytext=P[k], arrowprops=dict(arrowstyle='-|>', color=col, lw=0.8, mutation_scale=8), zorder=3)

# cargas como esferas sombreadas
def esfera(c, r, base):
    from matplotlib.colors import to_rgb
    b = np.array(to_rgb(base))
    for j, s in enumerate(np.linspace(1, 0.05, 40)):
        mix = b * (0.55 + 0.45 * (1 - s)) + (1 - b) * (1 - s) ** 3 * 0.85
        off = (1 - s) * r * 0.35
        ax.add_patch(plt.Circle(c + np.array([-off, off]), r * s, color=np.clip(mix, 0, 1), zorder=5 + j * 0.01, lw=0))
    ax.add_patch(plt.Circle(c, r * 2.4, color=base, alpha=0.08, zorder=4, lw=0))
# viñeta: todo se desvanece hacia los bordes (elipse suave), sobre papel blanco
Xv, Yv = np.meshgrid(np.linspace(-1.1 * XL, 1.1 * XL, 800), np.linspace(-1.1 * YL, 1.1 * YL, 440))
R = np.sqrt((Xv / XL) ** 2 + (Yv / YL) ** 2)
A = np.clip((R - 0.78) / 0.22, 0, 1) ** 1.6
ax.imshow(np.dstack([np.ones_like(A)] * 3 + [A]), extent=(-1.1 * XL, 1.1 * XL, -1.1 * YL, 1.1 * YL), origin='lower', zorder=4.5, interpolation='bilinear')
esfera(Q[0][1], 0.15, ROJO)
for q, c in Q[1:]:
    esfera(c, 0.11, AZUL)

from matplotlib.patches import Ellipse
elip = Ellipse((0, 0), 2 * XL * 1.0, 2 * YL * 1.0, transform=ax.transData, fc='none', ec='none')
ax.add_patch(elip)
for art in ax.collections + ax.images + ax.texts:
    art.set_clip_path(elip)
fig.savefig('../figuras/portadas/portada_asignatura.pdf', transparent=True)
plt.close(fig)
recortar('../figuras/portadas/portada_asignatura.pdf')
print('ok')
