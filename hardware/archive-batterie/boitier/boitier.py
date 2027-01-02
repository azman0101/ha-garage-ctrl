#!/usr/bin/env python3
"""Boitier de la passerelle : fond, plateau, couvercle, et gabarit d'essai. Ecrit les STL et boitier.step.

    pip install cadquery==2.8.0 && python3 hardware/archive-batterie/boitier/boitier.py

Repere en mm : x vers la droite, y vers le haut (y = -y de KiCad), z = 0 sous la carte.
Les positions des trous, boutons, LED et connecteurs sont lues dans le fichier KiCad.
"""
import itertools
import pathlib
import os
import re

import cadquery as cq

ICI = pathlib.Path(__file__).resolve().parent
CARTE = ICI.parent/'garage-gateway.kicad_pcb'

# ---- A REGLER : la batterie n'est pas choisie. Hypothese : LiPo 1S protegee ~1000 mAh, circuit et bords soudes compris.
BATTERIE = dict(largeur=35, longueur=53, epaisseur=6.5)
JEU_BATTERIE = 1.0             # de chaque cote
JEU_GONFLEMENT = 1.5           # au-dessus : une LiPo gonfle en vieillissant
GUIDE = os.environ.get('GUIDE') == '1'      # couvercle fonce : tiges translucides au-dessus des LED (voir lumiere.py)
TROU_FIL = 0                   # variante antenne filaire : diametre du trou au-dessus de J3, par exemple 2.5

# ---- Choix du dessin
LX, LY, EP = 100, 50, 1.6      # carte
MARGE = 5                      # carte -> paroi : eloigne aussi le plastique du cuivre des antennes
FORME = os.environ.get('FORME') or 'actuel'   # l'exterieur seul change
if FORME not in ('actuel', 'galet', 'bloc', 'technique'): raise SystemExit(f'FORME={FORME} inconnue : actuel, galet, bloc ou technique')
MUR, SOL, TOIT = 2, 2, 3 if FORME == 'galet' else 2
SORTIE = ICI if FORME == 'actuel' else ICI/FORME
HAUT = EP + 8                  # face interieure du couvercle
POTEAU, PLATEAU = 4.5, 2       # sous la carte : place pour les pattes de J1 et J2 ; vis M2.5 x 8 au ras
JEU = .4                       # entre pieces imprimees
FENETRE = .6                   # paroi restante au-dessus des LED, couvercle clair
LANGUETTE = (6, 19, .8)        # BOOT : largeur, longueur, fente
LED_H = .8                     # hauteur d'une LED 0805
VIS = 2.8                      # passage M2.5
ECROU, ECROU_H = 5.5, 2.1      # ecrou M2.5 nylon : 5 sur plats, avec jeu
COLLERETTE = (9, 1.5)          # pied des poteaux : diametre, hauteur. Le logement d'ecrou traverse le plateau : sans elle, le poteau ne tient plus
USB = (13, 7)                  # ouverture : laisse passer le corps du cable
POCHE = (54, 71, 10.5)          # devant J2 : x debut, x fin, profondeur en plus de MARGE (15 mm libres en tout)
Z_PLATEAU = -POTEAU - PLATEAU
Z_SOL = Z_PLATEAU - JEU_GONFLEMENT - BATTERIE['epaisseur']
X_BAT = 67.5                   # centre de la batterie, entre x = 45 et x = 90
CLOISON = 1.6
HORS_ANTENNE = 43              # le plateau reste a 5 mm du cuivre de l'antenne 433 MHz, sauf autour de la vis H1


