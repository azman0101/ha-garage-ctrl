#!/usr/bin/env python3
"""Antenne Thread et Wi-Fi du module, selon la carte et le boitier. Resultats dans resultats.json.

    pip install numpy numba && python3 hardware/usb/antenne/simuler.py [cas...]     # environ 1 min 30 par cas"""
import json, pathlib, sys
import numpy as np
import fdtd24 as F
ICI = pathlib.Path(__file__).resolve().parent
FR4, PETG = (4.4, .02), (2.8, .015)
X0, Y0 = 74.15, 16.5             # coin du module sur la carte : antenne vers la droite. x = X0 + Y ; y = Y0 + X
BORD = X0+F.MASSE_Y              # bord de la masse du module
def module():
    diel = [(X0, X0+25.5, Y0, Y0+18, 0, F.EPM, *FR4)]
    met = [(X0+1, BORD, Y0+1, Y0+17, 0, F.EPM), (X0+1.05, X0+18.65, Y0+1.22, Y0+17.02, F.EPM, 3.16)]
    rub = []
    ys, xs = sorted({p[0] for p in F.ANTENNE}), sorted({p[1] for p in F.ANTENNE})       # decoupe du polygone en rectangles
    def dedans(a, b):
        n = False
        for (x1, y1), (x2, y2) in zip(F.ANTENNE, F.ANTENNE[1:]+F.ANTENNE[:1]):
            if (y1 > b) != (y2 > b) and a < x1+(b-y1)*(x2-x1)/(y2-y1): n = not n
        return n
    for a0, a1 in zip(ys, ys[1:]):
        for b0, b1 in zip(xs, xs[1:]):
            if dedans((a0+a1)/2, (b0+b1)/2): rub.append((X0+b0, X0+b1, Y0+a0, Y0+a1, F.EPM, F.EPM))
    rub.append((BORD, X0+19.42, Y0+F.COURT[0], Y0+F.COURT[1], F.EPM, F.EPM))
    cles = [[X0, X0+1, BORD, X0+25.5]+[X0+v for v in xs], [Y0, Y0+1, Y0+17, Y0+18]+[Y0+v for v in ys], [0, .43, F.EPM, 3.16]]
    return diel, met, rub, cles
def cas(carte='pleine', boitier=False, cable=False, vis=False, mur=False, droite=100, masse=BORD,      # 93,4 mm en realite : 0,2 mm d'ecart, pour garder une seule maille au port
        jeu=5.5, entaille=None, fin_m=.38):
    """carte : 'pleine' ; 'decoupee' (entaille autour de l'antenne) ; 'courte' (antenne hors de la carte, conseil d'Espressif)."""
    d, m, r, c = module()
    fin = 93.6 if carte == 'courte' else droite
    base = [(0, fin, 0, 50, -1.6, 0, *FR4)]
    if carte == 'decoupee':
        y0, y1 = entaille or (10, 41); base.append((93.6, droite+1, y0, y1, -1.6, 0, 1, 0)); c[1] += [y0, y1]
    m.append((38, masse, .5, 49.5, -1.6, 0)); c[0] += [0, 38, masse, 93.6, fin]; c[1] += [0, .5, 49.5, 50]; c[2] += [-1.6]
    avant = []
    if boitier:
        x0, x1, y0, y1, z0, z1 = -jeu, droite+jeu, -jeu, 50+jeu, -6.6, 6
        avant = [(x0-2, x1+2, y0-2, y1+2, z0-2, z1+2, *PETG), (x0, x1, y0, y1, z0, z1, 1, 0)]
        c[0] += [x0-2, x0, x1, x1+2]; c[1] += [y0-2, y0, y1, y1+2]; c[2] += [z0-2, z0, z1, z1+2]
    if mur: avant = [(-60, 160, -60, 110, -18.6, -8.6, 2.5, .02)]+avant; c[2] += [-18.6, -8.6]       # platre de 10 mm
    if cable:
        m += [(75.7, 84.7, 0, 7.4, 0, 3.16), (78.7, 81.7, -60, 0, F.EPM, 2.4)]; c[0] += [75.7, 78.7, 81.7, 84.7]; c[1] += [-60, 7.4]; c[2] += [2.4]
    if vis:
        for xv in (50, 80): m += [(xv-4, xv+4, 29.12, 37, -6.6, -3.5), (xv-2, xv+2, 31.3, 35, -35, -6.6)]; c[0] += [xv-4, xv-2, xv+2, xv+4]
        c[1] += [35, 37]; c[2] += [-35, -3.5]
    assert not any(BORD+.01 < v < X0+19.41 for v in c[0]), 'le port doit tenir dans une maille'
    port = (0, (BORD+X0+19.42)/2, Y0+13, F.EPM)
    c[1] += [Y0+13]
    return dict(dielectriques=avant+base+d, metaux=m, rubans=r, port=port, cles=c, zone=((93, 100), (Y0, Y0+18), (-.1, 1)), fin=fin_m)
