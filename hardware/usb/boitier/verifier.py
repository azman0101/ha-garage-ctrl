#!/usr/bin/env python3
"""Controle le boitier par calcul, avec le modele 3D de la carte (carte.step). Rien n'est mesure sur une piece imprimee.

    python3 hardware/usb/boitier/verifier.py [dossier]     # dossier : y ecrire les volumes pour rendus.py
"""
import itertools
import math
import pathlib
import struct
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt, gp_Vec
from OCP.TopAbs import TopAbs_IN

import boitier as b
from boitier import EP, HAUT, LX, LY, P, cyl, pave

echecs = 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte)


def commun(a, c):
    return sum(s.Volume() for s in a.intersect(c).solids().vals())


def ecart(a, c):
    return a.val().distance(c.val())


def corps(dx, dy, h, ref):
    x, y = P[ref]
    return pave(x - dx / 2, x + dx / 2, y - dy / 2, y + dy / 2, EP, EP + h)


pieces = {n: f() for n, f in b.PIECES.items()}
fond, couvercle, gabarit = pieces.values()
boite = {'fond': fond, 'couvercle': couvercle}

# --- La carte. KiCad n'a pas de modele 3D pour U1, J1, SW1, SW2 et Y1 : volumes d'apres les fiches techniques.
solides = cq.importers.importStep(str(b.ICI/'carte.step')).solids().vals()
plaque = max(solides, key=lambda s: s.BoundingBox().xlen)
ux, uy = P['U1']
carte = {
    'carte et pièces KiCad': cq.Workplane(cq.Compound.makeCompound(solides)),
    'U1': pave(ux - 12.75, ux + 12.75, uy - 9, uy + 9, EP, EP + 3.2),
    'J1': corps(8.94, 7.35, 3.26, 'J1'), 'pattes de J1': pave(b.J1X - 5, b.J1X + 5, -8.5, -1.5, -1.9, 0),
    'SW1': corps(5.1, 5.1, 1.5, 'SW1'), 'SW2': corps(5.1, 5.1, 1.5, 'SW2'), 'Y1': corps(4.7, 13, 4.5, 'Y1'),
}
cable = pave(b.J1X - 6.175, b.J1X + 6.175, .5, 27, b.USB_Z - 3.25, b.USB_Z + 3.25)          # corps maximal d'une fiche USB-C

# --- 0. Le modele correspond a la carte KiCad actuelle
bb = plaque.BoundingBox()
dit(abs(bb.xlen - LX) + abs(bb.ylen - LY) + abs(bb.zmax - EP) < .1, f'carte de {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zmax:.2f} mm (KiCad ne compte pas le vernis)')
trous = [c.Center() for c in plaque.Faces() if c.geomType() == 'CYLINDER' and abs(c.BoundingBox().xlen - 2.7) < .05]
dit(all(any(abs(t.x - x) + abs(t.y - y) < .05 for t in trous) for x, y in b.TROUS), 'les 4 trous de carte.step sont ceux du fichier KiCad')
dit(not any(plaque.isInside(cq.Vector(x, y, .8)) for x in (94, 97, 99.5) for y in (-11, -25, -40)), 'carte découpée autour de l’antenne Thread et Wi-Fi')
centres = [s.BoundingBox().center for s in solides if s is not plaque]
dit(all(any(math.hypot(c.x - P[r][0], c.y - P[r][1]) < .6 for c in centres) for r in ('U3', 'U5', 'C4', 'D2', 'F1')), 'U3, U5, C4, D2 et F1 de carte.step sont à la place du fichier KiCad')

# --- 1. Collisions, boitier ferme puis pendant le montage
for (n, p), (m, c) in itertools.product(boite.items(), (carte | {'câble USB': cable}).items()):
    w = commun(p, c)
    if w > .01: dit(False, f'{n} / {m} : {w:.2f} mm3 en commun')
w = commun(fond, couvercle)
dit(w < .01, f'fond / couvercle : aucune matière commune ({w:.2f} mm3)')
if not echecs: dit(True, 'aucune collision : 2 pièces imprimées contre la carte, ses pièces et le câble')
# la carte descend droit dans le fond, puis le couvercle ; les bourrelets seuls forcent
for h in (1, 2, 4, 8, 14):
    for n, c in carte.items():
        if commun(fond, c.translate((0, 0, h))) > .01: dit(False, f'montage : {n} touche le fond, carte levée de {h} mm')
        if commun(couvercle.translate((0, 0, h)), c) > .01: dit(False, f'montage : {n} touche le couvercle levé de {h} mm')
