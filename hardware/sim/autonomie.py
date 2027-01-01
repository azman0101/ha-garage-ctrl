#!/usr/bin/env python3
"""Autonomie sur LiPo ou sur accus NiMH, pertes comprises. Calcul, rien n'est mesure.

    python3 hardware/sim/autonomie.py            # affiche
    python3 hardware/sim/autonomie.py --ecrire   # met a jour les tableaux de la doc H
    python3 hardware/sim/autonomie.py --verifier # controle la doc H et les tensions (CI)
"""
import pathlib
import re
import sys

DOC = pathlib.Path(__file__).parents[1]/'docs/H-lipo-ou-aaa.md'
MOIS = 730.5                                     # heures
BUDGET = re.search(r'~(\d+)–(\d+) µA\*\*', (DOC.parent/'A-architecture-bom.md').read_text())
I = [int(x) / 1000 for x in BUDGET.groups()]     # mA au 3,3 V, doc A
PIC = 140 + 12.5                                 # mA : H2 en emission Thread a 20 dBm, plus MICRF113 (fiches)
VMIN, LDO = 3.0, .35 * PIC / 250                 # V : minimum du H2 ; chute maximale du MCP1700, 0,35 V sous 250 mA

# LiPo : arret a 3,4 V dans le firmware. 2 % par mois d'autodecharge et 3 uA pour son circuit de protection : hypotheses.
# NiMH eneloop : 1,45 V juste chargee, 1,1 V en fin de decharge lente. Perte de 15 % la premiere annee (fiche : 85 % restants).
AAA, AA = 750, 1900                              # mAh garantis, BK-4MCCE et BK-3MCCE
R = .040 + .050                                  # ohm par pile : fiche, plus contact du support


def lipo(mah=1000): return dict(mah=mah, utile=.92, perte=mah * .02 / MOIS + .003, n=1, haut=4.2, bas=3.4, r=.15, rendement=None)
def nimh(n, mah=AAA, parallele=1, rendement=None): return dict(mah=mah * parallele, utile=.90, perte=mah * parallele * .15 / 8766, n=n, haut=1.45, bas=1.1, r=R / parallele, rendement=rendement)


CAS = {
    'LiPo 1000 mAh (carte actuelle)': lipo(),
    '2 AAA + élévateur': nimh(2, rendement=.85),
    '3 AAA': nimh(3),
    '4 AAA': nimh(4),
    '4 AAA + abaisseur': nimh(4, rendement=.85),
    '6 AAA (2 × 3)': nimh(3, parallele=2),
    '3 AA': nimh(3, AA),
}


def autonomie(c, i):
    """Mois. Un regulateur lineaire prend le meme courant a la pile ; un convertisseur prend la meme puissance."""
    if c['rendement']: i = i * 3.3 / (c['n'] * 1.22 * c['rendement'])
    return c['mah'] * c['utile'] / (i + c['perte']) / MOIS


def tensions(c):
    """(pleine, vide, sortie au pire moment) : pile presque vide, pic Thread et 433 MHz en meme temps."""
    pleine, vide = c['n'] * c['haut'], c['n'] * c['bas']
    if c['rendement']: return pleine, vide, 3.3
    return pleine, vide, min(3.3, vide - PIC / 1000 * c['r'] * c['n'] - LDO)


def fr(x, d=1): return f'{x:.{d}f}'.replace('.', ',')


def tableaux():
    t = ['| Source | Tension pleine → vide | 3,3 V au pire | Mois, estimation actuelle | Si 2 fois plus | Si 5 fois plus |', '|---|---|---|---|---|---|']
    for nom, c in CAS.items():
        p, v, s = tensions(c)
        m = [f'{fr(autonomie(c, I[1] * k))} à {fr(autonomie(c, I[0] * k))}' for k in (1, 2, 5)]
        t.append(f'| {nom} | {fr(p)} → {fr(v)} V | {fr(s, 2)} V | {" | ".join(m)} |')
    c = CAS['LiPo 1000 mAh (carte actuelle)']
    limite = (c['mah'] * c['utile'] / (6 * MOIS) - c['perte']) * 1000
    c3 = CAS['3 AAA']
    limite3 = (c3['mah'] * c3['utile'] / (6 * MOIS) - c3['perte']) * 1000
    capa = (I[1] + .003) * 6 * MOIS / (.92 - 6 * .02)
    return '\n'.join(t), f'Pour tenir 6 mois, la carte doit consommer au plus **{limite:.0f} µA** avec la LiPo de 1000 mAh, et **{limite3:.0f} µA** avec 3 AAA. À {I[1] * 1000:.0f} µA, il faut une LiPo d\'au moins {round(capa, -1):.0f} mAh.'


def rendu(doc):
    for nom, t in zip(('autonomie', 'limites'), tableaux()):
        doc, n = re.subn(rf'(<!-- {nom}:debut[^>]*-->\n).*?(\n<!-- {nom}:fin -->)', lambda m: m[1] + t + m[2], doc, flags=re.S)
        assert n == 1, nom
    return doc


if __name__ == '__main__':
    print('\n\n'.join(tableaux()))
    assert abs(autonomie(dict(mah=730.5, utile=1, perte=0, n=1, rendement=None), 1) - 1) < 1e-9
    for nom in ('LiPo 1000 mAh (carte actuelle)', '3 AAA', '6 AAA (2 × 3)', '3 AA'):
        p, v, s = tensions(CAS[nom])
        assert s >= VMIN and p <= 6, f'{nom} : {s:.2f} V au pic, {p:.2f} V pleine'
    if '--ecrire' in sys.argv: DOC.write_text(rendu(DOC.read_text()))
    if '--verifier' in sys.argv:
        assert rendu(DOC.read_text()) == DOC.read_text(), 'doc H pas a jour : lancer autonomie.py --ecrire'
        print('\nTOUT EST BON')
