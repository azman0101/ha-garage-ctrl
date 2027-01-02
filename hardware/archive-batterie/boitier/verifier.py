#!/usr/bin/env python3
"""Controle le boitier par calcul, avec le modele 3D de la carte (carte.step). Rien n'est mesure sur une piece imprimee.

    python3 hardware/archive-batterie/boitier/verifier.py [dossier]     # dossier : y ecrire les volumes pour rendus.py
"""
import itertools
import math
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt, gp_Vec
from OCP.TopAbs import TopAbs_IN

import boitier as b
from boitier import EP, LX, LY, P, cyl, pave

echecs = 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte)


def commun(a, c):
    return sum(s.Volume() for s in a.intersect(c).solids().vals())


def ecart(a, c):
    return a.val().distance(c.val())


def corps(dx, dy, h, ref, cx=0, cy=0, z=EP):
    x, y = P[ref][0] + cx, P[ref][1] + cy
    return pave(x - dx / 2, x + dx / 2, y - dy / 2, y + dy / 2, z, z + h)


pieces = {n: f() for n, f in b.PIECES.items() if n not in b.A_PART}
fond, plateau, couvercle = pieces.values()

# --- La carte. KiCad n'a pas de modele 3D pour U1, J1, SW1, SW2 et Y1 : volumes d'apres les fiches techniques.
step = cq.importers.importStep(str(b.ICI/'carte.step'))
solides = step.solids().vals()
carte = {
    'carte et pièces KiCad': cq.Workplane(cq.Compound.makeCompound(solides)),
    'U1': pave(80.05, 100.05, -32.65, -14.65, EP, EP + 3.2),
    'J1': corps(8.94, 7.35, 3.26, 'J1'),
    'pattes de J1': pave(78, 88, -48.2, -42, -1.9, 0),
    'SW1': corps(5.1, 5.1, 1.5, 'SW1'), 'SW2': corps(5.1, 5.1, 1.5, 'SW2'),
    'Y1': corps(4.7, 13, 4.5, 'Y1'),
}
cable = pave(b.J1X - 6.175, b.J1X + 6.175, -LY - 27, -LY - .5, b.USB_Z - 3.25, b.USB_Z + 3.25)      # corps maximal d'une fiche USB-C
fiche = pave(b.J2X - 3.2, b.J2X + 3.2, -LY - 15, -48.9, EP, EP + 5)                                 # fiche PH et pli des fils
B = b.BATTERIE
batterie = pave(b.X_BAT - B['largeur'] / 2, b.X_BAT + B['largeur'] / 2, -LY / 2 - B['longueur'] / 2, -LY / 2 + B['longueur'] / 2, b.Z_SOL, b.Z_SOL + B['epaisseur'])
vis = {f'vis {i}': cyl(x, y, 5, EP, EP + 2).union(cyl(x, y, 2.5, EP - 8, EP)) for i, (x, y) in enumerate(b.TROUS, 1)}

# --- 0. Le modele correspond a la carte KiCad actuelle
plaque = max(solides, key=lambda s: s.BoundingBox().xlen)
bb = plaque.BoundingBox()
dit(abs(bb.xlen - LX) + abs(bb.ylen - LY) + abs(bb.zmax - EP) < .1, f'carte de {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zmax:.2f} mm (KiCad ne compte pas le vernis)')
trous = [c.Center() for c in plaque.Faces() if c.geomType() == 'CYLINDER' and abs(c.BoundingBox().xlen - 2.7) < .05]
dit(all(any(abs(t.x - x) + abs(t.y - y) < .05 for t in trous) for x, y in b.TROUS), 'les 4 trous de carte.step sont ceux du fichier KiCad')
j2 = min(solides, key=lambda s: -s.BoundingBox().zmax).BoundingBox()
dit(abs((j2.xmin + j2.xmax) / 2 - b.J2X) < .1, 'J2 de carte.step est à la place du fichier KiCad')

# --- 1. Collisions
for (n, p), (m, c) in itertools.product(pieces.items(), (carte | {'câble USB': cable, 'fiche de J2': fiche, 'batterie': batterie} | vis).items()):
    v = commun(p, c)
    if v > .01: dit(False, f'{n} / {m} : {v:.2f} mm3 en commun')
