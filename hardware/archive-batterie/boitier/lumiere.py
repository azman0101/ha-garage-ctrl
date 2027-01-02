#!/usr/bin/env python3
"""LED vues a travers le couvercle : calcul par lancer de photons. Rien n'est mesure.

    pip install numpy==2.5.3 && python3 hardware/archive-batterie/boitier/lumiere.py [--json resultats.json]

1. Photons tires de la LED, diffuses et absorbes dans la paroi : luminance vue de face et a 45 degres.
2. Contraste avec le couvercle eclaire par la piece.
3. Seuil de l'oeil selon Adrian (1989), sujet jeune : « se voit » a partir de 3 fois le seuil, « se remarque » a partir de 10.
"""
import json
import math
import os
import pathlib
import re
import sys

import numpy as np

# LED NCD0805R1, annoncee a 67-195 mcd sous 20 mA, 130 degres (fiche LCSC C84256). Courants calcules.
I20 = (67, 195)                                  # mcd
LED = {'D2 (statut)': (3.3 - 1.8) / 1000, 'D1 (charge)': (5 - 1.9 - .2) / 1000}     # A : R13 et R4 de 1 kohm
LAMBERT = math.log(.5) / math.log(math.cos(math.radians(65)))                       # exposant du lobe
PUCE = (1.2, .8)                                 # mm : surface qui brille

# Hypotheses de matiere a 625 nm, en 1/mm : (diffusion reduite, absorption), plage basse et haute ; reflexion de la surface.
# Aucune valeur mesuree sur un filament precis : c'est la plus grosse incertitude.
MATIERES = {
    'clair (blanc ou gris clair)': ((6, .02), (2, .01), .65),
    'foncé (noir ou anthracite)': ((1, 12), (1, 4), .05),
    'naturel (translucide)': ((.8, .03), (.2, .01), .25),
}
N_PETG = 1.57
PIECES = {'dans le noir': 1, 'à 100 lux': 100, 'à 500 lux': 500}   # lux ; « noir » : une veilleuse
PLUS = os.environ.get('FORME') == 'galet'        # couvercle plus epais d'un millimetre
DISTANCE = 1000                                  # mm
N = 120_000


def fresnel(c, n1, n2):
    """Part reflechie, lumiere non polarisee, cosinus d'incidence c."""
    s = n1 / n2 * np.sqrt(np.maximum(0, 1 - c * c))
    total = s >= 1
    ct = np.sqrt(np.maximum(0, 1 - s * s))
    r = (((n1 * c - n2 * ct) / (n1 * c + n2 * ct)) ** 2 + ((n1 * ct - n2 * c) / (n1 * ct + n2 * c)) ** 2) / 2
    return np.where(total, 1., r), ct


def transmission(mu_s, mu_a, ep, rng, n=N, incidence=1.):
    """Part des photons qui traverse une paroi, et sa repartition : (total, sortie par steradian de face, a 45 degres)."""
    r, c0 = fresnel(np.full(n, incidence), 1, N_PETG)
    vivant = rng.random(n) > r
    uz, z, poids = c0.copy(), np.zeros(n), np.where(vivant, 1., 0)
    mu = mu_s + mu_a
    sorti, angle = np.zeros(n), np.zeros(n)
    for _ in range(4000):
        i = np.flatnonzero(poids > 1e-4)
        if not len(i): break
        pas = -np.log(rng.random(len(i))) / mu
        nz = z[i] + pas * uz[i]
        haut, bas = nz >= ep, nz <= 0
        dedans = ~(haut | bas)
        for bord, face in ((haut, ep), (bas, 0.)):
            j = i[bord]
            R, ct = fresnel(np.abs(uz[j]), N_PETG, 1)
            sort = rng.random(len(j)) >= R
            k = j[sort]
            if face: sorti[k], angle[k] = poids[k], ct[sort]
            poids[k] = 0
            k = j[~sort]
            z[k], uz[k] = face, -uz[k]            # le pas restant est retire : sans effet, loi sans memoire
        k = i[dedans]
        z[k] = nz[dedans]
        poids[k] *= mu_s / mu
        uz[k] = 2 * rng.random(len(k)) - 1        # diffusion isotrope (loi de similitude)
    total = sorti.sum() / n
    def par_sr(c, d=.08):
        m = np.abs(angle - c) < d
        largeur = min(1, c + d) - (c - d)
        return sorti[m].sum() / n / (2 * math.pi * largeur)
    return total, par_sr(1.), par_sr(math.cos(math.pi / 4))


def seuil(L, diametre, distance=DISTANCE):
    """Ecart de luminance a peine visible (Adrian 1989), fond L en cd/m2, tache vue sous un angle alpha."""
    a = math.degrees(math.atan(diametre / distance)) * 60
    l = math.log10(L)
    if L >= .6:
        f, g = math.log10(4.2841 * L ** .1556) + .1684 * L ** .5867, .05946 * L ** .466
    elif L > .00418:
        f, g = 10 ** (-.072 + .3372 * l + .0866 * l * l), 10 ** (-1.256 + .319 * l)
    else:
        f, g = 10 ** (.028 + .173 * l), 10 ** (-.891 + .5275 * l + .0227 * l * l)
    return 2.6 * (f / a + g) ** 2


