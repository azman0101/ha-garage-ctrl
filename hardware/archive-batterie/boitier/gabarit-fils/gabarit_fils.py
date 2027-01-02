#!/usr/bin/env python3
"""Gabarit d'essai a l'echelle 1:1, pour ranger les fils de la batterie. Tranche du vrai boitier, fausse carte et fausse batterie.

    pip install cadquery==2.8.0
    python3 hardware/archive-batterie/boitier/gabarit-fils/gabarit_fils.py               # ecrit les STL et gabarit-fils.step
    python3 hardware/archive-batterie/boitier/gabarit-fils/gabarit_fils.py --verifier    # controle seulement

Les formes viennent de ../boitier.py : si le boitier change, relancer ce script. Le boitier et la carte ne sont jamais modifies.
"""
import pathlib
import re
import sys

import cadquery as cq

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import boitier as b                                                              # noqa: E402
from boitier import EP, HAUT, LX, LY, MARGE, MUR, P, cyl, pave                   # noqa: E402

# ---- A REGLER
TRANCHE = (38, 101)            # x gardes. 38 : limite de la zone radio 433 MHz, aucun fil ne doit la depasser
FIL = 1.3                      # diametre exterieur d'un fil (AWG 26). A mesurer sur le cable achete
RAYON = 3 * FIL                # rayon de courbure a comparer. Hypothese : 3 fois le diametre
BATTERIE = b.BATTERIE          # cotes de la fausse batterie, par exemple dict(largeur=34.5, longueur=52.5, epaisseur=6.2)
SORTIE = -5                    # sortie des fils, depuis l'axe de la batterie. Retourner la batterie essaie l'autre cote (+5)
BROCHE = 1.1                   # trous des broches de J2, imprimes : 0,75 mm sur la vraie carte
RENFORT = 10                   # equerres aux bouts, a l'exterieur, a la place des petits cotes

J2 = P['J2']                   # broche 1 (+)
GARDE = pave(*TRANCHE, -200, 200, -100, 100)


def fond():
    f = b.fond().intersect(GARDE)
    for x in (TRANCHE[0], TRANCHE[1] - 2):                                       # remplacent la tenue des petits cotes
        for y, s in ((MARGE + MUR, 1), (-LY - MARGE - MUR, -1)):
            z0 = b.Z_SOL - b.SOL
            f = f.union(cq.Workplane('YZ', origin=(x, 0, 0)).moveTo(y - s, z0).lineTo(y + s * RENFORT, z0).lineTo(y, HAUT - 4).lineTo(y - s, HAUT - 4).close().extrude(2))
    return f


def sans_bourrelets(c):
    for cotes, y0, y1 in ((b.CROCHETS, MARGE - .2, MARGE + 1), (b.CROCHETS_BAS, -LY - MARGE - 1, -LY - MARGE + .2)):
        for x0, x1 in cotes: c = c.cut(pave(x0 - 1, x1 + 1, y0, y1, HAUT - 3.6, HAUT - 2))
    return c


def plateau(): return b.plateau().intersect(GARDE)


def couvercle():
    """Sans les bourrelets de fermeture : il doit se poser par son seul poids, et un fil coince le souleve."""
    return sans_bourrelets(b.couvercle().intersect(GARDE))


def carte():
    """Fausse carte : trous de fixation, trous de J2, volume de l'USB. Recoit un vrai connecteur JST S2B-PH-K."""
    c = pave(TRANCHE[0], LX, -LY, 0, 0, EP)
    for x, y in b.TROUS: c = c.cut(cyl(x, y, b.VIS, -1, EP + 1))
    for i in (0, 2): c = c.cut(cyl(J2[0] + i, J2[1], BROCHE, -1, EP + 1))
    x, y = J2[0] - 5.5, J2[1]                                                    # + grave a gauche, cote broche 1
    for w, h in ((3, .8), (.8, 3)): c = c.cut(pave(x - w / 2, x + w / 2, y - h / 2, y + h / 2, EP - .5, EP + 1))
    return c.union(pave(b.J1X - 4.47, b.J1X + 4.47, P['J1'][1] - 3.68, P['J1'][1] + 3.68, EP - .1, EP + 3.26))


