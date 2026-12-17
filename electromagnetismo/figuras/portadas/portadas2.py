"""Ilustraciones de portada de los Temas 2 y 5 (segunda versión).
    python3 portadas2.py [t2] [t5]   -> portada_t2.pdf, portada_t5.pdf
"""
import numpy as np
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from portadas import ACC, AZUL, LAV, MAG, ROJO, COBRE, MUTED, FG, GRAD, recortar, esfera_sombreada

plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm"})


def lienzo(w, h, elev, azim, focal=0.9):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1], projection="3d", computed_zorder=False)
    ax.set_proj_type("persp", focal_length=focal)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off(); fig.patch.set_alpha(0); ax.patch.set_alpha(0)
    return fig, ax


def guardar(fig, nombre):
    fig.savefig(nombre, transparent=True, dpi=320)
    plt.close(fig); recortar(nombre)


def campo(q, r0):
    def E(p):
        e = np.zeros(2)
        for qi, ri in zip(q, r0):
            d = p - ri; e += qi * d / (np.hypot(*d) ** 3 + 1e-12)
        return e
    def phi(X, Y):
        return sum(qi / np.sqrt((X - ri[0]) ** 2 + (Y - ri[1]) ** 2 + 1e-9) for qi, ri in zip(q, r0))
    return E, phi


def linea(E, p0, h, R, sumideros, nmax=6000):
    pts = [p0.copy()]; p = p0.copy()
    def f(x):
        e = E(x); return e / (np.hypot(*e) + 1e-12)
    for _ in range(nmax):
        k1 = f(p); k2 = f(p + h / 2 * k1); k3 = f(p + h / 2 * k2); k4 = f(p + h * k3)
        p = p + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); pts.append(p.copy())
        if np.hypot(*p) > R or any(np.hypot(*(p - s)) < 0.045 for s in sumideros):
            break
    return np.array(pts)


def recortar_elipse(P, R):
    return P[np.hypot(P[:, 0], P[:, 1]) <= R]


# =====================================================================
#  Tema 2: cuadrupolo lineal (+q, -2q, +q); líneas de campo en varios
#  planos meridianos, que dibujan en el espacio la estructura multipolar
# =====================================================================
def tema2():
    d = 0.55
    q = np.array([1.0, -2.0, 1.0])
    r0 = np.array([[0, d], [0, 0], [0, -d]])          # (x, z) en un plano meridiano
    E, phi = campo(q, r0)
    R = 2.7
    ZMAX = 1.85
    elev, azim = 16, -58
    fig, ax = lienzo(7.4, 7.4, elev=elev, azim=azim)
    e, az = np.radians(elev), np.radians(azim)
    ojo = np.array([np.cos(e) * np.cos(az), np.cos(e) * np.sin(az), np.sin(e)])
    lineas = []
    for qi, ri in zip(q, r0):
        if qi <= 0: continue
        n = 18
        for k in range(n):
            t = 2 * np.pi * (k + 0.5) / n
            p0 = ri + 0.04 * np.array([np.sin(t), np.cos(t)])
            P = linea(E, p0, 0.008, R, [r0[1]])
            lineas.append((P, abs(np.cos(t / 2))))
    planos = np.linspace(0, np.pi, 6, endpoint=False) + 0.2
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    for ip, psi in enumerate(planos):
        for P, w in lineas:
            alcance = np.max(np.hypot(P[:, 0], P[:, 1]))
            P = P[(np.hypot(P[:, 0], P[:, 1]) <= R) & (np.abs(P[:, 1]) <= ZMAX)]
            if len(P) < 3: continue
            X = np.stack([P[:, 0] * np.cos(psi), P[:, 0] * np.sin(psi), P[:, 1]], 1)
            prof = X @ ojo / R                                  # >0: hacia el observador
            seg = np.stack([X[:-1], X[1:]], 1)
            dist = np.linalg.norm(X, axis=1)
            col = np.array(GRAD(np.clip(alcance / R, 0, 1)))
            al = (np.clip(0.5 + 0.6 * prof[:-1], 0.08, 1) * np.clip(1.2 - (dist[:-1] / R) ** 4, 0, 1)
                  * np.clip((ZMAX - np.abs(X[:-1, 2])) / 0.6, 0, 1))
            cols = np.tile(col, (len(seg), 1)); cols[:, 3] = al
            ax.add_collection3d(Line3DCollection(seg, colors=cols, linewidths=0.4 + 0.45 * np.clip(prof[:-1] + 0.5, 0, 1).mean(),
                                                 zorder=3 + prof.mean()))
    # ecuador: equipotencial de la esfera de radio a y su sombra
    t = np.linspace(0, 2 * np.pi, 400)
    a = d * 1.18
    for rr, alp, lw in [(a, 0.9, 0.8)]:
        ax.plot(rr * np.cos(t), rr * np.sin(t), 0 * t, color=FG, lw=lw, ls=(0, (5, 3)), alpha=alp, zorder=6)
    ax.plot(a * np.cos(t), 0 * t, a * np.sin(t), color=FG, lw=0.5, ls=(0, (2, 3)), alpha=0.5, zorder=6)
    ax.plot([0, 0], [0, 0], [-ZMAX, ZMAX], color=MUTED, lw=0.6, ls=(0, (6, 4)), zorder=2)
    for qi, ri in zip(q, r0):
        esfera_sombreada(ax, (0, 0, ri[1]), 0.085 * abs(qi) ** (1 / 3), ROJO if qi > 0 else AZUL, z=9)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_zlim(-ZMAX, ZMAX)
    ax.set_box_aspect((2 * R, 2 * R, 2 * ZMAX), zoom=1.3)
    guardar(fig, "portada_t2.pdf")


