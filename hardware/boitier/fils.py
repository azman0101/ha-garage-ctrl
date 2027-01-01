#!/usr/bin/env python3
"""Les deux fils de la batterie, suivis pendant tout le montage. Simulation, rien n'est mesure.

    pip install cadquery==2.8.0 numpy==2.5.3 numba==0.68.1 && python3 hardware/boitier/fils.py [longueur en mm] [film.npz]

Chaque fil est une chaine de longueur fixe, raide en flexion, repoussee par les pieces et par l'autre fil. Le film rejoue cette simulation
sans rien y ajouter. Le controle final ne reutilise pas les grilles du calcul : il mesure la distance exacte aux triangles des pieces.
"""
import functools
import sys

import numpy as np
from numba import njit, prange

import boitier as b
from boitier import EP, HAUT, LY, MARGE, P, pave

D = 1.3                                          # mm, fil AWG 26 et sa gaine
R_MIN = 3 * D                                    # rayon conseille
R_PLI = 30.                                      # mm : plie plus serre, le fil ne se redresse pas ; cuivre en brins, hypothese
IPS, DUREE, LEVE = 10, 21, 40                    # film ; hauteur ou l'on tient la carte pour brancher
BOUCLE = np.array([46., -60., -10.5])            # la main y couche le milieu des fils avant de descendre la carte
YDOIGT = -LY - MARGE - b.POCHE[2]                # paroi de la poche, prolongee vers le haut par un doigt
RECUL = 25                                       # fiche tenue devant J2 avant le branchement
B = b.BATTERIE
Y_BAT = -LY / 2 - B['longueur'] / 2              # bout de la batterie d'ou sortent les fils
ARRIERE = np.array([b.J2X, -LY - 7.5, EP + 2.5])      # arriere de la fiche, carte en place


def doux(t, a, c):
    u = min(1, max(0, (t - a) / (c - a)))
    return u * u * (3 - 2 * u)


def pose(t):
    """Position de tout ce qui bouge, a l'instant t. Le film et les controles lisent cette fonction."""
    bat = 60 * (1 - doux(t, .3, 2.5))
    h = LEVE * (1 - doux(t, 8, 12))
    return dict(batterie=bat, carte=h + 90 * (1 - doux(t, 3, 4.8)), visible=t >= 3,
                fiche=np.array([0, -RECUL * (1 - doux(t, 5.5, 7.2)), h + .5 * bat]),
                couvercle=70 * (1 - doux(t, 12.8, 14.8)) + 4 * doux(t, 12.7, 12.8) * (1 - doux(t, 15.3, 16)), pose_couvercle=t >= 12.8,
                bascule=2.5 * doux(t, 17.8, 18.8), ouvert=45 * doux(t, 19, 20.5))


# --- Distances exactes a un maillage
def triangles(piece, tol=.05):
    v, t = piece.val().tessellate(tol, .3)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)]