CAS = {
    'conseil': ("Antenne hors de la carte (conseil d'Espressif)", dict(carte='courte')),
    'pleine': ('Carte pleine sous l’antenne', {}),
    'decoupee': ('Carte découpée autour de l’antenne', dict(carte='decoupee')),
    'pleine-boitier': ('Carte pleine, boîtier', dict(boitier=True)),
    'decoupee-boitier': ('Carte découpée, boîtier', dict(carte='decoupee', boitier=True)),
    'complet': ('Carte découpée, boîtier, câble, vis et mur', dict(carte='decoupee', boitier=True, cable=True, vis=True, mur=True)),
}
CAS |= {f'{n}-fin': (f'{CAS[n][0]}, mailles de 0,25 mm', CAS[n][1] | dict(fin_m=.25)) for n in ('conseil', 'pleine', 'decoupee-boitier')}
CAS |= {f'entaille-{d}': (f'Découpe à {d} mm de chaque côté, boîtier', dict(carte='decoupee', boitier=True, entaille=(Y0-d, Y0+18+d))) for d in (1, 3, 8)}
def dipole():
    """Temoin : dipole demi-onde de 56 mm, ruban de 0,76 mm."""
    f, Z, i = F.simule([], [], [(0, 27.81, 0, .76, 0, 0), (28.19, 56, 0, .76, 0, 0)], (0, 28, .38, 0), [[0, 27.81, 28.19, 56], [0, .38, .76], [0]], ((-1, 57), (-1, 1.76), (-.8, .8)), tns=6)
    return f, Z, i
if __name__ == '__main__':
    sortie = ICI/'resultats.json'; res = json.loads(sortie.read_text()) if sortie.exists() else {}
    for n in sys.argv[1:] or ['dipole', *CAS]:
        f, Z, i = dipole() if n == 'dipole' else F.simule(**cas(**CAS[n][1]))
        s = Z.imag; zero = [round(f[j]/1e6) for j in np.where(np.diff(np.sign(s)) != 0)[0]]
        g = slice(0, None, 10)
        res[n] = dict(f_MHz=[round(v/1e6) for v in f[g]], R=[round(float(v), 2) for v in Z.real[g]], X=[round(float(v), 2) for v in Z.imag[g]], rendement=[round(float(v), 3) for v in i['rendement']])
        z = Z[abs(f-2.442e9).argmin()]; print(n, f'Z(2442) = {z.real:.1f}{z.imag:+.1f}j, X = 0 à {zero} MHz, rendement', res[n]['rendement'], {k: i[k] for k in ('cellules', 'pas', 'reste')}, flush=True)
        res = (json.loads(sortie.read_text()) if sortie.exists() else {}) | {n: res[n]}; sortie.write_text(json.dumps(res, ensure_ascii=False))