# =====================================================================
#  Tema 5: par de cargas +q, -q. Densidad de energía u = eps0 E^2/2 como
#  resplandor en el plano, líneas de campo, equipotenciales y fuerzas
# =====================================================================
def tema5():
    d = 1.0
    q = np.array([1.0, -1.0])
    r0 = np.array([[-d, 0.0], [d, 0.0]])
    E, phi = campo(q, r0)
    L, H = 3.6, 2.4                                         # semiancho y semialto del plano
    fig, ax = lienzo(8.6, 5.6, elev=38, azim=-68)
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    # resplandor: log u, con viñeta para que se funda con el blanco
    X, Y = np.meshgrid(np.linspace(-L, L, 520), np.linspace(-H, H, 360))
    Ex = sum(qi * (X - ri[0]) / (((X - ri[0]) ** 2 + (Y - ri[1]) ** 2) ** 1.5 + 1e-9) for qi, ri in zip(q, r0))
    Ey = sum(qi * (Y - ri[1]) / (((X - ri[0]) ** 2 + (Y - ri[1]) ** 2) ** 1.5 + 1e-9) for qi, ri in zip(q, r0))
    u = np.log10(Ex ** 2 + Ey ** 2 + 1e-12)
    s_ = np.clip((u + 1.6) / 3.4, 0, 1)
    CAL = LinearSegmentedColormap.from_list("cal", ["#FFFFFF", "#FAF0E6", "#F1D3B4", "#E3A982", "#C9708A", "#8E5BC4"])
    col = CAL(s_ ** 1.35)
    vin = 0.85 * np.clip(1 - ((X / L) ** 2 + (Y / H) ** 2) ** 2.2, 0, 1)
    col[..., :3] = 1 - (1 - col[..., :3]) * vin[..., None]
    ax.plot_surface(X, Y, 0 * X, facecolors=col, rstride=2, cstride=2, linewidth=0, shade=False,
                    antialiased=False, rasterized=True, zorder=1)
    def dentro(P):
        return (P[:, 0] / L) ** 2 + (P[:, 1] / H) ** 2 <= 1
    # equipotenciales (trazos finos)
    cs = plt.figure().add_subplot().contour(X, Y, phi(X, Y), levels=np.sort(np.concatenate(
        [-np.geomspace(4, 0.12, 9), np.geomspace(0.12, 4, 9)])))
    for nivel, segs in zip(cs.levels, cs.allsegs):
        for sg in segs:
            if len(sg) < 4: continue
            m = dentro(sg); m = m[:-1] & m[1:]
            r2 = (sg[:, 0] / L) ** 2 + (sg[:, 1] / H) ** 2
            seg = np.stack([sg[:-1], sg[1:]], 1)[m]
            if not len(seg): continue
            seg3 = np.concatenate([seg, np.zeros(seg.shape[:2] + (1,))], -1)
            al = np.clip(1.05 - r2[:-1][m] ** 2, 0, 1) * 0.6
            c = np.array(to_rgb(ROJO if nivel > 0 else AZUL))
            ax.add_collection3d(Line3DCollection(seg3, colors=np.concatenate([np.tile(c, (len(seg), 1)), al[:, None]], 1),
                                                 linewidths=0.4, linestyles=(0, (2.5, 2.5)), zorder=2))
    # líneas de campo
    n = 26
    for k in range(n):
        t = 2 * np.pi * (k + 0.5) / n
        P = linea(E, r0[0] + 0.05 * np.array([np.cos(t), np.sin(t)]), 0.01, 8.0, [r0[1]])
        m = dentro(P); m = m[:-1] & m[1:]
        r2 = (P[:, 0] / L) ** 2 + (P[:, 1] / H) ** 2
        seg = np.stack([P[:-1], P[1:]], 1)[m]
        seg3 = np.concatenate([seg, np.zeros(seg.shape[:2] + (1,))], -1)
        c = np.array(GRAD(0.08 + 0.75 * abs(np.sin(t / 2))))
        al = np.clip(1.1 - r2[:-1][m] ** 2.5, 0.05, 1)
        cols = np.tile(c, (len(seg), 1)); cols[:, 3] = al
        ax.add_collection3d(Line3DCollection(seg3, colors=cols, linewidths=0.9, zorder=3))
        i = len(P) // 2
        if r2[i] < 0.6 and len(P) > 30:
            dv = P[i + 2] - P[i]; dv /= np.hypot(*dv); o = np.array([-dv[1], dv[0]]) * 0.05
            tri = [P[i] + 0.1 * dv, P[i] - 0.03 * dv + o, P[i] - 0.03 * dv - o]
            ax.add_collection3d(Poly3DCollection([[(x, y, 0) for x, y in tri]], facecolor=c[:3],
                                                 alpha=1.0, edgecolor="none", zorder=4))
    # cargas y fuerzas de atracción
    for qi, ri in zip(q, r0):
        esfera_sombreada(ax, (ri[0], ri[1], 0.11), 0.11, ROJO if qi > 0 else AZUL, z=9)
    zf = 0.42
    for (x0, sgn, lab) in [(-d, 1, r"$\vec F$"), (d, -1, r"$-\vec F$")]:
        ax.plot([x0, x0], [0, 0], [0.22, zf], color=MUTED, lw=0.5, ls=(0, (1.5, 1.5)), zorder=8)
        ax.quiver(x0, 0, zf, sgn * 0.62, 0, 0, color=FG, lw=1.3, arrow_length_ratio=0.28, zorder=10)
        ax.text(x0 + sgn * 0.3, 0, zf + 0.12, lab, fontsize=14, color=FG, ha="center", zorder=11)
    ax.set_xlim(-L, L); ax.set_ylim(-H, H); ax.set_zlim(-0.6, 1.4)
    ax.set_box_aspect((2 * L, 2 * H, 2.0), zoom=1.5)
    guardar(fig, "portada_t5.pdf")


if __name__ == "__main__":
    import sys
    q = sys.argv[1:] or ["t2", "t5"]
    if "t2" in q: tema2()
    if "t5" in q and "tema5" in globals(): tema5()