for (n, p), (m, q) in itertools.combinations(pieces.items(), 2):
    v = commun(p, q)
    dit(v < .01, f'{n} / {m} : aucune matière commune ({v:.2f} mm3)')
dit(commun(batterie, cq.Workplane(cq.Compound.makeCompound(solides))) == 0, 'batterie / carte : aucune matière commune')
if not echecs: dit(True, f'aucune collision : {len(pieces)} pièces imprimées contre la carte, câble, fiche, batterie et 4 vis')
d = min(ecart(couvercle, c) for n, c in carte.items() if n not in ('SW1', 'SW2'))
dit(d >= .25, f'couvercle à {d:.1f} mm au moins de la carte et de ses pièces')
haut = max(c.val().BoundingBox().zmax for c in carte.values())
dit(b.HAUT - haut >= 1, f'pièce la plus haute à {b.HAUT - haut:.1f} mm du toit')
for n, p in pieces.items():
    dit(len(p.solids().vals()) == 1 and p.val().isValid(), f'{n} : un seul volume, valide')

# --- 2. Ouvertures
dit(commun(fond, cable) == 0 and ecart(fond, cable) >= .2, f'USB : le corps du câble (12,35 x 6,5) passe, jeu {ecart(fond, cable):.2f} mm')
jonction = pave(b.J1X - 4.2, b.J1X + 4.2, -LY - 30, -LY - .5, b.USB_Z - 1.2, b.USB_Z + 1.2)
dit(all(commun(p, jonction) == 0 for p in pieces.values()), 'USB : ouverture en face du connecteur')
x, y = P['SW2']
sous = [s for s in couvercle.intersect(cyl(x, y, 1, EP, b.HAUT)).solids().vals()]
jeu = min((s.BoundingBox().zmin for s in sous), default=99) - EP - 1.5
dit(.2 <= jeu <= .6, f'BOOT : poussoir au-dessus du bouton, à {jeu:.1f} mm')
bord = couvercle.intersect(pave(x - 3.4, x + 3.4, y - 18, y + 3.4, b.HAUT + .6, b.HAUT + 2)).solids().vals()
dit(len(bord) == 1 and abs(bord[0].BoundingBox().xlen - 6) < .01, 'BOOT : languette libre sur trois côtés')
x, y = P['SW1']
dit(commun(couvercle, cyl(x, y, 2, EP + 1.5, 50)) == 0, 'RESET : un trombone de 2 mm atteint le bouton')
for r in ('D1', 'D2'):
    if b.GUIDE:
        g = b.guide(r)
        dit(commun(couvercle, g) < .01 and abs(g.val().BoundingBox().zmin - EP - b.LED_H - .8) < .01, f'{r} : guide de lumière enfoncé, à 0,8 mm de la LED')
        dit(all(commun(g, c) == 0 for c in carte.values()), f'{r} : guide sans contact avec la carte')
    else:
        v = couvercle.intersect(cyl(*P[r], 3, EP + 1, 50)).val().BoundingBox().zlen
        dit(abs(v - b.FENETRE) < .05, f'{r} : paroi de {v:.1f} mm au-dessus de la LED')
x, y = P['U2']
dit(commun(couvercle, cyl(x, y, 1, b.HAUT - 1, 50)) == 0, 'aération ouverte au-dessus de U2')
if b.FORME != 'actuel':
    for x, y in b.PATINS:
        patin = cyl(x, y, 10, b.Z_SOL - b.SOL - 1.2, b.Z_SOL - b.SOL + .8)
        dit(commun(fond, patin) < .01 and ecart(patin, batterie) > 0 and commun(fond, cyl(x, y, 10, b.Z_SOL - b.SOL, b.Z_SOL)) > 80, f'patin en ({x:.0f} ; {y:.0f}) : logé, fond non percé')
if b.FORME in ('galet', 'bloc'):
    pouce = pave(b.J1X - 9, b.J1X + 9, b.Y_EXT[0] - 20, -LY - b.MARGE - b.MUR, b.USB_Z - 4, b.USB_Z + 4).edges('|Y').fillet(3)
    dit(commun(fond, pouce) < .01, 'USB : renfoncement de 18 x 8 mm devant la prise, pour les fiches larges')
dit(min(ecart(fond, cable), ecart(fond, fiche)) > 0, 'J2 : 15 mm libres devant la carte')

