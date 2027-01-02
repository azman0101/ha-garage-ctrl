#!/usr/bin/env python3
"""Ouverture du couvercle dans le film : mouvement, et controle des collisions a chaque image. Simulation, rien n'est mesure.

    pip install cadquery==2.8.0 && python3 hardware/archive-batterie/boitier/ouverture.py
"""
import os
import sys

ANGLE = 10                                       # degres, cote souleve
PIVOT = (-9 if os.environ.get('FORME') == 'galet' else -7, 0, 9.6)   # arete exterieure haute de la paroi, du cote encore clipse


def doux(t, a, b):
    """0 avant a, 1 apres b, sans a-coup."""
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def ouverture(t):
    """(angle en degres, levee en mm) : le cote droit monte, puis le couvercle se redresse en partant vers le haut."""
    return ANGLE * doux(t, 16.8, 17.4) - (ANGLE - 2.5) * doux(t, 18.2, 18.9), 45 * doux(t, 18, 19.5)


if __name__ == '__main__':
    import cadquery as cq

    import boitier as b
    from boitier import EP, HAUT, P, cyl, pave

    def commun(a, c): return sum(s.Volume() for s in a.intersect(c).solids().vals())
    couvercle = b.couvercle()
    B, LY = b.BATTERIE, b.LY
    pieces = {'fond': b.fond(), 'plateau': b.plateau(), 'carte et composants': cq.Workplane(cq.Compound.makeCompound(cq.importers.importStep(str(b.ICI/'carte.step')).solids().vals())),
              'module U1': pave(80.05, 100.05, -32.65, -14.65, EP, EP + 3.2), 'USB J1': pave(b.J1X - 4.47, b.J1X + 4.47, P['J1'][1] - 3.68, P['J1'][1] + 3.68, EP, EP + 3.26),
              'quartz Y1': pave(P['Y1'][0] - 2.35, P['Y1'][0] + 2.35, P['Y1'][1] - 6.5, P['Y1'][1] + 6.5, EP, EP + 4.5),
              'fiche de J2': pave(b.J2X - 3, b.J2X + 3, -LY - 7.5, -48.9, EP + .2, EP + 4.8),
              'batterie': pave(b.X_BAT - B['largeur'] / 2, b.X_BAT + B['largeur'] / 2, -LY / 2 - B['longueur'] / 2, -LY / 2 + B['longueur'] / 2, b.Z_SOL, b.Z_SOL + B['epaisseur'])} | \
        {f'bouton {n}': pave(P[n][0] - 2.55, P[n][0] + 2.55, P[n][1] - 2.55, P[n][1] + 2.55, EP, EP + 1.5) for n in ('SW1', 'SW2')} | \
        {f'vis {i}': cyl(x, y, 5, EP, EP + 2) for i, (x, y) in enumerate(b.TROUS, 1)}
    # les bourrelets de fermeture frottent contre la paroi en sortant : c'est le clic, pas une collision
    bourrelets = [pave(x0 - 1, x1 + 1, y0, y1, HAUT - 3.7, HAUT - 1.9) for c, y0, y1 in ((b.CROCHETS, b.MARGE - .3, b.MARGE + 1), (b.CROCHETS_BAS, -LY - b.MARGE - 1, -LY - b.MARGE + .3)) for x0, x1 in c]
    lisse = couvercle
    for p in bourrelets: lisse = lisse.cut(p)
    pire, bas, frotte, fautes = 0, 99, 0, {}
    images = [k / 10 for k in range(168, 200)]
    for t in images:
        angle, haut = ouverture(t)
        place = lambda m: m.rotate(PIVOT, (PIVOT[0], 1, PIVOT[2]), -angle).translate((0, 0, haut))
        m = place(lisse)
        for n, p in pieces.items():
            v = commun(m, p)
            pire = max(pire, v)
            if v > .01: fautes.setdefault(n, (t, round(v, 2)))
        frotte = max(frotte, commun(place(couvercle), pieces['fond']))
        if angle == ANGLE and not haut: libre = commun(place(couvercle), pieces['fond'])
        bas = min(bas, place(couvercle.intersect(pave(-50, 200, -99, 50, HAUT, 50))).val().BoundingBox().zmin)
    tests = [(not fautes, f'{len(images)} images, {len(pieces)} pièces : aucune matière commune' if not fautes else f'contact (instant, mm3) : {fautes}'),
             (bas >= HAUT - 1e-6, f'le dessus du couvercle ne descend jamais sous le haut de la paroi (z = {bas:.2f}, paroi à {HAUT})'),
             (libre < .01, f'à {ANGLE}°, tous les bourrelets sont sortis de la paroi (au passage : {frotte:.1f} mm3 de serrage)')]
    for ok, texte in tests: print('ok   ' if ok else 'ECHEC', texte)
    print('TOUT EST BON' if all(ok for ok, _ in tests) else 'ECHEC')
    sys.exit(not all(ok for ok, _ in tests))
