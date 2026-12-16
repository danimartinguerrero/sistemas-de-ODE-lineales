"""Ilustraciones de portada (Temas 0-3 y volumen) y miniaturas del resumen.

Genera PDF con fondo transparente en esta misma carpeta:
    python3 portadas.py
"""
import numpy as np
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LightSource, to_rgb
from mpl_toolkits.mplot3d.art3d import Line3DCollection

ACC, AZUL, LAV, MAG, ROJO, COBRE = "#0B6F82", "#2B53C2", "#5B3BB0", "#A3307A", "#B2302B", "#A35F0C"
MUTED, FG = "#5B6270", "#1C2028"
GRAD = LinearSegmentedColormap.from_list("electro", [ACC, AZUL, LAV, MAG, ROJO, COBRE])
DIVERG = LinearSegmentedColormap.from_list("diverg", [AZUL, ACC, "#E8EDF1", COBRE, ROJO])
FRIO = LinearSegmentedColormap.from_list("frio", [ACC, AZUL, LAV])
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm"})


def lienzo3d(w=7.2, h=4.6, elev=24, azim=-58, zoom=1.0):
    global ZOOM
    ZOOM = zoom
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    ax.set_proj_type("persp", focal_length=0.9)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.patch.set_alpha(0)
    ax.patch.set_alpha(0)
    return fig, ax


def guardar(fig, nombre):
    fig.savefig(nombre, transparent=True, dpi=300)
    plt.close(fig)
    recortar(nombre)


def recortar(nombre, margen=3):
    """Ajusta la caja del PDF al dibujo (sustituye a pdfcrop)."""
    import subprocess, tempfile, os, pikepdf
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "72", "-png", "-singlefile", nombre, os.path.join(d, "p")], check=True)
        im = Image.open(os.path.join(d, "p.png")).convert("L")
    bb = im.point(lambda v: 255 if v < 250 else 0).getbbox()
    if not bb:
        return
    with pikepdf.open(nombre, allow_overwriting_input=True) as pdf:
        pg = pdf.pages[0]
        x0, y0, x1, y1 = [float(v) for v in pg.MediaBox]
        h = y1 - y0
        caja = [x0 + bb[0] - margen, y0 + h - bb[3] - margen, x0 + bb[2] + margen, y0 + h - bb[1] + margen]
        pg.MediaBox = pikepdf.Array(caja); pg.CropBox = pikepdf.Array(caja)
        pdf.save(nombre)