@njit(cache=False, parallel=True, fastmath=True)
def distance(p, tri):
    """Distance signee (negative dedans) de chaque point au maillage ferme. Point le plus proche du triangle : Ericson, Real-Time Collision Detection."""
    sortie = np.empty(len(p))
    for k in prange(len(p)):
        x, y, z = p[k, 0], p[k, 1], p[k, 2]
        mini, passe = 1e18, 0
        for t in range(len(tri)):
            ax, ay, az = tri[t, 0, 0], tri[t, 0, 1], tri[t, 0, 2]
            ux, uy, uz = tri[t, 1, 0] - ax, tri[t, 1, 1] - ay, tri[t, 1, 2] - az
            vx, vy, vz = tri[t, 2, 0] - ax, tri[t, 2, 1] - ay, tri[t, 2, 2] - az
            px, py, pz = x - ax, y - ay, z - az
            d1, d2 = ux * px + uy * py + uz * pz, vx * px + vy * py + vz * pz
            uu, vv, uv = ux * ux + uy * uy + uz * uz, vx * vx + vy * vy + vz * vz, ux * vx + uy * vy + uz * vz
            d3, d4, d5, d6 = d1 - uu, d2 - uv, d1 - uv, d2 - vv
            va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
            if d1 <= 0 and d2 <= 0: a, b_ = 0., 0.
            elif d3 >= 0 and d4 <= d3: a, b_ = 1., 0.
            elif vc <= 0 and d1 >= 0 and d3 <= 0: a, b_ = d1 / (d1 - d3), 0.
            elif d6 >= 0 and d5 <= d6: a, b_ = 0., 1.
            elif vb <= 0 and d2 >= 0 and d6 <= 0: a, b_ = 0., d2 / (d2 - d6)
            elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: b_ = (d4 - d3) / ((d4 - d3) + (d5 - d6)); a = 1 - b_
            else: a, b_ = vb / (va + vb + vc), vc / (va + vb + vc)
            qx, qy, qz = px - a * ux - b_ * vx, py - a * uy - b_ * vy, pz - a * uz - b_ * vz
            mini = min(mini, qx * qx + qy * qy + qz * qz)
            de = ux * vy - uy * vx                                               # triangles traverses vers le haut ; point a peine decale des aretes
            if abs(de) > 1e-9:
                hx, hy = px + 1.37e-5, py + 2.11e-5
                s, r = (hx * vy - hy * vx) / de, (ux * hy - uy * hx) / de
                if s >= 0 and r >= 0 and s + r <= 1 and az + s * uz + r * vz > z: passe += 1
        sortie[k] = -np.sqrt(mini) if passe % 2 else np.sqrt(mini)
    return sortie


class Grille:
    """Distance precalculee tous les 0,5 mm, pour aller vite pendant la simulation."""
    PAS = .5

    def __init__(self, tri, bas, haut):
        self.bas = np.array(bas, float)
        n = np.ceil((np.array(haut) - bas) / self.PAS).astype(int) + 1
        g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * self.PAS + self.bas
        h = np.array(haut)
        proche = tri[(tri.max(1)[:, :2] >= self.bas[:2] - 4).all(1) & (tri.min(1)[:, :2] <= h[:2] + 4).all(1)]      # toutes hauteurs : le signe en depend
        self.d = np.clip(distance(g, proche), -3, 3).reshape(n)


@functools.cache
def pieces():
    """Maillages a leur place finale. Le boitier de J2 vient de carte.step ; la fiche est un pave."""
    import cadquery as cq
    solides = cq.importers.importStep(str(b.ICI/'carte.step')).solids().vals()
    def proche(s):
        q = s.BoundingBox()
        return q.xmax > 48 and q.xmin < 78 and q.ymin < -38
    groupe = [s for s in solides if proche(s)]
    bat = pave(b.X_BAT - B['largeur'] / 2, b.X_BAT + B['largeur'] / 2, Y_BAT, Y_BAT + B['longueur'], b.Z_SOL, b.Z_SOL + B['epaisseur'])
    fiche = pave(b.J2X - 3, b.J2X + 3, ARRIERE[1], -48.9, EP + .2, EP + 4.8)
    return dict(fond=triangles(b.fond()), plateau=triangles(b.plateau()), couvercle=triangles(b.couvercle()), batterie=triangles(bat), fiche=triangles(fiche)) | \
        {f'carte {i}': triangles(cq.Workplane(s)) for i, s in enumerate(groupe)}


