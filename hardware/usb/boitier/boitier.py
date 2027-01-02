#!/usr/bin/env python3
"""Boitier de la carte USB (Rev D) : fond, couvercle et gabarit d'essai. Ecrit les STL et boitier.step.

    pip install cadquery==2.8.0 && python3 hardware/usb/boitier/boitier.py

Repere en mm : x vers la droite, y vers le haut (y = -y de KiCad), z = 0 sous la carte.
Les positions de la prise, des boutons et de la LED sont lues dans le fichier KiCad.
"""
import pathlib
import re

import cadquery as cq

ICI = pathlib.Path(__file__).resolve().parent
CARTE = ICI.parent/'garage-gateway-usb.kicad_pcb'

# ---- Reglages
TROU_FIL = 0                   # antenne filaire : diametre du trou au-dessus de J3, par exemple 2.5
TETE_VIS, CORPS_VIS = 8.5, 4.2  # fixation murale : passages de la tete et du corps
ENTRAXE = 30                   # entre les deux vis murales

# ---- Dessin
LX, LY, EP = 100, 50, 1.6      # carte
MARGE = 5.5                    # carte -> paroi : eloigne aussi le plastique du cuivre des antennes
MUR, SOL, TOIT = 2, 2, 2
DESSOUS = 5                    # sous la carte : pattes de J1 et tetes des vis murales
HAUT = EP + 6                  # face interieure du couvercle : Y1 fait 4,5 mm de haut
Z_SOL = -DESSOUS
JEU = .3                       # autour de la carte
JEU_Z = .2                     # entre la carte et le couvercle qui la bloque
FENETRE = .6                   # paroi restante au-dessus de la LED, couvercle clair
LANGUETTE = (5.6, 19, .7)       # BOOT : largeur, longueur, fente
LED_H, BOUTON_H = .8, 1.5
SERRAGE = .25                  # recouvrement des crochets, a faire ceder en fermant
LEVRE, BOURRELET = 4, 10        # sous le couvercle : bord qui centre, et hauteur des bourrelets au bout des pattes
PATTE = 1.2                    # epaisseur des pattes : longues et fines, elles plient sans casser
USB = (13, 7)                  # ouverture : laisse passer le corps du cable
USB_Z = EP + 1.63              # axe du connecteur : 3,26 mm de haut
RAYON = 8                      # plus grand, l'angle de la levre s'approche a moins de 5 mm de l'antenne 433 MHz