force = sum(commun(couvercle.translate((0, 0, h)), fond) for h in (.9, 1.5, 3))
sans = couvercle
for n, s, paroi in b.COTES:
    for x0, x1 in b.CROCHETS[n]: sans = sans.cut(b.bords(x0 - 1, x1 + 1, paroi, -.19, 1, HAUT - b.BOURRELET - .7, HAUT - b.BOURRELET + .7, s))
dit(force > 0 and all(commun(sans.translate((0, 0, h)), fond) < .01 for h in (.5, 1.2, 2, 3.5, 6)), 'montage : carte et couvercle descendent droit, seuls les crochets forcent')
d = min(ecart(couvercle, c) for n, c in carte.items() if n not in ('SW1', 'SW2'))
dit(d >= .19, f'couvercle à {d:.1f} mm de la carte, qu’il bloque')
haut = max(c.val().BoundingBox().zmax for c in carte.values())
dit(HAUT - haut >= 1, f'pièce la plus haute à {HAUT - haut:.1f} mm du toit')
for n, p in pieces.items(): dit(len(p.solids().vals()) == 1 and p.val().isValid(), f'{n} : un seul volume, valide')
# appuis : bien sous la carte et bien au-dessus, sans piece a cote
for x0, x1, y0, y1 in b.APPUIS:
    z = pave(max(x0, 0) + .1, x1 - .1, max(y0, -LY) + .1, min(y1, 0) - .1, -.1, 0)
    dit(abs(commun(fond, z) / z.val().Volume() - 1) < .01 and commun(couvercle, z.translate((0, 0, EP + b.JEU_Z + .1))) > .99 * z.val().Volume(), f'appui en ({(x0 + x1) / 2:.0f} ; {(y0 + y1) / 2:.0f}) : carte portée et bloquée')
for s, t in (((0, .5, 0), 'haut'), ((0, -.5, 0), 'bas'), ((.5, 0, 0), 'droite'), ((-.5, 0, 0), 'gauche')):
    dit(commun(fond, cq.Workplane(plaque).translate(s)) > .1, f'butée : la carte ne peut pas glisser vers : {t}')

# --- 2. Ouvertures
dit(commun(fond, cable) + commun(couvercle, cable) == 0 and min(ecart(p, cable) for p in boite.values()) >= .2, f'USB : le corps du câble (12,35 x 6,5) passe, jeu {min(ecart(p, cable) for p in boite.values()):.2f} mm')
x, y = P['SW2']
sous = couvercle.intersect(cyl(x, y, 1, EP, HAUT)).solids().vals()
jeu = min((s.BoundingBox().zmin for s in sous), default=99) - EP - b.BOUTON_H
dit(.2 <= jeu <= .6, f'BOOT : poussoir au-dessus du bouton, à {jeu:.1f} mm')
bord = couvercle.intersect(pave(x - 3.4, x + 3.4, y - 3.4, y + 18, HAUT + .7, HAUT + 2)).solids().vals()
dit(len(bord) == 1 and abs(bord[0].BoundingBox().xlen - b.LANGUETTE[0]) < .01, 'BOOT : languette libre sur trois côtés')
x, y = P['SW1']
dit(commun(couvercle, cyl(x, y, 2, EP + 1.5, 50)) == 0, 'RESET : un trombone de 2 mm atteint le bouton')
w = couvercle.intersect(cyl(*P['D2'], 3, EP + 1, 50)).val().BoundingBox().zlen
dit(abs(w - b.FENETRE) < .05, f'LED : paroi de {w:.1f} mm au-dessus')
for n, s, paroi in b.COTES:
    dit(all(commun(p, b.bords(x + .2, x + 1.4, paroi, -2, 5, -3.8, .8, s)) == 0 for p in boite.values() for x in b.FENTES), f'aération ouverte, {("côté USB", "côté boutons")[n]}')
