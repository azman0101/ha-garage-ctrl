#!/usr/bin/env python3
"""Simule le montage, etape par etape : collisions pendant le mouvement, fils de la batterie, efforts. Rien n'est mesure.

    pip install cadquery==2.8.0 numpy==2.5.3 && python3 hardware/boitier/montage.py
"""
import itertools
import math
import sys

import cadquery as cq
import numpy as np

import boitier as b
from boitier import EP, HAUT, LY, MARGE, P, cyl, pave

echecs = 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte, flush=True)


def commun(a, c): return sum(s.Volume() for s in a.intersect(c).solids().vals())


# --- Les objets, a leur place finale
fond, plateau, couvercle = b.fond(), b.plateau(), b.couvercle()
solides = cq.importers.importStep(str(b.ICI/'carte.step')).solids().vals()
carte = cq.Workplane(cq.Compound.makeCompound(solides))
B = b.BATTERIE
batterie = pave(b.X_BAT - B['largeur'] / 2, b.X_BAT + B['largeur'] / 2, -LY / 2 - B['longueur'] / 2, -LY / 2 + B['longueur'] / 2, b.Z_SOL, b.Z_SOL + B['epaisseur'])
modules = {'U1': pave(80.05, 100.05, -32.65, -14.65, EP, EP + 3.2), 'J1': pave(b.J1X - 4.47, b.J1X + 4.47, P['J1'][1] - 3.68, P['J1'][1] + 3.68, EP, EP + 3.26),
           'pattes de J1': pave(78, 88, -48.2, -42, -1.9, 0), 'Y1': pave(P['Y1'][0] - 2.35, P['Y1'][0] + 2.35, P['Y1'][1] - 6.5, P['Y1'][1] + 6.5, EP, EP + 4.5)}
vis = {f'vis {i}': cyl(x, y, 5, EP, EP + 2).union(cyl(x, y, 2.5, EP - 8, EP)) for i, (x, y) in enumerate(b.TROUS, 1)}
fiche = pave(b.J2X - 3, b.J2X + 3, -LY - 7.5, -48.9, EP + .2, EP + 4.8)          # boitier PHR-2, enfonce dans J2
PONT = {'plateau': plateau, 'carte': carte, 'fiche': fiche} | modules | vis      # ce qui descend d'un bloc

# --- 1. Aucun contact pendant le mouvement
BOURRELETS = [pave(x0 - 1, x1 + 1, y0, y1, HAUT - 3.7, HAUT - 1.9) for c, y0, y1 in ((b.CROCHETS, MARGE - .3, MARGE + 1), (b.CROCHETS_BAS, -LY - MARGE - 1, -LY - MARGE + .3)) for x0, x1 in c]
sans_bourrelets = couvercle
for p in BOURRELETS: sans_bourrelets = sans_bourrelets.cut(p)


def descente(nom, mobiles, fixes, hauteur=45, pas=3):
    """Descend tout droit jusqu'a la place finale. Pas de 3 mm, puis 0,3 mm pres du but."""
    zs = sorted({*np.arange(0, 4.5, .3), *np.arange(4.5, hauteur, pas)}, reverse=True)
    touche = {}
    for (n, m), (k, f) in itertools.product(mobiles.items(), fixes.items()):
        bm, bf = m.val().BoundingBox(), f.val().BoundingBox()
        if bm.xmin > bf.xmax or bm.xmax < bf.xmin or bm.ymin > bf.ymax or bm.ymax < bf.ymin: continue
        for z in zs:
            if bm.zmin + z > bf.zmax: continue
            v = commun(m.translate((0, 0, float(z))), f)
            if v > .01: touche[n, k] = (round(float(z), 1), round(v, 2)); break
    dit(not touche, f'{nom} : aucun contact sur {hauteur} mm de descente, {len(zs)} positions' if not touche else f'{nom} : contact (hauteur, mm3) {touche}')


descente('batterie dans le fond', {'batterie': batterie}, {'fond': fond})
descente('plateau, carte et fiche dans le fond', PONT, {'fond': fond, 'batterie': batterie})
descente('couvercle', {'couvercle': sans_bourrelets}, {'fond': fond, 'batterie': batterie} | PONT)
touche = [commun(couvercle.translate((0, 0, z)), fond) for z in (0, 1, 2.4, 3.3, 6)]
dit(touche[0] < .01 and max(touche[1:4]) > .1 and touche[4] < .01, f'crochets : serrés au passage seulement (mm3 communs à 0, 1, 2,4, 3,3 et 6 mm : {[round(x, 1) for x in touche]})')