def esfera_sombreada(ax, c, r, color, n=40, alpha=1.0, z=5):
    u, v = np.mgrid[0:2 * np.pi:n * 1j, 0:np.pi:n // 2 * 1j]
    x, y, zz = c[0] + r * np.cos(u) * np.sin(v), c[1] + r * np.sin(u) * np.sin(v), c[2] + r * np.cos(v)
    ls = LightSource(azdeg=315, altdeg=45)
    base = np.array(to_rgb(color))
    nrm = np.stack([x - c[0], y - c[1], zz - c[2]], -1) / r
    luz = np.array([-0.5, -0.4, 0.75]); luz /= np.linalg.norm(luz)
    k = np.clip(nrm @ luz, 0, 1)[..., None]
    col = np.clip(base * (0.55 + 0.6 * k) + 0.35 * k ** 12, 0, 1)
    ax.plot_surface(x, y, zz, facecolors=col, linewidth=0, antialiased=True, shade=False,
                    alpha=alpha, rasterized=True, zorder=z)


# ---------------------------------------------------------------------
#  Tema 0: superficie z = f(x, y), sus curvas de nivel y su gradiente
# ---------------------------------------------------------------------
def tema0():
    def f(x, y):
        return (1.15 * np.exp(-((x - 0.9) ** 2 + (y - 0.35) ** 2) / 0.55)
                - 0.85 * np.exp(-((x + 0.95) ** 2 + (y + 0.55) ** 2) / 0.7)
                + 0.25 * np.exp(-((x + 0.6) ** 2 + (y - 1.3) ** 2) / 0.35))
    fig, ax = lienzo3d(7.0, 7.0, elev=30, azim=-60, zoom=1.08)
    n = 160
    x, y = np.meshgrid(np.linspace(-2.4, 2.4, n), np.linspace(-2.4, 2.4, n))
    z = f(x, y)
    suelo = -1.25
    niveles = np.array([l for l in np.linspace(-0.8, 1.1, 20) if abs(l) > 0.05])
    from matplotlib.colors import TwoSlopeNorm
    TN = TwoSlopeNorm(0, -0.85, 1.15)
    # curvas de nivel proyectadas en el suelo
    cs = plt.figure().add_subplot().contour(x, y, z, levels=niveles)
    for k, segs in enumerate(cs.allsegs):
        t = k / (len(niveles) - 1)
        for s in segs:
            ax.plot(s[:, 0], s[:, 1], np.full(len(s), suelo), color=DIVERG(TN(niveles[k])), lw=0.55, alpha=0.6)
    # líneas de gradiente (descenso más rápido) en el suelo
    gy, gx = np.gradient(z, y[:, 0], x[0])
    from scipy.interpolate import RegularGridInterpolator as RGI
    Gx, Gy = RGI((y[:, 0], x[0]), gx), RGI((y[:, 0], x[0]), gy)
    rng = np.random.default_rng(3)
    for th in []:
        p = np.array([0.9 + 0.12 * np.cos(th), 0.35 + 0.12 * np.sin(th)])
        tray = [p.copy()]
        for _ in range(400):
            g = np.array([Gx((p[1], p[0])), Gy((p[1], p[0]))]).ravel()
            ng = np.linalg.norm(g)
            if ng < 1e-3:
                break
            p = p - 0.02 * g / ng
            if np.abs(p).max() > 2.35:
                break
            tray.append(p.copy())
        tray = np.array(tray)
        ax.plot(tray[:, 0], tray[:, 1], np.full(len(tray), suelo), color=MUTED, lw=0.45, alpha=0.7)
    # superficie translúcida con sus curvas de nivel
    ls = LightSource(azdeg=300, altdeg=40)
    from matplotlib.colors import TwoSlopeNorm
    nrm = TwoSlopeNorm(0, -0.85, 1.15)
    col = ls.shade(z, cmap=DIVERG, vert_exag=0.6, blend_mode="soft", norm=nrm)
    col = 0.7 * col + 0.3
    ax.plot_surface(x, y, z, facecolors=col, rstride=1, cstride=1, linewidth=0, alpha=0.5,
                    antialiased=True, shade=False, rasterized=True)
    for k, segs in enumerate(cs.allsegs):
        t = k / (len(niveles) - 1)
        for s in segs:
            ax.plot(s[:, 0], s[:, 1], f(s[:, 0], s[:, 1]) + 0.004, color=DIVERG(TN(niveles[k])), lw=1.0)
    # malla ligera
    for c in np.linspace(-2.4, 2.4, 13):
        yy = np.linspace(-2.4, 2.4, 120)
        ax.plot(np.full(120, c), yy, f(c, yy), color=MUTED, lw=0.25, alpha=0.35)
        ax.plot(yy, np.full(120, c), f(yy, c), color=MUTED, lw=0.25, alpha=0.35)
    ax.set_xlim(-2.4, 2.4); ax.set_ylim(-2.4, 2.4); ax.set_zlim(suelo, 1.3)
    ax.set_box_aspect((1, 1, 0.62), zoom=ZOOM)
    guardar(fig, "portada_t0.pdf")


# ---------------------------------------------------------------------
#  Tema 1: carga puntual, líneas de campo radiales y superficie gaussiana
# ---------------------------------------------------------------------
def fibonacci(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], -1)