def intensite(i, borne): return I20[borne] * i / .020 / 1000     # cd, dans l'axe ; proportionnelle au courant


def paroi(courant, borne, matiere, ep, d, trou=5., rng=None):
    """Fenetre mince a d mm de la LED. Luminance (face, 45 degres) en cd/m2 et diametre de la tache."""
    mu_s, mu_a = MATIERES[matiere][borne]
    _, face, biais = transmission(mu_s, mu_a, ep, rng)
    E = intensite(courant, borne) / (d / 1000) ** 2
    bord = 1 / (1 + (trou / 2 / d) ** 2) ** ((3 + LAMBERT) / 2)
    return E * (1 + bord) / 2 * face, E * (1 + bord) / 2 * biais / math.cos(math.pi / 4), trou


def ouverture(courant, borne, d, trou=3.):
    """Trou simple : la puce nue de face ; a 45 degres elle est cachee des que le trou est plus profond que large."""
    L = intensite(courant, borne) / (PUCE[0] * PUCE[1] * 1e-6)
    visible = d * math.tan(math.radians(45)) < trou / 2
    return L, L * math.cos(math.pi / 4) ** LAMBERT if visible else 0., PUCE[0]


def guide(courant, borne, d, diam=4.8, longueur=8.4, rng=None, n=N):
    """Tige translucide a d mm de la LED. Ce qui sort par les cotes est perdu. Meme diffusion que la matiere naturelle."""
    mu_s, mu_a = MATIERES['naturel (translucide)'][borne]
    r2, fuite, vers = (diam / 2) ** 2, 0, []
    c = rng.random(n) ** (1 / (LAMBERT + 1))                      # lobe de la LED
    R, ct = fresnel(c, 1, N_PETG)
    rayon = d * np.sqrt(1 - c * c) / c
    phi = 2 * math.pi * rng.random(n)
    vivant = (rayon ** 2 < r2) & (rng.random(n) > R)
    p = np.stack([rayon * np.cos(phi), rayon * np.sin(phi), np.zeros(n)], 1)[vivant]
    st = np.sqrt(1 - ct * ct)
    u = np.stack([st * np.cos(phi), st * np.sin(phi), ct], 1)[vivant]
    w = np.ones(len(p))
    mu = mu_s + mu_a
    for _ in range(3000):
        if not len(p): break
        pas = -np.log(rng.random(len(p))) / mu
        a = u[:, 0] ** 2 + u[:, 1] ** 2 + 1e-12
        b = p[:, 0] * u[:, 0] + p[:, 1] * u[:, 1]
        cote = (-b + np.sqrt(np.maximum(0, b * b + a * (r2 - p[:, 0] ** 2 - p[:, 1] ** 2)))) / a
        bout = np.where(u[:, 2] > 0, longueur - p[:, 2], -p[:, 2]) / np.where(np.abs(u[:, 2]) < 1e-9, 1e-9, u[:, 2])
        t = np.minimum(pas, np.minimum(cote, bout))
        p = p + t[:, None] * u
        garde = np.ones(len(p), bool)
        k = pas <= np.minimum(cote, bout)                         # diffusion
        m = k.sum()
        z, f = 2 * rng.random(m) - 1, 2 * math.pi * rng.random(m)
        q = np.sqrt(1 - z * z)
        u[k] = np.stack([q * np.cos(f), q * np.sin(f), z], 1)
        w[k] *= mu_s / mu
        k2 = ~k & (bout <= cote)                                  # extremites
        R, ct = fresnel(np.abs(u[k2, 2]), N_PETG, 1)
        sort = rng.random(k2.sum()) >= R
        j = np.flatnonzero(k2)
        x = j[sort]
        vers += list(zip(w[x][u[x, 2] > 0], ct[sort][u[x, 2] > 0]))
        garde[x] = False
        u[j[~sort], 2] *= -1
        k3 = np.flatnonzero(~k & (bout > cote))                   # cote
        nx, ny = p[k3, 0] / math.sqrt(r2), p[k3, 1] / math.sqrt(r2)
        cn = u[k3, 0] * nx + u[k3, 1] * ny
        R, _ = fresnel(np.abs(cn), N_PETG, 1)
        sort = rng.random(len(k3)) >= R
        garde[k3[sort]] = False
        x = k3[~sort]
        u[x, 0] -= 2 * cn[~sort] * nx[~sort]
        u[x, 1] -= 2 * cn[~sort] * ny[~sort]
        p[x, :2] *= .9999
        garde &= w > 1e-4
        p, u, w = p[garde], u[garde], w[garde]
    poids, c = np.array(vers).T
    flux = intensite(courant, borne) * 2 * math.pi / (LAMBERT + 1)
    aire = math.pi * (diam / 2000) ** 2
    def L(v, dc=.08):                                             # luminance moyenne du bout, dans la direction v
        m = np.abs(c - v) < dc
        return flux * poids[m].sum() / n / (2 * math.pi * (min(1, v + dc) - (v - dc))) / aire / v
    guide.rendement = poids.sum() / n
    return L(1.), L(math.cos(math.pi / 4)), diam