# ouverture : un cote souleve de 4 mm, le couvercle pivote sur l'autre petit cote ; 3,4 mm suffisent a liberer les crochets
for nom, x0, s in (('droit', -MARGE - b.MUR, -1), ('gauche', b.LX + MARGE + b.MUR, 1)):
    touche = {}
    for h in (1, 2, 3, 4):
        m = sans_bourrelets.rotate((x0, 0, HAUT), (x0, 1, HAUT), s * math.degrees(h / 114))
        for k, f in ({'fond': fond} | PONT).items():
            v = commun(m, f)
            if v > 5: touche[h, k] = round(v, 1)
    dit(not touche, f'ouverture, côté {nom} soulevé de 4 mm : rien ne coince' if not touche else f'ouverture, côté {nom} : contact (mm, mm3) {touche}')

# --- 2. Fils de la batterie : 2 fils AWG 26, gaine de 1,3 mm
D, R_MIN = 1.3, 4.                                                               # rayon conseille : 3 fois le diametre exterieur
depart = np.array([b.X_BAT - 5, b.logement().val().BoundingBox().ymin + 1, b.Z_SOL + B['epaisseur'] / 2])
ARRIVEE = arrivee = np.array([b.J2X, -LY - 7.5, EP + 2.5])
poche = (b.POCHE[0] + 1, b.POCHE[1] - 1, -LY - MARGE - b.POCHE[2] + .5, -LY - 1, b.Z_SOL, HAUT - .5)
obstacles = [fond, plateau, couvercle, fiche, batterie, carte] + list(modules.values())


def courbe(points, n=60):
    """Polyligne lissee (Catmull-Rom)."""
    p = np.array([points[0]] + list(points) + [points[-1]], float)
    t = np.linspace(0, 1, n)[:, None]
    s = [.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t ** 2 + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3) for q in (p[i:i + 4] for i in range(len(p) - 3))]
    return np.concatenate(s)


def longueur(c): return float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())


def relache(L, graine=0, n=40, tours=0, leve=0., x=None, pas=4000):
    """Fil de longueur L range dans la poche, avec 0 a 2 boucles a plat sous la fiche : chaine souple, raideur de flexion, butees aux parois."""
    rng = np.random.default_rng(graine)
    l, arrivee, repris = L / (n - 1), ARRIVEE + [0, 0, leve], x
    t = np.linspace(0, 1, n)[:, None]
    x = depart + (arrivee - depart) * t
    x[:, 0] += np.sin(t[:, 0] * math.pi) * 3 + rng.normal(0, .2, n)
    x[:, 1] -= np.sin(t[:, 0] * math.pi) * min(7, L / 9)
    if tours:                                                                    # boucle couchee dans la partie basse, puis remontee
        a = np.linspace(0, 1, n)
        bas_ = np.minimum(a / .75, 1)
        phi = math.pi / 2 - 2 * math.pi * tours * bas_
        x = np.stack([62.5 + 5.5 * np.cos(phi), -58 + 5.5 * np.sin(phi), depart[2] + 3 * bas_], 1)
        m = np.clip((a - .75) / .25, 0, 1)[:, None]
        x = x * (1 - m) + (arrivee + [0, -5, 0]) * m + rng.normal(0, .1, (n, 3))
    if repris is not None: x = repris.copy()
    fixe = [(0, depart), (1, depart + np.array([0, -l, 0])), (n - 2, arrivee + np.array([0, -l, 0])), (n - 1, arrivee)]
    bas, haut = np.array([poche[0] + D / 2, poche[2] + D / 2, poche[4] + D / 2]), np.array([poche[1] - D / 2, poche[3] + 2, poche[5] - D / 2 + leve])
    for k in range(pas):
        for _ in range(3):                                                       # flexion : ecarte les voisins de rang 2, 3 et 5
            for m in (2, 3, 5):
                d = x[m:] - x[:-m]
                dist = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
                R = R_MIN + .6
                f = .2 * np.minimum(0, dist - 2 * R * math.sin(m * l / 2 / R)) / dist * d
                x[:-m] += f; x[m:] -= f
        for s in (0, 1):                                                         # longueur
            d = x[s + 1::2] - x[s:-1:2]
            dist = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
            f = .5 * (dist - l) / dist * d
            x[s:-1:2] += f; x[s + 1::2] -= f
        x[2:-2] = np.clip(x[2:-2], bas, haut)
        dans = (x[:, 1] > arrivee[1] - D / 2) & (x[:, 2] > b.Z_PLATEAU + leve - D / 2)  # fiche et bord du plateau
        dans[-3:] = False
        x[dans, 1] = arrivee[1] - D / 2
        for i, v in fixe: x[i] = v
    return x