def compile_noyau():
    @njit(cache=False)
    def champ(g, bas, pas, p, q):
        """Distance a la piece en p, et sa pente dans q."""
        u = np.empty(3); k = np.empty(3, np.int64)
        for a in range(3):
            u[a] = (p[a] - bas[a]) / pas
            if u[a] < 0 or u[a] > g.shape[a] - 1.001: return 9.
            k[a] = int(u[a]); u[a] -= k[a]
        q[:] = 0; v = 0.
        for x in range(2):
            for y in range(2):
                for z in range(2):
                    c = g[k[0] + x, k[1] + y, k[2] + z]
                    wx, wy, wz = (u[0] if x else 1 - u[0]), (u[1] if y else 1 - u[1]), (u[2] if z else 1 - u[2])
                    v += c * wx * wy * wz
                    q[0] += (c if x else -c) * wy * wz; q[1] += (c if y else -c) * wx * wz; q[2] += (c if z else -c) * wx * wy
        m = np.sqrt((q * q).sum()) + 1e-9
        q /= m
        return v

    @njit(cache=False)
    def longueur_fixe(x, l, tours):
        for _ in range(tours):
            for w in range(2):
                for i in range(x.shape[1] - 1):
                    d = x[w, i + 1] - x[w, i]
                    e = np.sqrt((d * d).sum()) + 1e-9
                    d *= .5 * (e - l) / e
                    x[w, i] += d; x[w, i + 1] -= d

    @njit(cache=False)
    def contacts(x, r, l, g1, b1, g2, b2, g3, b3, g4, b4, dz, dc, avec_carte, paves, pas, doigt):
        q = np.empty(3); n = x.shape[1]
        for w in range(2):
            for i in range(n):
                p = x[w, i]
                v = champ(g1, b1, pas, p, q)
                if v < r: p += (r - v) * q
                if avec_carte:
                    for g, o in ((g2, b2), (g3, b3)):
                        v = champ(g, o + dz, pas, p, q)
                        if v < r: p += (r - v) * q
                if dc[2] < 30:
                    v = champ(g4, b4 + dc, pas, p, q)
                    if v < r: p += (r - v) * q
                for k in range(paves.shape[0]):
                    lo, hi = paves[k, 0], paves[k, 1]
                    a, m = -1, 1e9
                    dehors = False
                    for c in range(3):
                        u, t = p[c] - lo[c] + r, hi[c] + r - p[c]
                        if u <= 0 or t <= 0: dehors = True; break
                        if u < m: m = u; a = c
                        if t < m: m = t; a = c + 3
                    if not dehors:
                        if a < 3: p[a] -= m
                        else: p[a - 3] += m
                if doigt > 0 and p[1] < YDOIGT + r: p[1] += doigt * min(.05, YDOIGT + r - p[1])
        if doigt > 0:                                                            # la main couche le milieu des fils a gauche, au fond de la poche
            for w in range(2):
                for i in range(n // 2 - 3, n // 2 + 4):
                    e = BOUCLE - x[w, i]
                    m = np.sqrt((e * e).sum()) + 1e-9
                    x[w, i] += doigt * min(.04, m) / m * e
        saute = int(5 / l)                                                       # fil contre fil, et contre lui-meme au-dela de 5 mm
        for a in range(2 * n):
            for c in range(a + 1, 2 * n):
                if a // n == c // n and c - a < saute: continue
                wa, ia, wc, ic = a // n, a % n, c // n, c % n
                e0, e1, e2 = x[wa, ia, 0] - x[wc, ic, 0], x[wa, ia, 1] - x[wc, ic, 1], x[wa, ia, 2] - x[wc, ic, 2]
                e = e0 * e0 + e1 * e1 + e2 * e2
                if e < (D + .15) ** 2:
                    e = np.sqrt(e) + 1e-9
                    f = .5 * (D + .15 - e) / e
                    x[wa, ia, 0] += f * e0; x[wa, ia, 1] += f * e1; x[wa, ia, 2] += f * e2
                    x[wc, ic, 0] -= f * e0; x[wc, ic, 1] -= f * e1; x[wc, ic, 2] -= f * e2

    @njit(cache=False)
    def raideur(x, l, rm, repos):
        n = x.shape[1]
        for w in range(2):
            for i in range(1, n - 1):
                e = (x[w, i - 1] + x[w, i + 1]) / 2 - x[w, i] - repos[w, i]
                m = np.sqrt((e * e).sum()) + 1e-12
                if m > l * l / 2 / R_PLI: repos[w, i] += e * (1 - l * l / 2 / R_PLI / m)      # le cuivre plie garde sa forme
                f = .1 * e
                x[w, i] += f; x[w, i - 1] -= f / 2; x[w, i + 1] -= f / 2
            for m in (2, 4):                                                     # jamais plus serre que le rayon conseille
                mini = 2 * rm * np.sin(m * l / 2 / rm)
                for i in range(n - m):
                    d = x[w, i + m] - x[w, i]
                    e = np.sqrt((d * d).sum()) + 1e-9
                    if e < mini: d *= .25 * (e - mini) / e; x[w, i] += d; x[w, i + m] -= d

    @njit(cache=False)
    def avance(x, avant, repos, l, r, rm, tours, A, C, g1, b1, g2, b2, g3, b3, g4, b4, dz, dc, avec_carte, paves, pas, doigt):
        for w in range(2):
            for i in range(x.shape[1]):
                for c in range(3):
                    v = min(.1, max(-.1, x[w, i, c] - avant[w, i, c]))
                    avant[w, i, c] = x[w, i, c]
                    x[w, i, c] += .6 * v - (.0005 if c == 2 else 0)
        for k in range(tours + 8):
            if k < tours: raideur(x, l, rm, repos)                                      # les derniers tours ne font que lever les contacts
            longueur_fixe(x, l, 3)
            contacts(x, r, l, g1, b1, g2, b2, g3, b3, g4, b4, dz, dc, avec_carte, paves, pas, doigt)
            for w in range(2):
                x[w, 0] = A[w]; x[w, 1] = A[w]; x[w, 1, 1] -= l
                x[w, -1] = C[w]; x[w, -2] = C[w]; x[w, -2, 1] -= l
    return avance


def simule(L=100., sous=60, tours=25):
    """Forme des deux fils a chaque image : tableau (images, 2, n, 3)."""
    avance = compile_noyau()
    T = pieces()
    g1 = Grille(T['fond'], (36, -70, -18), (80, -36, 14))
    g2 = Grille(T['plateau'], (36, -66, -10), (80, -36, 2))
    g3 = Grille(np.concatenate([T[k] for k in T if k.startswith('carte')]), (36, -60, -6), (80, -36, 12))
    g4 = Grille(T['couvercle'], (36, -70, -6), (80, -36, 14))
    n = round(L / 1.25) + 1
    l, r = L / (n - 1), D / 2 + .05
    ecart_bat, ecart_fiche = (-1.5, 1.5), (-1., 1.)
    def bouts(t):
        q = pose(t)
        A = np.array([[62.5 + e, Y_BAT, b.Z_SOL + B['epaisseur'] / 2 + q['batterie']] for e in ecart_bat])
        C = np.array([ARRIERE + q['fiche'] + [e, 0, 0] for e in ecart_fiche])
        return A, C, q
    A, C, _ = bouts(0)
    s = np.linspace(0, 1, n)[:, None]
    x = np.stack([A[i] + (C[i] - A[i]) * s for i in (0, 1)])
    x[:, :, 1] -= 30 * np.sin(np.pi * s[:, 0])
    images, avant, repos = [], x.copy(), np.zeros_like(x)
    for k in range(-15, IPS * DUREE):                                            # quelques images de repos avant le debut
        t0, t1 = max(0, (k - 1) / IPS), max(0, k / IPS)
        for j in range(sous):
            t = t0 + (t1 - t0) * (j + 1) / sous
            A, C, q = bouts(t)
            paves = np.array([[[b.X_BAT - 17.5, Y_BAT, b.Z_SOL + q['batterie']], [b.X_BAT + 17.5, 1.5, b.Z_SOL + B['epaisseur'] + q['batterie']]],
                              [np.array([b.J2X - 3, ARRIERE[1], EP + .2]) + q['fiche'], np.array([b.J2X + 3, -48.9, EP + 4.8]) + q['fiche']]])
            avance(x, avant, repos, l, r, R_MIN + .3, tours, A, C, g1.d, g1.bas, g2.d, g2.bas, g3.d, g3.bas, g4.d, g4.bas, np.array([0, 0, q['carte']]),
                   np.array([0, 0, q['couvercle'] if q['pose_couvercle'] and t < 17.8 else 99.]), q['visible'], paves, Grille.PAS,
                   doux(t, 7.3, 8) * (1 - doux(t, 12, 12.6)))
        if k >= 0: images.append(x.copy())
    return np.array(images)


def rayon(x):
    """Plus petit rayon de courbure de chaque forme (cercle par trois points espaces de 3 segments)."""
    a, c, d = x[..., :-6, :], x[..., 3:-3, :], x[..., 6:, :]
    u, v, w = (np.linalg.norm(q, axis=-1) for q in (c - a, d - c, d - a))
    aire = np.linalg.norm(np.cross(c - a, d - a), axis=-1) / 2
    return (u * v * w / np.maximum(4 * aire, 1e-9)).min(-1)


def serre(x):
    """Milieux compris : deux fois plus de points le long du fil."""
    y = np.empty((len(x) * 2 - 1, 3)); y[::2] = x; y[1::2] = (x[1:] + x[:-1]) / 2
    return y


def controle(film, L, dit):
    """Chaque image : longueur, distance aux pieces, fil contre fil, rayon."""
    T = pieces()
    lon = np.linalg.norm(np.diff(film, axis=2), axis=3).sum(2)
    dit(abs(lon / L - 1).max() < .01, f'fils de {L:.0f} mm : longueur constante sur {len(film)} images ({lon.min():.1f} à {lon.max():.1f} mm)')
    pire = {}
    for k, f in enumerate(film):
        q = pose(k / IPS)
        pts = np.concatenate([serre(w)[3:-3] for w in f])
        place = {'fond': 0, 'batterie': [0, 0, q['batterie']], 'fiche': q['fiche']}
        if q['visible']: place |= {n: [0, 0, q['carte']] for n in T if n == 'plateau' or n.startswith('carte')}
        if q['pose_couvercle'] and q['couvercle'] < 25 and not q['bascule']: place['couvercle'] = [0, 0, q['couvercle']]
        for n, o in place.items():
            m = T[n]; p = pts - o
            if (p.min(0) > m.max((0, 1)) + 2).any() or (p.max(0) < m.min((0, 1)) - 2).any(): continue
            d = distance(p, m).min() - D / 2
            n = 'carte' if n.startswith('carte') else n
            if d < pire.get(n, (9, 0))[0]: pire[n] = (d, k / IPS)
    for n, (d, t) in sorted(pire.items()): dit(d > -.12, f'fils / {n} : {"jeu" if d >= 0 else "contact, enfoncement"} de {abs(d):.2f} mm au plus près (à {t:.1f} s)')
    dd = min(np.linalg.norm(serre(f[0])[:, None] - serre(f[1])[None], axis=2).min() for f in film)
    dit(dd > D - .15, f'fil contre fil : axes à {dd:.2f} mm au moins, pour {D} mm de diamètre')
    r = rayon(film).min(1)
    dit(r.min() > R_MIN * .85, f'courbure la plus serrée : {r.min():.1f} mm (à {r.argmin() / IPS:.1f} s), {r[-1]:.1f} mm une fois rangé ; conseillé {R_MIN:.1f}')
    fin = film[-1].reshape(-1, 3)
    print(f'     une fois rangés : x de {fin[:, 0].min():.0f} à {fin[:, 0].max():.0f}, y de {fin[:, 1].min():.0f} à {fin[:, 1].max():.0f}, z de {fin[:, 2].min():.0f} à {fin[:, 2].max():.0f}')


if __name__ == '__main__':
    echecs = 0
    def dit(ok, texte):
        global echecs
        echecs += not ok
        print('ok   ' if ok else 'ECHEC', texte, flush=True)
    L = float(sys.argv[1]) if len(sys.argv) > 1 else 100.
    film = simule(L)
    if len(sys.argv) > 2: np.savez_compressed(sys.argv[2], fils=film, longueur=L)
    controle(film, L, dit)
    print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
    sys.exit(bool(echecs))