def positions():
    """{reference: (x, y)} lu dans la carte KiCad."""
    p = {}
    for bloc in re.split(r'\n\t\(footprint ', CARTE.read_text())[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', bloc)
        at = re.search(r'\n\t\t\(at ([\d.-]+) ([\d.-]+)', bloc)
        p[ref[1]] = (float(at[1]), -float(at[2]))
    return p


P = positions()
TROUS = [P[f'H{i}'] for i in range(1, 5)]
J1X = P['J1'][0]

# Appuis de la carte : (x0, x1, y0, y1), hors des zones d'antenne. Le fond porte, le couvercle bloque au-dessus
APPUIS = [(-2.5, 1.5, -6, -2), (-2.5, 1.5, -48, -44),                     # bord gauche, hors du cuivre de l'antenne (x > 2)
          (43, 47, -5, 0), (43, 47, -50, -45), (94, 99, -6, -1), (94, 99, -49, -44)]
# Butees contre les bords de la carte : elles reprennent l'effort sur la prise USB
BUTEES = [(43, 47), (94, 99)], [(43, 47), (79.5, 84), (94, 99)]  # x, cote USB puis cote boutons
CROCHETS = [(14, 32), (59, 71)], [(14, 32), (66, 78)]                      # pattes de fermeture, cote USB puis cote boutons
FENTES = [48 + 2.8 * i for i in range(4)]                                 # aeration, sur les deux grands cotes
MURALES = [(65 - ENTRAXE / 2, -25), (65 + ENTRAXE / 2, -25)]              # vis en metal : loin des deux antennes


def pave(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def contour(retrait, z0, z1):
    """Volume interieur, reduit de `retrait` (negatif : agrandi)."""
    m = MARGE - retrait
    return pave(-m, LX + m, -LY - m, m, z0, z1).edges('|Z').fillet(RAYON - MUR - retrait)


def bords(x0, x1, y, e0, e1, z0, z1, dehors):
    """Pave le long d'un grand cote : de y + e0 a y + e1, comptes vers l'exterieur."""
    a, c = sorted((y + dehors * e0, y + dehors * e1))
    return pave(x0, x1, a, c, z0, z1)


COTES = ((0, 1, MARGE), (1, -1, -LY - MARGE))                              # numero, sens de l'exterieur, y de la paroi


def trou_mural(x, y):
    """Trou de serrure : la vis entre par le rond, puis le boitier descend, cable vers le bas."""
    return cyl(x, y, TETE_VIS, Z_SOL - SOL - 1, Z_SOL + .01).union(pave(x - CORPS_VIS / 2, x + CORPS_VIS / 2, y - 8, y, Z_SOL - SOL - 1, Z_SOL + .01)).union(cyl(x, y - 8, CORPS_VIS, Z_SOL - SOL - 1, Z_SOL + .01))


def capot(x, y, e, z):
    """Loge la tete de vis, pour qu'elle ne touche jamais la carte."""
    r = TETE_VIS / 2 + .2 + e
    return pave(x - r, x + r, y - 8 - r, y + r, Z_SOL, z)


def fond():
    f = contour(-MUR, Z_SOL - SOL, HAUT).faces('<Z').edges().chamfer(.8).cut(contour(0, Z_SOL, HAUT + 1))
    f = f.cut(contour(-.6, HAUT - .8, HAUT).faces('<Z').edges().chamfer(.79))        # place de la racine de la levre
    dedans = contour(-.1, Z_SOL - .1, HAUT)
    for x0, x1, y0, y1 in APPUIS: f = f.union(pave(x0, x1, y0, y1, Z_SOL - .1, 0))
    for n, s, paroi in COTES:
        y = 0 if s > 0 else -LY
        for x0, x1 in BUTEES[n]:
            f = f.union(bords(x0, x1, y, -1.5, MARGE + .1, Z_SOL - .1, 0, s)).union(bords(x0, x1, y, JEU, MARGE + .1, Z_SOL - .1, EP, s))
        for x0, x1 in CROCHETS[n]: f = f.cut(bords(x0 - .5, x1 + .5, paroi, -.1, .6, HAUT - BOURRELET - .8, HAUT - BOURRELET + .8, s))
        for x in FENTES: f = f.cut(bords(x, x + 1.6, paroi, -.1, MUR + 1, -4.2, 1, s))
    for x0, x1, y0, y1 in APPUIS[:2]: f = f.union(pave(-2.5, -JEU, y0, y1, Z_SOL - .1, EP))
    for _, _, y0, y1 in APPUIS[4:]: f = f.union(pave(LX + JEU, LX + MARGE + .1, y0, y1, Z_SOL - .1, EP).intersect(dedans))
    # prise USB : encoche ouverte vers le haut, fermee par le couvercle
    f = f.cut(pave(J1X - USB[0] / 2, J1X + USB[0] / 2, MARGE - 1, MARGE + MUR + 1, USB_Z - USB[1] / 2, HAUT + 1))
    for x, y in MURALES: f = f.union(capot(x, y, 1.2, Z_SOL + 4.3)).cut(capot(x, y, 0, Z_SOL + 3.4)).cut(trou_mural(x, y))
    for x in (-MARGE - MUR - 1, LX + MARGE + MUR - 1.6):                    # encoches d'ouverture : 1,6 mm de prise pour une lame
        f = f.cut(pave(x, x + 2.6, -LY / 2 - 6, -LY / 2 + 6, HAUT - 1.2, HAUT + 1))
    return f


def couvercle():
    c = contour(-MUR, HAUT, HAUT + TOIT).faces('>Z').edges().chamfer(1.2)
    # racine evasee des deux cotes : un angle vif y casserait
    levre = (contour(.2, HAUT - LEVRE, HAUT + .1).union(contour(-.4, HAUT - .6, HAUT + .1).faces('<Z').edges().chamfer(.6))
             .cut(contour(1.4, HAUT - BOURRELET, HAUT).faces('>Z').edges().chamfer(1.2)))
    levre = levre.cut(pave(J1X - 7.3, J1X + 7.3, MARGE - 3, MARGE, HAUT - BOURRELET, HAUT + .1))     # devant la prise
    levre = levre.cut(pave(LX + 1, LX + MARGE, -41, -10, HAUT - BOURRELET, HAUT + .1))               # a cote de l'antenne Thread
    for n, s, paroi in COTES:
        for x0, x1 in CROCHETS[n]:                                             # patte libre de chaque cote, reliee au couvercle par sa racine evasee
            levre = levre.cut(bords(x0 - 1.5, x1 + 1.5, paroi, -4, 0, HAUT - BOURRELET, HAUT - 1.2, s).cut(bords(x0, x1, paroi, -4, 0, HAUT - BOURRELET, HAUT, s)))
            levre = levre.union(bords(x0, x1, paroi, -.2 - PATTE, -.2, HAUT - BOURRELET - 1, HAUT - 1, s))
    c = c.union(levre)
    for n, s, paroi in COTES:
        y, h = paroi - s * .2, HAUT - BOURRELET
        for x0, x1 in CROCHETS[n]:
            c = c.union(cq.Workplane('YZ', origin=(x0, 0, 0)).moveTo(y - s * .4, h - .6).lineTo(y, h - .6)
                        .lineTo(y + s * (.2 + SERRAGE), h).lineTo(y, h + .6).lineTo(y - s * .4, h + .6).close().extrude(x1 - x0))
    for x0, x1, y0, y1 in APPUIS: c = c.union(pave(x0, x1, y0, y1, EP + JEU_Z, HAUT + .1))
    # BOOT : languette souple, articulee vers l'interieur, avec poussoir
    x, y = P['SW2']
    l, L, f = LANGUETTE
    c = c.cut(pave(x - l / 2 - f, x + l / 2 + f, y - 3 - f, y + L, HAUT - 1, HAUT + TOIT + 1)
              .cut(pave(x - l / 2, x + l / 2, y - 3, y + L + 1, HAUT - 2, HAUT + TOIT + 2)))
    c = c.cut(pave(x - l / 2, x + l / 2, y + 2, y + L, HAUT - .01, HAUT + TOIT - 1.4))       # amincie a 1,4 mm
    c = c.union(cyl(x, y, 3, EP + BOUTON_H + .4, HAUT + .1))
    # RESET : petit trou guide
    x, y = P['SW1']
    c = c.union(cyl(x, y, 5, EP + BOUTON_H + 1.5, HAUT + .1)).cut(cyl(x, y, 2.2, 0, HAUT + TOIT + 1))
    c = c.cut(cyl(*P['D2'], 4, HAUT - .01, HAUT + TOIT - FENETRE))                             # LED : paroi amincie
    if TROU_FIL: c = c.cut(cyl(*P['J3'], TROU_FIL, HAUT - 1, HAUT + TOIT + 1))
    return c


def gabarit():
    """A imprimer d'abord : quatre pions, l'ouverture USB et quatre fenetres, pour controler la carte reelle."""
    g = pave(38, LX + 2, -LY, MARGE + MUR, -4, -2)
    for x, y in TROUS: g = g.union(cyl(x, y, 6, -2.1, 0)).union(cyl(x, y, 2.3, -.1, 2.5))
    g = g.cut(pave(50, 72, -40, -12, -5, 0))
    for i, e in enumerate((.4, .6, .8, 1.)): g = g.cut(cyl(80, -12 - 8 * i, 5, -4 + e, 1))      # a tenir a 5 mm de la LED
    mur = pave(J1X - 10, J1X + 10, MARGE, MARGE + MUR, -4, HAUT)
    return g.union(mur).cut(pave(J1X - USB[0] / 2, J1X + USB[0] / 2, MARGE - 1, MARGE + MUR + 1, USB_Z - USB[1] / 2, HAUT + 1))


PIECES = dict(fond=fond, couvercle=couvercle, gabarit=gabarit)


def a_imprimer(nom, p):
    """Couvercle : face exterieure sur le plateau de l'imprimante."""
    return p.rotate((0, 0, 0), (1, 0, 0), 180) if nom == 'couvercle' else p


if __name__ == '__main__':
    a = cq.Assembly(name='boitier')
    for nom, f in PIECES.items():
        p = f()
        posee = a_imprimer(nom, p)
        cq.exporters.export(posee.translate((0, 0, -posee.val().BoundingBox().zmin)), str(ICI/f'{nom}.stl'), tolerance=.02, angularTolerance=.2)
        if nom != 'gabarit': a.add(p, name=nom)
        b = p.val().BoundingBox()
        print(f'{nom:10} {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, {p.val().Volume() / 1000:.1f} cm3')
    print(f'ferme : {LX + 2 * (MARGE + MUR)} x {LY + 2 * (MARGE + MUR)} x {HAUT + TOIT - Z_SOL + SOL:.1f} mm')
    a.export(str(ICI/'boitier.step'))
    t = (ICI/'boitier.step').read_text()                                      # date fixe : pas de difference sans raison
    (ICI/'boitier.step').write_text(re.sub(r"(FILE_NAME\('[^']*',)'[^']*'", r"\1'2027-01-02T00:00:00'", t, count=1))