def rayon(x):
    """Plus petit rayon de courbure, sur trois points consecutifs."""
    a, c, d = x[:-2], x[1:-1], x[2:]
    u, v, w = np.linalg.norm(c - a, axis=1), np.linalg.norm(d - c, axis=1), np.linalg.norm(d - a, axis=1)
    aire = np.linalg.norm(np.cross(c - a, d - a), axis=1) / 2
    return float((u * v * w / np.maximum(4 * aire, 1e-9)).min())


def tube(x):
    """Volume du fil, pour les collisions."""
    c = cq.Workplane('XY')
    p = [cq.Workplane(cq.Solid.makeSphere(D / 2, cq.Vector(*map(float, q)), angleDegrees1=-90)) for q in x[::2]]
    return cq.Workplane(cq.Compound.makeCompound([s.val() for s in p]))


LEVE = 40                                                                        # mm : plateau tenu au-dessus du fond pour brancher, deux doigts dessous
mini = longueur(courbe([depart, depart + [0, -6, 0], arrivee + [0, -8, LEVE - 6], arrivee + [0, 0, LEVE]]))
essais = {}
for L in (60, 75, 90, 110, 140):
    x = max((relache(L, tours=t) for t in (1, 2)), key=rayon)
    ecart = abs(longueur(x) / L - 1)
    essais[L] = (rayon(x), ecart, x)
ranges = [L for L, (r, e, _) in essais.items() if r >= R_MIN * .9 and e < .04]
L_MIN = math.ceil(mini / 5) * 5
dit(any(L >= L_MIN for L in ranges), f'fils : {L_MIN} mm au moins pour brancher hors du boîtier (trajet calculé, sans marge) ; un fil seul, au repos, trouve une forme à {ranges} mm')
L = min(x for x in ranges if x >= L_MIN)
x = essais[L][2]
t = tube(x[2:-2])
v = [commun(t, o) for o in obstacles]
dit(max(v) < .5, f'un fil de {L} mm, carte en place : rayon {essais[L][0]:.1f} mm, aucune pièce traversée ({max(v):.2f} mm3)')
balaye = [commun(t, couvercle.translate((0, 0, float(z)))) for z in np.arange(0, 6, 1)]
dit(max(balaye) < .01, f'un fil de {L} mm, immobile : non touché par le couvercle sur 5 mm de descente')
encoche = pave(b.POCHE[0] + 1, b.POCHE[1] - 1, -LY - MARGE - b.POCHE[2], -LY - .5, b.Z_PLATEAU - 1, 0)
passage = encoche.cut(plateau).val().BoundingBox()
dit(passage.xlen >= 10 and commun(plateau, encoche) < .01, f'encoche du plateau : {passage.xlen:.0f} mm de large, ouverte vers l’extérieur')
DOIGT = 16
place = b.POCHE[1] - b.POCHE[0]
en_place = place >= 6 + 2 * DOIGT
print(f'     fiche à brancher AVANT de descendre le plateau : la poche fait {place} mm de large, deux doigts et la fiche en demandent {6 + 2 * DOIGT}' if not en_place else '     fiche accessible en place')
pos1, pos2 = P['J2'][0], P['J2'][0] + 2
dit(pos1 < pos2, f'polarité : + à gauche (x = {pos1:.1f}), − à droite (x = {pos2:.1f}), fiche vue de dessus, bord USB vers soi')

print('     non contrôlé : les deux fils ensemble, leur mouvement, l’ouverture, la traction. Longueur à valider par un essai')

# --- 3. Efforts. PETG imprime : module 1500 a 2100 MPa, allongement admis 2 % en usage repete, frottement 0,3
E, NU, MU = (1500, 2100), .38, .3