def juge(L, fond, diam):
    v = L / seuil(fond, diam)
    return v, 'se remarque' if v >= 10 else 'se voit' if v >= 3 else 'invisible'


def tout():
    rng = np.random.default_rng(433)
    res = []
    def ajoute(led, solution, matiere, ep, f):
        for borne in (0, 1):
            face, biais, diam = f(borne)
            for piece, lux in PIECES.items():
                fond = lux * MATIERES[matiere][2] / math.pi
                for vue, L in (('face', face), ('45°', biais)):
                    v, mot = juge(L, fond, diam)
                    res.append(dict(led=led, solution=solution, matiere=matiere, ep=ep, borne=borne, piece=piece, vue=vue, L=L, fond=fond, contraste=L / fond, niveau=v, verdict=mot))
    for led, i in LED.items():
        for m in list(MATIERES)[:2]:
            for ep in (.4, .6, .8, 1.): ajoute(led, 'paroi', m, ep, lambda b: paroi(i, b, m, ep, 8.6 + PLUS, rng=rng))
            ajoute(led, 'trou de 3 mm', m, 0, lambda b: ouverture(i, b, 9.2 + PLUS))
            ajoute(led, 'guide', m, 0, lambda b: guide(i, b, .8, longueur=8.4 + PLUS, rng=rng))
    return res


def controle():
    """Le calcul retrouve des cas connus."""
    rng = np.random.default_rng(1)
    t = transmission(1e-6, 1e-6, 1., rng)[0]
    assert abs(t - .906) < .01, f'vitre nue : {t}'                         # deux faces n = 1,57, reflexions multiples : 2n/(n2+1)
    t = transmission(1e-6, 1., 1., rng)[0]
    assert abs(t - .90 * math.exp(-1)) < .02, f'Beer-Lambert : {t}'
    for ep in (1., 2.):                                                    # theorie de la diffusion, avec reflexion interne de 0,6
        t, ze = transmission(5, 1e-6, ep, rng)[0], 2 / 3 * 1.6 / .4 / 5
        attendu = (.2 + ze) / (ep + 2 * ze)
        assert abs(t / attendu - 1) < .08, f'paroi diffusante : {t}, attendu {attendu}'
    c = seuil(100, 5) / 100
    assert .008 < c < .05, f'seuil a 100 cd/m2 : {c}'


def choix(res):
    """Le boitier retenu : fenetre mince si clair, guide si fonce. Cas defavorable : LED faible, matiere dense, 45 degres, 500 lux."""
    paroi_retenue = float(re.search(r'^FENETRE = ([\d.]+)', (pathlib.Path(__file__).parent/'boitier.py').read_text(), re.M)[1])
    ok = True
    for solution, m, ep in (('paroi', 'clair (blanc ou gris clair)', paroi_retenue), ('guide', 'foncé (noir ou anthracite)', 0)):
        for led in LED:
            v = [r['niveau'] for r in res if (r['led'], r['solution'], r['matiere'], r['ep']) == (led, solution, m, ep)]
            bon = bool(v) and min(v) >= 3
            ok &= bon
            print('ok   ' if bon else 'ECHEC', f'{led}, {solution}{f" de {ep} mm" if ep else ""}, couvercle {m} : {min(v, default=0):.1f} fois le seuil dans le pire cas (3 demandé)')
    return ok


if __name__ == '__main__':
    controle()
    res = tout()
    bon = choix(res)
    if '--json' in sys.argv: open(sys.argv[sys.argv.index('--json') + 1], 'w').write(json.dumps(res, ensure_ascii=False, indent=1))
    for led in LED:
        print(f'\n{led}, {LED[led] * 1000:.1f} mA : niveau au-dessus du seuil, cas défavorable à favorable')
        print(f'{"":46}' + ''.join(f'{p + " " + v:>20}' for p in PIECES for v in ('face', '45°')))
        vus = dict.fromkeys((r['solution'], r['matiere'], r['ep']) for r in res if r['led'] == led)
        for s, m, e in vus:
            c = [[r['niveau'] for r in res if (r['led'], r['solution'], r['matiere'], r['ep'], r['piece'], r['vue']) == (led, s, m, e, p, v)] for p in PIECES for v in ('face', '45°')]
            print(f'{s + (f" {e} mm" if e else ""):16}{m:30}' + ''.join(f'{min(x):9.1f} à {max(x):<8.0f}' for x in c))
    print('TOUT EST BON' if bon else 'ECHEC')
    sys.exit(not bon)