def tema1():
    fig, ax = lienzo3d(7.0, 7.0, elev=18, azim=-55, zoom=1.1)
    R = 1.0
    dirs = fibonacci(84)
    segs, cols = [], []
    for d in dirs:
        for a, b in [(0.16, R), (R, 1.95)]:
            segs.append([d * a, d * b])
            t = 0.5 * (1 - d[2])
            cols.append((*to_rgb(GRAD(0.08 + 0.75 * t)), 0.95 if b > R else 0.55))
    ax.add_collection(Line3DCollection(segs, colors=cols, linewidths=0.75))
    # puntas de flecha en el exterior
    for d in dirs:
        p = d * 1.6
        ax.quiver(*p, *(d * 0.17), color=GRAD(0.08 + 0.75 * 0.5 * (1 - d[2])), lw=0.7,
                  arrow_length_ratio=0.55, normalize=False)
    # superficie gaussiana: malla de meridianos y paralelos
    u = np.linspace(0, 2 * np.pi, 200)
    for th in np.linspace(0, np.pi, 9)[1:-1]:
        ax.plot(R * np.sin(th) * np.cos(u), R * np.sin(th) * np.sin(u), np.full_like(u, R * np.cos(th)),
                color=ACC, lw=0.45, alpha=0.55)
    v = np.linspace(0, np.pi, 120)
    for ph in np.linspace(0, np.pi, 8, endpoint=False):
        ax.plot(R * np.sin(v) * np.cos(ph), R * np.sin(v) * np.sin(ph), R * np.cos(v),
                color=ACC, lw=0.45, alpha=0.55)
        ax.plot(-R * np.sin(v) * np.cos(ph), -R * np.sin(v) * np.sin(ph), R * np.cos(v),
                color=ACC, lw=0.45, alpha=0.55)
    uu, vv = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]
    ax.plot_surface(R * np.cos(uu) * np.sin(vv), R * np.sin(uu) * np.sin(vv), R * np.cos(vv),
                    color=ACC, alpha=0.07, linewidth=0, shade=False, rasterized=True)
    # elemento de superficie y su normal
    d0 = np.array([np.sin(1.0) * np.cos(-0.55), np.sin(1.0) * np.sin(-0.55), np.cos(1.0)])
    ax.quiver(*(d0 * R), *(d0 * 0.55), color=COBRE, lw=1.6, arrow_length_ratio=0.22)
    esfera_sombreada(ax, (0, 0, 0), 0.13, ROJO)
    L = 1.55
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(-L, L)
    ax.set_box_aspect((1, 1, 1), zoom=ZOOM)
    guardar(fig, "portada_t1.pdf")