# fixation murale : vis de 4 mm, tete de 8 x 3,2 mm, depuis l'entree jusqu'au fond de la fente
for x, y in b.MURALES:
    vis = [cyl(x, y - d, 8, b.Z_SOL + .05, b.Z_SOL + 3.25).union(cyl(x, y - d, 4, b.Z_SOL - 8, b.Z_SOL + .1)) for d in (0, 2, 4, 6, 8)]
    dit(all(commun(fond, v) < .01 for v in vis), f'vis murale en x = {x:.0f} : entre et coulisse')
    dit(commun(fond, cyl(x, y - 8, 8, b.Z_SOL - 1.5, b.Z_SOL - .5)) > 24, f'vis murale en x = {x:.0f} : la tête retient le boîtier')
    t = pave(x - 4, x + 4, y - 12, y + 4, b.Z_SOL + 3.5, b.Z_SOL + 4.2)
    dit(abs(commun(fond, t) / t.val().Volume() - 1) < .01 and ecart(fond.intersect(pave(x - 6, x + 6, y - 14, y + 6, -50, 50)), carte['carte et pièces KiCad']) >= .5, f'vis murale en x = {x:.0f} : une cloison la sépare de la carte')
    dit(x - 4.5 > 43 and x + 4.5 < 89, f'vis murale en x = {x:.0f} : métal à {x - 4 - 38:.0f} mm de la zone 433 MHz et {93.4 - x - 4:.0f} mm de la zone Thread')

# --- 3. Zones radio
cuivre = pave(2, 38, -49, -1, EP, EP + .035)
gauche = pave(-2.6, 1.6, -48.1, -1.9, -40, 40)
for n, p in boite.items():
    d = ecart(p.cut(gauche), cuivre)
    dit(d >= 5, f'{n} à {d:.1f} mm du cuivre de l’antenne 433 MHz (hors appuis du bord gauche)')
d = min(ecart(p, cuivre) for p in boite.values())
dit(d >= .3, f'appuis du bord gauche à {d:.1f} mm du cuivre (exception voulue : la carte doit y être tenue)')
thread = pave(ux + 6.75, ux + 12.75, uy - 9, uy + 9, EP + .8, EP + .9)
d = min(ecart(p, thread) for p in boite.values())
dit(d >= 5, f'plastique à {d:.1f} mm de l’antenne Thread')

# --- 4. Gabarit : la carte s'y pose
dit(all(commun(gabarit, c) < .01 for c in carte.values()) and commun(gabarit, cable) == 0, 'gabarit : la carte et le câble s’y posent sans collision')
dit(all(commun(gabarit, cyl(x, y, 2.3, 0, 1)) > 4 for x, y in b.TROUS), 'gabarit : un pion dans chaque trou')

# --- 5. Impression
def lit_stl(f):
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


for n, piece in pieces.items():
    s = piece.val().BoundingBox()
    tri = [[tuple(round(c, 4) for c in p) for p in t] for t in lit_stl(b.ICI/f'{n}.stl')]
    aretes = {}
    for t in tri:
        for i in range(3): aretes[t[i], t[i - 2]] = aretes.get((t[i], t[i - 2]), 0) + 1
    dit(all(aretes.get((v, u), 0) == k for (u, v), k in aretes.items()), f'{n}.stl : maillage fermé')
    vol = sum(p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0]) + p[2] * (q[0] * r[1] - q[1] * r[0]) for p, q, r in tri) / 6
    dit(abs(vol / piece.val().Volume() - 1) < .003, f'{n}.stl : à jour avec boitier.py')
    # sans support : ni face penchee a plus de 45 degres vers le bas, ni pont de plus de 20 mm, ni avancee de plus de 2 mm dans le vide
    pire, pont, vide = surplombs(b.a_imprimer(n, piece).val())
    dit(pire <= 46 and pont <= 20 and vide <= 2, f'{n} : sans support, pente de {pire:.0f}° au plus, pont de {pont:.0f} mm au plus, avancée dans le vide de {vide:.1f} mm au plus')
if len(sys.argv) > 1:                              # volumes en place, pour rendus.py
    d = pathlib.Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    autres = [s for s in solides if s is not plaque]
    tout = pieces | {'pcb': cq.Workplane(plaque), 'composants': cq.Workplane(cq.Compound.makeCompound(autres)), 'cable': cable} | {n: carte[n] for n in ('U1', 'J1', 'SW1', 'SW2', 'Y1')}
    for n, p in tout.items(): cq.exporters.export(p, str(d/f'{n}.stl'), tolerance=.02, angularTolerance=.2)
print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
sys.exit(bool(echecs))