# --- 3. Zones radio
zones = {'433 MHz (x < 38)': pave(-50, 38, -100, 50, -50, 50), 'Thread (x > 93)': pave(93, 150, -100, 50, -50, 50)}
for n, z in zones.items():
    dit(commun(z, batterie) == 0 and commun(z, fiche) == 0, f'{n} : ni batterie ni fils')
fils = pave(b.J2X - 4, b.J2X + 4, -LY - 14, -LY - 1, b.Z_SOL, 0)
dit(all(commun(p, fils) < .01 for p in pieces.values()), 'chemin des fils libre, de J2 à la batterie, hors des zones radio')
cuivre = pave(2, 38, -49, -1, EP, EP + .035)
corps_ = {n: ecart(p.intersect(cq.Workplane('XY').box(400, 400, 400).cut(pave(-2.6, 1.6, -48.1, -1.9, -40, 40)).cut(cyl(*b.TROUS[0], 6.1, -b.POTEAU, 1))), cuivre) for n, p in pieces.items()}
for n, d in corps_.items(): dit(d >= 5, f'{n} à {d:.1f} mm du cuivre de l’antenne 433 MHz (hors appuis du bord gauche et poteau H1)')
appuis = min(ecart(p, cuivre) for p in pieces.values())
dit(appuis >= .3, f'appuis et poteau H1 à {appuis:.1f} mm au moins du cuivre (exception voulue : la carte doit y être tenue)')
thread = pave(93.5, 100, -32.6, -14.7, EP + .8, EP + .9)
d = min(ecart(p, thread) for p in pieces.values())
dit(d >= 5, f'plastique à {d:.1f} mm de l’antenne Thread')

# --- 4. Batterie et vis
l = b.logement()
dit(all(commun(p, l) < .01 for p in pieces.values()), f'logement de batterie vide : {l.val().BoundingBox().xlen:.0f} x {l.val().BoundingBox().ylen:.0f} x {l.val().BoundingBox().zlen:.0f} mm')
lb = l.val().BoundingBox()
dit(lb.xmin >= 45 and lb.xmax <= 90, 'batterie entre x = 45 et x = 90')
jeux = {'côtés': (lb.xlen - B['largeur']) / 2, 'bouts': (lb.ylen - B['longueur']) / 2, 'gonflement': lb.zlen - B['epaisseur']}
dit(min(jeux.values()) >= 1, 'jeu autour de la batterie : ' + ', '.join(f'{n} {v:.1f} mm' for n, v in jeux.items()))
dit(ecart(plateau, batterie) >= 1 and commun(plateau, pave(50, 85, -40, -10, b.Z_PLATEAU, -b.POTEAU)) > .85 * 35 * 30 * b.PLATEAU, 'cloison pleine entre la batterie et les soudures')
for i, (x, y) in enumerate(b.TROUS, 1):
    ecrou = cq.Workplane('XY', origin=(x, y, b.Z_PLATEAU)).polygon(6, 5 / .8660254).extrude(2)
    dit(commun(plateau, ecrou) == 0 and vis[f'vis {i}'].val().BoundingBox().zmin >= b.Z_PLATEAU - .01, f'vis {i} : écrou logé, bout de vis M2.5 x 8 au ras du plateau') if i != 2 else \
        dit(commun(plateau, ecrou) == 0, f'vis {i} : écrou logé')

# --- 5. Impression
def lit_stl(f):
    import struct
    d = f.read_bytes()
    if d[:5] == b'solid':
        v = [tuple(map(float, l.split()[1:])) for l in d.decode().splitlines() if l.split()[:1] == ['vertex']]
        return list(zip(v[::3], v[1::3], v[2::3]))
    return [tuple(tuple(x[i:i + 3]) for i in (3, 6, 9)) for x in struct.iter_unpack('<12fH', d[84:])]