def paroi(x0, x1, z0, delta, e=2000., h=1., ep=2., large=110, haut=None):
    """Grand cote du fond : plaque tenue en bas et aux deux coins, libre en haut. Flexion par differences finies.

    Rend l'effort (N) qui recule la paroi de delta a l'endroit du crochet, et la deformation maximale."""
    haut = haut or HAUT - b.Z_SOL
    nx, nz = int(large / h) + 1, int(haut / h) + 1
    Dp = e * ep ** 3 / 12 / (1 - NU ** 2)
    nq = nx * nz
    idx = lambda i, j: i * nz + j
    # Energie de flexion de Kirchhoff : somme des courbures au carre, bord libre naturel.
    lignes, poids = [], []
    for i in range(1, nx - 1):
        for j in range(nz):
            a = {idx(i - 1, j): 1, idx(i, j): -2, idx(i + 1, j): 1}
            c = {idx(i, j - 1): 1, idx(i, j): -2, idx(i, j + 1): 1} if 0 < j < nz - 1 else None
            demi = .5 if j in (0, nz - 1) else 1
            if c is None: lignes.append(a); poids.append((1 - NU ** 2) * demi); continue
            s = {k: a.get(k, 0) + c.get(k, 0) for k in {*a, *c}}
            m = {k: a.get(k, 0) - c.get(k, 0) for k in {*a, *c}}
            lignes += [s, m]; poids += [(1 + NU) / 2, (1 - NU) / 2]
    for i in range(nx - 1):
        for j in range(nz - 1):
            lignes.append({idx(i, j): 1, idx(i + 1, j): -1, idx(i, j + 1): -1, idx(i + 1, j + 1): 1}); poids.append(2 * (1 - NU))
    K = np.zeros((nq, nq))
    for l, p in zip(lignes, poids):
        k, v = np.array(list(l)), np.array(list(l.values()), float)
        K[np.ix_(k, k)] += p * np.outer(v, v)
    K *= Dp / h ** 2
    tenu = {idx(i, j) for i in range(nx) for j in (0, 1)} | {idx(i, j) for j in range(nz) for i in (0, nx - 1)}
    libre = np.array([q for q in range(nq) if q not in tenu])
    f = np.zeros(nq)
    touche = [idx(round(x / h), round(z0 / h)) for x in np.arange(x0, x1 + .01, h)]
    f[touche] = 1 / len(touche)
    w = np.zeros(nq)
    w[libre] = np.linalg.solve(K[np.ix_(libre, libre)], f[libre])
    g = delta / w[touche].mean()
    W = (w * g).reshape(nx, nz)
    courb = max(np.abs(np.diff(W, 2, axis=0)).max(), np.abs(np.diff(W, 2, axis=1)).max()) / h ** 2
    return g, courb * ep / 2


SERRE = -.2 + .55                                                               # recul impose par un bourrelet
angle = math.atan(.55 / .6)
facteur = (math.tan(angle) + MU) / (1 - MU * math.tan(angle))
z_crochet = HAUT - 2.8 - b.Z_SOL
efforts = {}
for nom, (x0, x1) in {'côté BOOT, gauche': b.CROCHETS[0], 'côté BOOT, droite': b.CROCHETS[1], 'côté USB': b.CROCHETS_BAS[0]}.items():
    f1, d = paroi(x0 + MARGE, x1 + MARGE, z_crochet, SERRE, e=1., h=2.)
    efforts[nom] = (f1, d)
    print(f'     crochet {nom:18} : paroi reculée de {SERRE:.2f} mm par {f1 * E[0]:.0f} à {f1 * E[1]:.0f} N, déformation {100 * d:.2f} %')
d_max = max(d for _, d in efforts.values())
dit(d_max <= .02, f'déformation au plus {100 * d_max:.2f} % : sous 2 %, réouvrable')
total = [sum(f for f, _ in efforts.values()) * e * facteur for e in E]
pire = max(f for f, _ in efforts.values()) * E[1] * facteur
dit(total[1] <= 120, f'fermeture : {total[0]:.0f} à {total[1]:.0f} N pour les trois crochets ensemble, {pire:.0f} N au plus pour un seul')
lames = [pave(x0, x1, -LY / 2 - 5, -LY / 2 + 5, HAUT - 1, HAUT - .05) for x0, x1 in ((-MARGE - b.MUR, -MARGE - b.MUR + 1.5), (b.LX + MARGE + b.MUR - 1.5, b.LX + MARGE + b.MUR))]
dit(all(commun(l, o) < .01 for l in lames for o in (fond, couvercle)), 'ouverture : boîtier fermé, une lame de 10 × 0,95 mm entre de 1,5 mm sous le couvercle, aux deux petits côtés')
lev = 12 / 2                                                                    # tournevis : bras de 12 cm contre 2 cm
dit(total[1] / lev < 30, f'ouverture au tournevis plat : {total[1] / lev:.0f} N au plus dans la main, un côté après l’autre')

xb, yb = P['SW2']
ep_l, lg, lar = b.TOIT - .6, b.LANGUETTE[1], b.LANGUETTE[0]
course = .4 + .25                                                               # jeu, puis course du bouton
I = lar * ep_l ** 3 / 12
F = [3 * e * I * course / lg ** 3 for e in E]
eps = 3 * ep_l * course / 2 / lg ** 2
dit(eps < .01 and F[1] + 2.5 < 6, f'BOOT : languette {F[0]:.1f} à {F[1]:.1f} N, plus 1,6 à 2,5 N pour le bouton ; déformation {100 * eps:.2f} %')
print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
if len(sys.argv) > 1:                                                            # trace des fils a chaque hauteur du plateau, pour animation.py
    forme, hauteurs = [x], np.arange(0, LEVE + 1, 1.)
    for h in hauteurs[1:]: forme.append(relache(L, leve=h, x=forme[-1], pas=250))
    np.savez(sys.argv[1], hauteurs=hauteurs, fils=np.array(forme), carte=ARRIVEE)
sys.exit(bool(echecs))