# ---------------------------------------------------------------------
#  Tema 2: lóbulos del cuadrupolo axial, r = |P2(cos θ)|, y su eje
# ---------------------------------------------------------------------
def tema2():
    fig, ax = lienzo3d(7.0, 7.0, elev=16, azim=-50, zoom=1.22)
    th, ph = np.mgrid[0:np.pi:260j, 0:2 * np.pi:260j]
    P2 = 0.5 * (3 * np.cos(th) ** 2 - 1)
    r = np.abs(P2)
    x, y, z = r * np.sin(th) * np.cos(ph), r * np.sin(th) * np.sin(ph), r * np.cos(th)
    nx, ny, nz = np.gradient(x), np.gradient(y), np.gradient(z)
    # sombreado con la normal numérica
    xu, xv = np.gradient(x, axis=0), np.gradient(x, axis=1)
    yu, yv = np.gradient(y, axis=0), np.gradient(y, axis=1)
    zu, zv = np.gradient(z, axis=0), np.gradient(z, axis=1)
    N = np.stack([yu * zv - zu * yv, zu * xv - xu * zv, xu * yv - yu * xv], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    luz = np.array([-0.55, -0.7, 0.55]); luz /= np.linalg.norm(luz)
    k = np.abs(N @ luz)[..., None]
    pos, neg = np.array(to_rgb(ACC)), np.array(to_rgb(MAG))
    base = np.where((P2 > 0)[..., None], pos, neg)
    col = np.clip(base * (0.45 + 0.7 * k) + 0.30 * k ** 18, 0, 1)
    col = np.concatenate([col, np.full(col.shape[:2] + (1,), 0.93)], -1)
    ax.plot_surface(x, y, z, facecolors=col, rstride=2, cstride=2, linewidth=0, shade=False,
                    antialiased=True, rasterized=True)
    # meridianos finos sobre los lóbulos
    for p0 in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        t = np.linspace(0, np.pi, 400)
        rr = np.abs(0.5 * (3 * np.cos(t) ** 2 - 1)) * 1.003
        ax.plot(rr * np.sin(t) * np.cos(p0), rr * np.sin(t) * np.sin(p0), rr * np.cos(t),
                color="white", lw=0.35, alpha=0.55)
    # eje z y cargas del cuadrupolo lineal (+q, -2q, +q)
    ax.plot([0, 0], [0, 0], [-1.45, 1.45], color=MUTED, lw=0.7, ls=(0, (4, 3)))
    for zc, cc, rr in [(1.32, ROJO, 0.07), (-1.32, ROJO, 0.07)]:
        esfera_sombreada(ax, (0, 0, zc), rr, cc, z=10)
    # anillos de equipotencial en el plano ecuatorial (vista en perspectiva)
    u = np.linspace(0, 2 * np.pi, 200)
    for rad, a in [(0.75, 0.5), (1.05, 0.35), (1.35, 0.22)]:
        ax.plot(rad * np.cos(u), rad * np.sin(u), np.zeros_like(u), color=LAV, lw=0.6, alpha=a)
    L = 1.05
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(-1.4, 1.4)
    ax.set_box_aspect((1, 1, 1.33), zoom=ZOOM)
    guardar(fig, "portada_t2.pdf")


# ---------------------------------------------------------------------
#  Miniaturas para el resumen (2D)
# ---------------------------------------------------------------------
def lienzo2d(w=2.2, h=2.0):
    global ZOOM
    ZOOM = 1.0
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_aspect("equal"); ax.set_axis_off()
    fig.patch.set_alpha(0)
    return fig, ax


def mini_t0():
    fig, ax = lienzo2d()
    x, y = np.meshgrid(np.linspace(-2, 2, 200), np.linspace(-2, 2, 200))
    u, v = 0.35 * x - y, x + 0.35 * y
    sp = ax.streamplot(x, y, u, v, color=np.hypot(u, v), cmap=FRIO, density=1.1, linewidth=0.6,
                       arrowstyle="-")
    circ = plt.Circle((0, 0), 1.95, transform=ax.transData)
    sp.lines.set_clip_path(circ)
    ax.add_patch(plt.Circle((0, 0), 1.95, fill=False, ec=ACC, lw=0.8))
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2)
    guardar(fig, "resumen_t0.pdf")


def mini_t1():
    fig, ax = lienzo2d()
    for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        ax.annotate("", xy=(2.0 * np.cos(a), 2.0 * np.sin(a)), xytext=(0.17 * np.cos(a), 0.17 * np.sin(a)),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.16", color=GRAD(0.1 + 0.6 * (1 + np.sin(a)) / 2),
                                    lw=0.6))
    c = plt.Circle((0, 0), 1.2, fill=True, fc=ACC, alpha=0.08, ec="none")
    ax.add_patch(c)
    ax.add_patch(plt.Circle((0, 0), 1.2, fill=False, ec=ACC, lw=0.9, ls=(0, (4, 2))))
    ax.add_patch(plt.Circle((0, 0), 0.13, fc=ROJO, ec="none"))
    ax.set_xlim(-2.1, 2.1); ax.set_ylim(-2.1, 2.1)
    guardar(fig, "resumen_t1.pdf")