def surplombs(forme, pas=.2):
    """Pente la plus couchee (degres), pont le plus long entre deux appuis, et avancee la plus longue tenue d'un seul cote (mm)."""
    sol, pire, pont, vide = forme.BoundingBox().zmin, 0, 0, 0
    test = BRepClass3d_SolidClassifier(forme.wrapped)

    def plein(x, y, z):
        test.Perform(gp_Pnt(x, y, z), 1e-4)
        return test.State() == TopAbs_IN

    def marche(x, y, z, dx, dy):
        d = 0                                                    # avance sous la face jusqu'a un appui, ou jusqu'au vide ; un trou de vis (3 mm) se franchit
        trou = 0
        while d < 150:
            d += pas
            if plein(x + d * dx, y + d * dy, z - .05): return d, True
            trou = 0 if plein(x + d * dx, y + d * dy, z + .05) else trou + pas
            if trou > 3: return d, False
        return d, False

    for f in forme.Faces():
        bf = f.BoundingBox()
        if bf.zmax < sol + .01: continue
        u0, u1, v0, v1 = f._uvBounds()
        surface = BRepAdaptor_Surface(f.wrapped)
        for u, v in itertools.product([.02, .25, .5, .75, .98], repeat=2):
            p, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
            surface.D1(u0 + u * (u1 - u0), v0 + v * (v1 - v0), p, du, dv)
            nz = du.Crossed(dv)
            if nz.Magnitude() < 1e-9: continue
            nz = nz.Z() / nz.Magnitude()
            x, y, z = p.X(), p.Y(), p.Z()
            if abs(nz) < .01 or z < sol + .3 or not plein(x, y, z + .05) or plein(x, y, z - .05): continue      # hors de la face, ou pas vers le bas
            if abs(nz) < .999: pire = max(pire, math.degrees(math.asin(abs(nz)))); continue
            axes = [(marche(x, y, z, *d), marche(x, y, z, -d[0], -d[1])) for d in ((1, 0), (0, 1), (.7071, .7071), (.7071, -.7071))]
            ponts = [a[0] + c[0] for a, c in axes if a[1] and c[1]]
            bord = min([d for a in axes for d, tenu in a if tenu] or [99])
            if bord <= 1: vide = max(vide, bord)                          # tout pres d'un appui
            elif ponts: pont = max(pont, min(ponts))
            else: vide = max(vide, bord)
    return pire, pont, vide


for n in b.PIECES:
    piece = pieces.get(n) or b.PIECES[n]()
    s = piece.val().BoundingBox()
    tri = [[tuple(round(c, 4) for c in p) for p in t] for t in lit_stl(b.SORTIE/f'{n}.stl')]
    aretes = {}
    for t in tri:
        for i in range(3): aretes[t[i], t[i - 2]] = aretes.get((t[i], t[i - 2]), 0) + 1
    dit(all(aretes.get((v, u), 0) == k for (u, v), k in aretes.items()), f'{n}.stl : maillage fermé')
    vol = sum(p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0]) + p[2] * (q[0] * r[1] - q[1] * r[0]) for p, q, r in tri) / 6
    dit(abs(vol / piece.val().Volume() - 1) < .003, f'{n}.stl : à jour avec boitier.py')
    # sans support : ni face penchee a plus de 45 degres vers le bas, ni pont de plus de 20 mm, ni avancee de plus de 2 mm dans le vide
    posee = piece.rotate((0, 0, 0), (1, 0, 0), 180) if n in ('couvercle', 'guide') else piece
    pire, pont, vide = surplombs(posee.val())
    dit(pire <= 46 and pont <= 20 and vide <= 2, f'{n} : sans support, pente de {pire:.0f}° au plus, pont de {pont:.0f} mm au plus, avancée dans le vide de {vide:.1f} mm au plus')
    dit(max(s.xlen, s.ylen) <= 180 and s.zlen <= 180, f'{n} : tient sur un plateau de 180 x 180 mm')
if len(sys.argv) > 1:                              # volumes en place, pour rendus.py
    import pathlib
    d = pathlib.Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    autres = [s for s in solides if s is not plaque]
    tout = pieces | {'pcb': cq.Workplane(plaque), 'composants': cq.Workplane(cq.Compound.makeCompound(autres)), 'batterie': batterie, 'cable': cable}
    tout |= {n: carte[n] for n in ('U1', 'J1', 'SW1', 'SW2', 'Y1')} | {n.replace(' ', ''): v for n, v in vis.items()}
    for n, p in tout.items(): cq.exporters.export(p, str(d/f'{n}.stl'), tolerance=.02, angularTolerance=.2)
print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
sys.exit(bool(echecs))