def positions():
    """{reference: (x, y)} lu dans la carte KiCad."""
    t = CARTE.read_text()
    p = {}
    for bloc in re.split(r'\n\t\(footprint ', t)[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', bloc)
        at = re.search(r'\n\t\t\(at ([\d.-]+) ([\d.-]+)', bloc)
        p[ref[1]] = (float(at[1]), -float(at[2]))
    return p


P = positions()
TROUS = [P[f'H{i}'] for i in range(1, 5)]
J1X, J2X = P['J1'][0], P['J2'][0] + 1      # J2 : origine sur la broche 1, corps centre 1 mm plus loin
USB_Z = EP + 1.63                          # axe du connecteur : 3,26 mm de haut


def pave(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def contour(retrait, z0, z1, poche=True):
    """Volume interieur, reduit de `retrait` (negatif : agrandi)."""
    m = MARGE - retrait
    v = pave(-m, LX + m, -LY - m, m, z0, z1).edges('|Z').fillet(max(3 - retrait, 1))
    if poche:
        v = v.union(pave(POCHE[0] + retrait, POCHE[1] - retrait, -LY - m - POCHE[2], -LY, z0, z1).edges('|Z and <Y').fillet(max(2 - retrait, .8)))
    return v


def devant(z0, z1):
    """Formes modernes : vide entre la paroi cote USB et la facade, qui cache la bosse de J2."""
    dedans = pave(X_EXT[0] + 2, X_EXT[1] - 2, Y_EXT[0] + 2, Y_EXT[1], z0, z1).edges('|Z and <Y').fillet(max(R_AVANT - 2, 1))
    y1 = -LY - MARGE - MUR
    return dedans.intersect(pave(-50, POCHE[0] - MUR, -99, y1, z0, z1).union(pave(J1X + NICHE / 2 + 1.6, 150, -99, y1, z0, z1)))


X_EXT = {'galet': (-MARGE - 4, LX + MARGE + 4)}.get(FORME, (-MARGE - MUR, LX + MARGE + MUR))      # bords exterieurs gauche et droit
Y_EXT = (-LY - MARGE - MUR - POCHE[2], MARGE + MUR)
R_AVANT, R_ARRIERE = {'galet': (18, 8)}.get(FORME, (3, 3))
NICHE = 19                     # formes modernes : largeur du renfoncement devant l'USB
PATINS = [(x, y) for x in (X_EXT[0] + 13, X_EXT[1] - 13) for y in (Y_EXT[0] + (13 if FORME != 'technique' else 19.5), Y_EXT[1] - 11)]   # patins adhesifs de 10 mm


def enveloppe(z0, z1, bas=0, haut=0):
    """Exterieur plein. `bas` et `haut` : hauteur du bord adouci, en trois pans, le plus couche a 45 degres."""
    if FORME in ('actuel', 'technique'):
        v = contour(-MUR, z0, z1)
        if bas: v = v.faces('<Z').edges().chamfer(bas)
        if haut: v = v.faces('>Z').edges().chamfer(haut)
        return v
    v = pave(*X_EXT, *Y_EXT, z0, z1)
    if R_AVANT: v = v.edges('|Z and <Y').fillet(R_AVANT).edges('|Z and >Y').fillet(R_ARRIERE)
    for h, face in ((bas, '<Z'), (haut, '>Z')):
        if h and FORME == 'galet':                                               # 45 degres sur une moitie, puis plus raide
            # chamfer() ne garantit pas de quel cote va chaque longueur : garder l'ordre qui donne les bonnes pentes
            for d1, d2 in itertools.product(((h, h * .62), (h * .62, h)), ((h * .18, h * .56), (h * .56, h * .18))):
                w = v.faces(face).edges().chamfer(*d1).faces(face).edges().chamfer(*d2)
                if max(n for n in (abs(f.normalAt().z) for f in w.val().Faces()) if n < .999) < .72: break
            else: raise RuntimeError('biseau du galet : aucune pente de 45 degres')
            v = w
        elif h: v = v.faces(face).edges().chamfer(h)
    return v


def logement():
    """Volume reserve a la batterie, jeu compris."""
    l, h = BATTERIE['largeur'] / 2 + JEU_BATTERIE, BATTERIE['longueur'] / 2 + JEU_BATTERIE
    return pave(X_BAT - l, X_BAT + l, -LY / 2 - h, -LY / 2 + h, Z_SOL, Z_PLATEAU)


APPUIS_GAUCHE = [(-6, -2), (-48, -44)]     # y des deux appuis simples, hors du cuivre de l'antenne (x > 2)
CROCHETS = [(20, 40), (76, 92)]            # x des bourrelets de fermeture, sur les deux grands cotes
CROCHETS_BAS = [(20, 40)]                  # cote USB : le second generait l'ouverture
JAMBES = [(47, 1), (92, 1), (47, -1), (92, -1)]


def fond():
    f = enveloppe(Z_SOL - SOL, HAUT, bas={'actuel': 0, 'galet': 1.6}.get(FORME, .8))
    if FORME in ('galet', 'bloc'):
        f = f.cut(devant(Z_SOL, HAUT + 1)).cut(pave(J1X - NICHE / 2, J1X + NICHE / 2, Y_EXT[0] - 1, -LY - MARGE - MUR, USB_Z - 5, USB_Z + 5)
                                                 .edges('|Y and <Z').fillet(3).edges('|Y and >Z').chamfer(1.5))   # coins du haut a 45 degres, pont de 16 mm
    if FORME == 'bloc': f = f.cut(enveloppe(HAUT - 1, HAUT + 1).cut(pave(X_EXT[0] + .8, X_EXT[1] - .8, Y_EXT[0] + .8, Y_EXT[1] - .8, -50, 50)))      # joint creux
    if FORME == 'technique': f = f.union(nervures())
    f = f.cut(contour(0, Z_SOL, HAUT + 1))
    if FORME != 'actuel':
        for x, y in PATINS: f = f.cut(cyl(x, y, 10.4, Z_SOL - SOL - 1, Z_SOL - SOL + .8))
    # cloisons autour de la batterie, qui portent aussi le plateau
    b = logement().val().BoundingBox()
    for x in (b.xmin - CLOISON, b.xmax):
        f = f.union(pave(x, x + CLOISON, -LY + 4, -4, Z_SOL, Z_PLATEAU))
    for x0, x1 in ((b.xmin - CLOISON, b.xmin + 4), (b.xmax - 4, b.xmax + CLOISON)):   # butees : les fils passent au milieu
        f = f.union(pave(x0, x1, b.ymax, b.ymax + CLOISON, Z_SOL, Z_PLATEAU))
        f = f.union(pave(x0, x1, b.ymin - CLOISON, b.ymin, Z_SOL, Z_PLATEAU))
    for y0, y1 in ((-8, -2), (-48, -42)):                                            # sous les vis de droite
        f = f.union(pave(95, 101, y0, y1, Z_SOL, Z_PLATEAU))
    # appui simple au bord gauche, avec butee
    for y0, y1 in APPUIS_GAUCHE:
        f = f.union(pave(-2.5, 1.5, y0, y1, Z_SOL, 0)).union(pave(-2.5, -.5, y0, y1, 0, EP))
    # ouverture USB, chanfreinee vers l'exterieur
    y = -LY - MARGE - MUR
    f = f.cut(pave(J1X - USB[0] / 2, J1X + USB[0] / 2, y - 1, y + MUR + 1, USB_Z - USB[1] / 2, USB_Z + USB[1] / 2))
    # gorges des bourrelets et encoches d'ouverture
    for cotes, y0, y1 in ((CROCHETS, MARGE - .1, MARGE + .6), (CROCHETS_BAS, -LY - MARGE - .6, -LY - MARGE + .1)):
        for x0, x1 in cotes: f = f.cut(pave(x0 - .5, x1 + .5, y0, y1, HAUT - 3.6, HAUT - 2))
    for x in (X_EXT[0] - 1, X_EXT[1] - 1.6):                         # 1,6 mm de prise pour une lame
        f = f.cut(pave(x, x + 2.6, -LY / 2 - 6, -LY / 2 + 6, HAUT - 1.2, HAUT + 1))
    return f


def nervures():
    """Forme technique : lames verticales de 0,8 mm sur les grands cotes."""
    v = None
    for x in range(-2, 103, 5):
        for y0, y1 in ((MARGE + MUR - .1, MARGE + MUR + .8), (-LY - MARGE - MUR - .8, -LY - MARGE - MUR + .1)):
            if y0 < 0 and x > POCHE[0] - 6: continue                            # ni sur la bosse, ni pres de l'USB
            p = pave(x, x + 2, y0, y1, Z_SOL + 1, HAUT - 2)
            v = p if v is None else v.union(p)
    return v


def rainures():
    """Forme technique : rainures de 0,6 mm sur le dessus, hors des boutons et des LED."""
    v = None
    for i in range(8):
        p = pave(-1 + i * 5, 1 + i * 5, -LY + 2, 0, HAUT + TOIT - .6, 50)
        v = p if v is None else v.union(p)
    return v


def plateau():
    """Porte la carte et l'isole de la batterie."""
    p = contour(JEU, Z_PLATEAU, -POTEAU, poche=False).intersect(pave(HORS_ANTENNE, LX + MARGE, -LY - MARGE, MARGE, -50, 50)
                                                                    .union(pave(38, HORS_ANTENNE, TROUS[0][1] - 4.5, MARGE, -50, 50)))
    p = p.cut(pave(91.5, LX + MARGE + 1, -41, -9, -50, 50))                           # sous l'antenne Thread
    p = p.cut(pave(POCHE[0] + 1, POCHE[1] - 1, -LY - MARGE - 1, -LY - .5, -50, 50))   # passage des fils
    for x, y in TROUS:
        p = p.union(cyl(x, y, 6, -POTEAU, 0))
        p = p.union(cyl(x, y, COLLERETTE[0], Z_PLATEAU, -POTEAU + COLLERETTE[1]).intersect(pave(40.1, 150, -99, 50, -50, 50)))      # rognee pres de H1 : a 5 mm du cuivre de l'antenne
    for x, y in TROUS:
        p = p.cut(cyl(x, y, VIS, -50, 1))
        p = p.cut(cq.Workplane('XY', origin=(x, y, Z_PLATEAU)).polygon(6, ECROU / .8660254).extrude(ECROU_H))
    return p


def couvercle():
    c = enveloppe(HAUT, HAUT + TOIT, haut={'actuel': 0, 'galet': 2.8, 'technique': 1}.get(FORME, .8))
    if FORME == 'technique': c = c.cut(rainures())
    levre = contour(.2, HAUT - 4, HAUT).cut(contour(1.4, HAUT - 5, HAUT))
    levre = levre.cut(pave(POCHE[1] - 1, J1X + 9, -LY - MARGE - 1, -LY - MARGE + 2, HAUT - 5, HAUT))   # devant l'USB
    levre = levre.cut(pave(POCHE[0] - 1, POCHE[1] + 1, -LY - MARGE - POCHE[2] - 1, -LY - MARGE + 2, HAUT - 5, HAUT))   # au-dessus de la fiche de J2
    levre = levre.cut(pave(LX + 1, LX + MARGE + 1, -38, -9, HAUT - 5, HAUT))                      # a cote de l'antenne Thread
    c = c.union(levre)
    for cotes, y, s in ((CROCHETS, MARGE - .2, 1), (CROCHETS_BAS, -LY - MARGE + .2, -1)):         # bourrelets
        for x0, x1 in cotes:
            c = c.union(cq.Workplane('YZ', origin=(x0, 0, 0)).moveTo(y - s * .4, HAUT - 3.4).lineTo(y, HAUT - 3.4)
                        .lineTo(y + s * .55, HAUT - 2.8).lineTo(y, HAUT - 2.2).lineTo(y - s * .4, HAUT - 2.2).close().extrude(x1 - x0))
    # jambes : gardent le plateau en place, entre la carte et la paroi
    for x, s in JAMBES:
        y0, y1 = (1, MARGE - .4) if s > 0 else (-LY - MARGE + .4, -LY - 1)
        c = c.union(pave(x - 2, x + 2, y0, y1, -POTEAU + .3, HAUT))
    # butees au-dessus du bord gauche de la carte
    for y0, y1 in APPUIS_GAUCHE:
        c = c.union(pave(-2.5, 1.5, y0, y1, EP + .3, HAUT))
    # BOOT : languette souple, articulee vers l'interieur, avec poussoir
    x, y = P['SW2']
    l, L, f = LANGUETTE
    c = c.cut(pave(x - l / 2 - f, x + l / 2 + f, y - L, y + 3 + f, HAUT - 1, HAUT + TOIT + 1)
              .cut(pave(x - l / 2, x + l / 2, y - L - 1, y + 3, HAUT - 2, HAUT + TOIT + 2)))
    c = c.cut(pave(x - l / 2, x + l / 2, y - L, y - 2, HAUT - .01, HAUT + TOIT - 1.4))            # languette amincie a 1,4 mm
    c = c.union(cyl(x, y, 3, EP + 1.5 + .4, HAUT + TOIT - 1.39))
    # RESET : petit trou guide
    x, y = P['SW1']
    c = c.union(cyl(x, y, 5, EP + 1.5 + 1.5, HAUT)).cut(cyl(x, y, 2.2, 0, HAUT + TOIT + 1))
    # LED : paroi amincie, ou guide de lumiere
    for r in ('D1', 'D2'):
        if GUIDE:                                                                # tige enfoncee par dessus, arretee par sa tete
            c = c.union(cyl(*P[r], 7.6, HAUT - 3, HAUT)).cut(cyl(*P[r], 5, 0, 50)).cut(cyl(*P[r], 7, HAUT + TOIT - 1, 50))
        else:
            c = c.cut(cyl(*P[r], 5, HAUT - .01, HAUT + TOIT - FENETRE))
    # aeration au-dessus de U2
    x, y = P['U2']
    for i in range(-2, 3):
        c = c.cut(pave(x + i * 3.2 - .8, x + i * 3.2 + .8, y - 5, y + 5, HAUT - 1, HAUT + TOIT + 1))
    if TROU_FIL:
        c = c.cut(cyl(*P['J3'], TROU_FIL, HAUT - 1, HAUT + TOIT + 1))
    return c


def guide(r):
    """Tige en PETG naturel, a 0,8 mm de la LED. A imprimer seulement si GUIDE."""
    return cyl(*P[r], 4.85, EP + LED_H + .8, HAUT + TOIT).union(cyl(*P[r], 6.8, HAUT + TOIT - 1, HAUT + TOIT))


def gabarit():
    """Plaque a imprimer d'abord : quatre trous et l'ouverture USB, pour controler la carte reelle."""
    g = pave(35, LX, -LY - MARGE - MUR, 0, -2, 0)
    for x, y in TROUS: g = g.cut(cyl(x, y, VIS, -5, 5))
    g = g.cut(pave(76, 90, -49.5, -40, -5, 5)).cut(pave(58, 65, -47, -39, -5, 5))                 # pattes de J1 et J2
    for i, e in enumerate((.4, .6, .8, 1.)):                                                     # essai des LED : tenir chaque fenetre a 9 mm d'une LED
        g = g.cut(cyl(70, -8 - 8 * i, 5, -2 + e, 1))
    x0, x1, y = J1X - 10, J1X + 10, -LY - MARGE - MUR
    mur = pave(x0, x1, y, y + MUR, -2, HAUT)
    return g.union(mur).cut(pave(J1X - USB[0] / 2, J1X + USB[0] / 2, y - 1, y + MUR + 1, USB_Z - USB[1] / 2, USB_Z + USB[1] / 2))


PIECES = dict(fond=fond, plateau=plateau, couvercle=couvercle, gabarit=gabarit, guide=lambda: guide('D2'))
A_PART = ('gabarit', 'guide')

if __name__ == '__main__':
    SORTIE.mkdir(exist_ok=True)
    a = cq.Assembly(name='boitier')
    for nom, f in PIECES.items():
        p = f()
        if nom in ('couvercle', 'guide'): posee = p.rotate((0, 0, 0), (1, 0, 0), 180)   # face exterieure sur le plateau de l'imprimante
        else: posee = p
        z = posee.val().BoundingBox().zmin
        cq.exporters.export(posee.translate((0, 0, -z)), str(SORTIE/f'{nom}.stl'), tolerance=.02, angularTolerance=.2)
        if nom not in A_PART: a.add(p, name=nom)
        b = p.val().BoundingBox()
        print(f'{nom:10} {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, {p.val().Volume() / 1000:.1f} cm3')
    a.export(str(SORTIE/'boitier.step'))
    t = (SORTIE/'boitier.step').read_text()                                      # date fixe : pas de difference sans raison
    (SORTIE/'boitier.step').write_text(re.sub(r"(FILE_NAME\('[^']*',)'[^']*'", r"\1'2026-12-31T00:00:00'", t, count=1))