def mini_t2():
    fig, ax = lienzo2d()
    x, y = np.meshgrid(np.linspace(-2, 2, 300), np.linspace(-2, 2, 300))
    d = 0.5
    def campo(q, y0):
        rx, ry = x, y - y0
        r3 = (rx ** 2 + ry ** 2) ** 1.5 + 1e-9
        return q * rx / r3, q * ry / r3
    ex1, ey1 = campo(1, d); ex2, ey2 = campo(-1, -d)
    ex, ey = ex1 + ex2, ey1 + ey2
    sem = [(0.1 * np.cos(a), d + 0.1 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)]
    ax.streamplot(x, y, ex, ey, start_points=sem, color=LAV, linewidth=0.6, arrowsize=0.5,
                  density=3, broken_streamlines=False)
    pot = 1 / np.hypot(x, y - d) - 1 / np.hypot(x, y + d)
    ax.contour(x, y, pot, levels=[-3, -1.2, -0.5, 0.5, 1.2, 3], colors=COBRE, linewidths=0.5)
    ax.add_patch(plt.Circle((0, d), 0.08, fc=ROJO, ec="none", zorder=5))
    ax.add_patch(plt.Circle((0, -d), 0.08, fc=AZUL, ec="none", zorder=5))
    ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35)
    guardar(fig, "resumen_t2.pdf")


# ---------------------------------------------------------------------
#  Tema 3: esfera conductora en un campo uniforme (líneas en 3D, σ ∝ cos θ)
# ---------------------------------------------------------------------
def tema3():
    elev, azim = 20, -62
    fig, ax = lienzo3d(7.0, 7.0, elev=elev, azim=azim, zoom=1.18)
    ax.computed_zorder = False
    a = 1.0
    cam = np.array([np.cos(np.radians(elev)) * np.cos(np.radians(azim)),
                    np.cos(np.radians(elev)) * np.sin(np.radians(azim)), np.sin(np.radians(elev))])
    # función de corriente de Stokes: Ψ = sen²θ (r²/2 + a³/r), θ medido desde el eje x
    X, P = np.meshgrid(np.linspace(-2.6, 2.6, 900), np.linspace(1e-3, 1.75, 500))
    Rr = np.hypot(X, P)
    Psi = (P / Rr) ** 2 * (Rr ** 2 / 2 + a ** 3 / Rr)
    Psi = np.where(Rr < a, np.nan, Psi)
    rho_inf = np.array([0.5, 0.78, 1.04, 1.28, 1.5])
    f2 = plt.figure(); cs = plt.contour(X, P, Psi, levels=np.sort(rho_inf ** 2 / 2)); plt.close(f2)
    caminos = [seg for segs in cs.allsegs for seg in segs if len(seg) > 20]
    # planos meridianos girados de modo que ninguno quede de canto ante la cámara
    f0 = np.arctan2(cam[2], cam[1])
    fases = f0 + np.pi / 10 + np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for k, seg in enumerate(caminos):
        for f in fases:
            pts = np.column_stack([seg[:, 0], seg[:, 1] * np.cos(f), seg[:, 1] * np.sin(f)])
            prof = pts @ cam
            lat = np.linalg.norm(pts - np.outer(prof, cam), axis=1)
            oculto = (prof < 0) & (lat < a * 1.01)
            t = np.clip(np.max(np.abs(seg[:, 1])) / 1.8, 0, 1)
            col = GRAD(0.05 + 0.55 * t)
            for msk, z, al in [(oculto, 1, 0.22), (~oculto, 3, 0.9)]:
                q = np.where(msk, 1.0, np.nan)[:, None] * pts
                ax.plot(q[:, 0], q[:, 1], q[:, 2], color=col, lw=0.75, alpha=al, zorder=z)
            # flecha a la salida (x > 0), solo en la parte visible
            i = np.argmin(np.abs(seg[:, 0] - 1.95))
            if not oculto[i] and abs(seg[i, 0] - 1.95) < 0.05:
                d = pts[min(i + 4, len(pts) - 1)] - pts[i]
                ax.quiver(*pts[i], *(d / np.linalg.norm(d) * 0.16), color=col, lw=0.7,
                          arrow_length_ratio=0.6, zorder=4)
    # esfera coloreada por la densidad inducida σ ∝ cos θ
    u, v = np.mgrid[0:2 * np.pi:120j, 0:np.pi:60j]
    xs, ys, zs = a * np.cos(v), a * np.sin(v) * np.cos(u), a * np.sin(v) * np.sin(u)
    nrm = np.stack([xs, ys, zs], -1) / a
    luz = np.array([0.35, -0.75, 0.6]); luz /= np.linalg.norm(luz)
    k = np.clip(nrm @ luz, 0, 1)[..., None]
    base = np.array([DIVERG(0.5 + 0.5 * c)[:3] for c in xs.ravel()]).reshape(xs.shape + (3,))
    col = np.clip(base * (0.5 + 0.6 * k) + 0.32 * k ** 14, 0, 1)
    ax.plot_surface(xs, ys, zs, facecolors=col, linewidth=0, shade=False, antialiased=True,
                    rasterized=True, zorder=2)
    # flecha del campo aplicado
    ax.quiver(-2.3, 0, 1.68, 1.0, 0, 0, color=FG, lw=1.3, arrow_length_ratio=0.18, zorder=5)
    L = 1.75
    ax.set_xlim(-2.4, 2.4); ax.set_ylim(-L, L); ax.set_zlim(-L, L)
    ax.set_box_aspect((2.4, 1.75, 1.75), zoom=ZOOM)
    guardar(fig, "portada_t3.pdf")