def batterie():
    """Fausse batterie, creusee pour garder la longueur de fil en trop. Les fils sortent par deux trous."""
    l, L, e = BATTERIE['largeur'], BATTERIE['longueur'], BATTERIE['epaisseur']
    x, y0, z = b.X_BAT, -LY / 2 - L / 2, b.Z_SOL
    c = pave(x - l / 2, x + l / 2, y0, y0 + L, z, z + e).cut(pave(x - l / 2 + 3, x + l / 2 - 3, y0 + 3, y0 + L - 3, z + 1.5, z + e + 1))
    for s in (-1, 1):
        c = c.cut(cq.Workplane('XZ', origin=(x + SORTIE + s * 1.5, y0 - 1, z + e / 2)).circle((FIL + .5) / 2).extrude(-5))
    return c


def pige():
    """Cylindre au rayon a comparer, sur une poignee : un pli plus serre que lui est trop serre."""
    return cyl(0, 0, 2 * RAYON, 0, 14).union(pave(-RAYON, RAYON, -30, 0, 0, 3))


PIECES = dict(fond=fond, plateau=plateau, couvercle=couvercle, carte=carte, batterie=batterie, pige=pige)
COULEURS = dict(fond=(.45, .52, .58), plateau=(.9, .48, .15), couvercle=(.75, .8, .84, .45), carte=(.1, .45, .28), batterie=(.25, .38, .65))


def pour_impression(nom, p):
    if nom == 'couvercle': p = p.rotate((0, 0, 0), (1, 0, 0), 180)
    q = p.val().BoundingBox()
    return p.translate((-q.xmin, -q.ymin, -q.zmin))


def ecrit():
    a = cq.Assembly(name='gabarit-fils')
    for nom, f in PIECES.items():
        p = f()
        cq.exporters.export(pour_impression(nom, p), str(ICI/f'{nom}.stl'), tolerance=.02, angularTolerance=.2)
        if nom != 'pige': a.add(p, name=nom, color=cq.Color(*COULEURS[nom]))
        q = p.val().BoundingBox()
        print(f'{nom:10} {q.xlen:.1f} x {q.ylen:.1f} x {q.zlen:.1f} mm, {p.val().Volume() / 1000:.1f} cm3')
    s = ICI/'gabarit-fils.step'
    a.export(str(s))
    s.write_text(re.sub(r"(FILE_NAME\('[^']*',)'[^']*'", r"\1'2026-12-31T00:00:00'", s.read_text(), count=1))


def verifie():
    """Compare au vrai boitier, cherche les collisions, relit les STL."""
    import struct
    echecs = []

    def dit(ok, texte):
        print('ok   ' if ok else 'ECHEC', texte)
        if not ok: echecs.append(texte)

    def vol(w): return sum(s.Volume() for s in w.solids().vals())
    def commun(a, c): return vol(a.intersect(c))
    g, v = {n: f() for n, f in PIECES.items()}, dict(fond=b.fond(), plateau=b.plateau(), couvercle=sans_bourrelets(b.couvercle()))

    # 1. memes formes que le vrai boitier, la ou passent les fils
    dedans = b.contour(0, b.Z_SOL - 1, HAUT + b.TOIT + 1).intersect(GARDE)
    for n in v:
        r, m = v[n].intersect(dedans), g[n].intersect(dedans)
        e = vol(r.cut(m)) + vol(m.cut(r))
        dit(e < .01, f'{n} : mêmes formes que boitier.py dans le volume intérieur (écart {e:.2f} mm3{", bourrelets à part" if n == "couvercle" else ""})')
    p0, p1 = b.POCHE[0], b.POCHE[1]
    mur = pave(p0 - MUR, p1 + MUR, -LY - MARGE - b.POCHE[2] - MUR, -LY - MARGE, b.Z_SOL - b.SOL, HAUT + b.TOIT)
    for n in ('fond', 'couvercle'):
        e = vol(v[n].intersect(mur).cut(g[n])) + vol(g[n].intersect(mur).cut(v[n]))
        dit(e < .01, f'{n} : poche des fils complète, parois comprises (écart {e:.2f} mm3)')

    # 2. rien ne se touche, en place et pendant la descente
    fiche = pave(b.J2X - 3, b.J2X + 3, -LY - 7.5, -48.9, EP + .2, EP + 4.8)
    bloc = {'plateau': g['plateau'], 'carte': g['carte'], 'fiche': fiche}
    bloc |= {'vis': cq.Workplane(cq.Compound.makeCompound([cyl(x, y, 5, EP, EP + 2).val() for x, y in b.TROUS]))}
    touche = [(n, k, z) for z in (0, .3, 1, 2, 4, 8, 15, 25, 40) for mob, fixe in ((bloc, {'fond': g['fond'], 'batterie': g['batterie']}), ({'couvercle': g['couvercle']}, {'fond': g['fond']} | bloc), ({'batterie': g['batterie']}, {'fond': g['fond']}))
              for n, m in mob.items() for k, f in fixe.items() if commun(m.translate((0, 0, z)), f) > .01]
    dit(not touche, f'aucun contact entre les pièces, en place et à 8 hauteurs {touche or ""}')
    dit(commun(g['carte'], g['plateau']) < .01 and abs(g['plateau'].val().BoundingBox().zmax) < 1e-6, 'la carte repose sur les quatre poteaux du plateau')
    dit(all(commun(cyl(x, y, 2.5, -7, 3), g[n]) < .01 for x, y in b.TROUS for n in ('carte', 'plateau')), 'les vis M2.5 passent dans la carte et le plateau')

    # 3. J2 et sortie des fils
    t = b.CARTE.read_text()
    j2 = next(c for c in re.split(r'\n\t\(footprint ', t) if '"Reference" "J2"' in c)
    broches = [tuple(map(float, m)) for m in re.findall(r'\(pad "[12]" thru_hole \w+\s*\(at ([\d.-]+) ([\d.-]+)', j2)]
    dit(len(broches) == 2 and all(commun(pave(J2[0] + x - .3, J2[0] + x + .3, J2[1] - y - .3, J2[1] - y + .3, 0, EP), g['carte']) < .001 for x, y in broches), 'les deux broches de J2 passent, aux positions de la carte KiCad')
    face = -LY / 2 - BATTERIE['longueur'] / 2
    for s in (-1, 1):
        fil = cq.Workplane('XZ', origin=(b.X_BAT + SORTIE + s * 1.5, face - .5, b.Z_SOL + BATTERIE['epaisseur'] / 2)).circle(FIL / 2).extrude(-4)
        dit(commun(fil, g['batterie']) < .01 and commun(fil, g['fond']) < .01, f'sortie du fil {"gauche" if s < 0 else "droit"} : libre')

    # 4. STL fermes et a jour
    for n, p in g.items():
        d = (ICI/f'{n}.stl').read_bytes()
        nb = struct.unpack('<I', d[80:84])[0]
        tri = [[tuple(round(c, 4) for c in q[i:i + 3]) for i in (3, 6, 9)] for q in struct.iter_unpack('<12fH', d[84:84 + 50 * nb])]
        aretes = {}
        for q in tri:
            for i in range(3): aretes[q[i], q[(i + 1) % 3]] = aretes.get((q[i], q[(i + 1) % 3]), 0) + 1
        ferme = all(aretes.get((w, u), 0) == k for (u, w), k in aretes.items())
        vs = sum(q[0][0] * (q[1][1] * q[2][2] - q[1][2] * q[2][1]) - q[0][1] * (q[1][0] * q[2][2] - q[1][2] * q[2][0]) + q[0][2] * (q[1][0] * q[2][1] - q[1][1] * q[2][0]) for q in tri) / 6
        q, m = pour_impression(n, p).val().BoundingBox(), [max(c[i] for u in tri for c in u) for i in range(3)]
        juste = abs(vs / vol(p) - 1) < .003 and max(abs(m[0] - q.xmax), abs(m[1] - q.ymax), abs(m[2] - q.zmax)) < .05
        dit(ferme and juste and p.solids().size() == 1, f'{n}.stl : d’un seul tenant, fermé, en millimètres et à jour')
    print('TOUT EST BON' if not echecs else f'{len(echecs)} ECHEC(S)')
    return bool(echecs)


if __name__ == '__main__':
    if '--verifier' in sys.argv[1:]: sys.exit(verifie())
    if '--volumes' in sys.argv[1:]:                                              # pieces en place, pour rendu.py
        d = pathlib.Path(sys.argv[sys.argv.index('--volumes') + 1]); d.mkdir(parents=True, exist_ok=True)
        for nom, f in PIECES.items(): cq.exporters.export(f(), str(d/f'{nom}.stl'), tolerance=.02, angularTolerance=.2)
        sys.exit()
    ecrit()