def mini_t3():
    fig, ax = lienzo2d()
    a = 0.8
    X, Y = np.meshgrid(np.linspace(-2, 2, 500), np.linspace(-2, 2, 500))
    R = np.hypot(X, Y)
    Psi = (Y / R) ** 2 * (R ** 2 / 2 + a ** 3 / R)
    Psi = np.where(R < a, np.nan, np.sign(Y) * Psi)
    lv = np.array([0.15, 0.4, 0.7, 1.0, 1.3, 1.6, 1.9]) ** 2 / 2
    ax.contour(X, Y, Psi, levels=np.concatenate([-lv[::-1], lv]), colors=ACC, linewidths=0.6)
    phi = -(R - a ** 3 / R ** 2) * X / R
    phi = np.where(R < a, np.nan, phi)
    ax.contour(X, Y, phi, levels=np.linspace(-1.8, 1.8, 9), colors=COBRE, linewidths=0.45,
               linestyles=[(0, (3, 2))])
    t = np.linspace(0, 2 * np.pi, 200)
    ax.add_patch(plt.Circle((0, 0), a, fc="#DCE6EC", ec=FG, lw=0.8, zorder=4))
    for ang in np.linspace(0, 2 * np.pi, 14, endpoint=False):
        c = np.cos(ang)
        if abs(c) > 0.3:
            ax.text(1.12 * a * np.cos(ang), 1.12 * a * np.sin(ang), "+" if c > 0 else "\u2212",
                    color=ROJO if c > 0 else AZUL, ha="center", va="center", fontsize=6, zorder=5)
    circ = plt.Circle((0, 0), 1.95, transform=ax.transData)
    for c in ax.collections:
        c.set_clip_path(circ)
    ax.add_patch(plt.Circle((0, 0), 1.95, fill=False, ec=ACC, lw=0.8))
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2)
    guardar(fig, "resumen_t3.pdf")


if __name__ == "__main__":
    import sys
    quien = sys.argv[1:] or ["t0", "t1", "t2", "t3", "m"]
    if "t0" in quien: tema0()
    if "t1" in quien: tema1()
    if "t2" in quien: tema2()
    if "t3" in quien: tema3()
    if "m" in quien: mini_t0(); mini_t1(); mini_t2(); mini_t3()
