#!/usr/bin/env python3
"""Resistance des pieces imprimees, par elements finis 3D. Rien n'est mesure sur une piece reelle.

    pip install cadquery==2.8.0 numpy==2.5.3 gmsh==5.0.0 scikit-fem==13.1.0 scipy==1.18.1 pypardiso==0.4.7
    python3 hardware/boitier/resistance.py            # ou un seul cas : temoins, crochets, couvercle, prise
                                                      # FORME=galet : l'autre boitier ; MAILLE=1.5 : maillage plus fin

Calcul lineaire, matiere pleine et isotrope : une seule resolution avec E = 1 MPa, puis mise a l'echelle de chaque matiere.
"""
import os
import sys
import tempfile

import gmsh
import numpy as np
from pypardiso import PyPardisoSolver
from scipy.sparse import triu
from scipy.spatial import cKDTree
from skfem import Basis, ElementTetP1, ElementTetP2, ElementVector, MeshTet, asm, BilinearForm
from skfem.helpers import ddot, eye, sym_grad, trace

import boitier as b
from boitier import HAUT, LX, LY, MARGE, P

# Fiches Prusament : module (MPa), limite a plat (MPa), tenue entre couches (MPa), deformation sous charge a 0,45 MPa (deg C), densite
MATIERES = {'PLA': (2350, 51, 17, 55, 1.24), 'PETG': (1550, 47, 18, 68, 1.27), 'ASA': (1650, 42, 11, 93, 1.07)}
NU = .38
MARGE_MIN = 2                 # contrainte admise : la moitie de la limite
RAYON = .8                    # mm : contrainte moyenne dans cette boule, car un angle vif du modele donne une valeur infinie
MAILLE = float(os.environ.get('MAILLE', 2.2))
echecs = 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte, flush=True)


def mailler(piece, fin=None):
    """Tetraedres ; `fin` : boites (x0, x1, y0, y1, z0, z1, taille) a mailler plus fin."""
    with tempfile.TemporaryDirectory() as d:
        piece.val().exportStep(f'{d}/p.step')
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.occ.importShapes(f'{d}/p.step')
        gmsh.model.occ.synchronize()
        champs = []
        for x0, x1, y0, y1, z0, z1, t in fin or []:
            c = gmsh.model.mesh.field.add('Box')
            for k, v in dict(XMin=x0, XMax=x1, YMin=y0, YMax=y1, ZMin=z0, ZMax=z1, VIn=t, VOut=MAILLE, Thickness=4).items():
                gmsh.model.mesh.field.setNumber(c, k, v)
            champs.append(c)
        if champs:
            m = gmsh.model.mesh.field.add('Min')
            gmsh.model.mesh.field.setNumbers(m, 'FieldsList', champs)
            gmsh.model.mesh.field.setAsBackgroundMesh(m)
        gmsh.option.setNumber('Mesh.MeshSizeMax', MAILLE)
        gmsh.option.setNumber('Mesh.MeshSizeMin', .3)
        gmsh.option.setNumber('Mesh.Algorithm3D', 10)
        gmsh.model.mesh.generate(3)
        n, xyz, _ = gmsh.model.mesh.getNodes()
        t, _, liens = gmsh.model.mesh.getElements(3)
        gmsh.finalize()
    tet = np.asarray(liens[list(t).index(4)]).reshape(-1, 4)
    utiles, inverse = np.unique(tet, return_inverse=True)
    place = np.zeros(int(n.max()) + 1, int)
    place[n.astype(int)] = np.arange(len(n))
    return MeshTet(xyz.reshape(-1, 3)[place[utiles.astype(int)]].T, inverse.reshape(-1, 4).T)


@BilinearForm
def raideur(u, v, _):
    e = sym_grad(u)
    return ddot(NU / (1 + NU) / (1 - 2 * NU) * eye(trace(e), 3) + e / (1 + NU), sym_grad(v))


def systeme(K, f):
    s = PyPardisoSolver(mtype=2)                     # symetrique definie positive
    x = s.solve(triu(K, format='csr'), f)
    s.free_memory(everything=True)
    return x


class Piece:
    def __init__(s, piece, fin=None):
        s.base = Basis(mailler(piece, fin), ElementVector(ElementTetP2()), intorder=2)
        s.K = asm(raideur, s.base).tocsr()
        # noeuds P2 (sommets, puis milieux d'aretes) : position et numeros des trois deplacements
        m = s.base.mesh
        s.x = np.hstack([m.p, m.p[:, m.edges].mean(axis=1)]).T
        s.ddl = np.vstack([s.base.nodal_dofs.T, s.base.edge_dofs.T])

    def ou(s, **bornes):
        """Noeuds dans une boite : ou(z=(9.6, 9.6), y=...)."""
        ok = np.ones(len(s.x), bool)
        for axe, (v0, v1) in bornes.items():
            c = s.x[:, 'xyz'.index(axe)]
            ok &= (c > v0 - 1e-4) & (c < v1 + 1e-4)
        return np.flatnonzero(ok)

    def resout(s, fixe, force=None, appui=()):
        """fixe : {(noeuds, axe): valeur}. force : (noeuds, axe, N). appui : noeuds portes par dessous, libres de se soulever."""
        n = s.K.shape[0]
        f, u = np.zeros(n), np.zeros(n)
        if force: np.add.at(f, s.ddl[force[0], force[1]], force[2] / len(force[0]))
        tenus = {}
        for noeuds, axe, v in fixe: tenus.update(dict.fromkeys(s.ddl[noeuds, axe], v))
        contact = s.ddl[appui, 2] if len(appui) else np.array([], int)
        actifs = set(contact)
        for _ in range(25):
            d = np.array([*tenus, *actifs], int)
            u[:] = 0
            u[list(tenus)] = list(tenus.values())
            libre = np.setdiff1d(np.arange(n), d)
            u[libre] = systeme(s.K[libre][:, libre], f[libre] - s.K[libre][:, d] @ u[d])
            r = s.K @ u - f
            change = {k for k in actifs if r[k] < -1e-9} | {k for k in contact if k not in actifs and u[k] < -1e-9}
            if not change: break
            actifs ^= change
        else: raise RuntimeError('contact non converge')
        s.u, s.r = u, r
        return s

    def contraintes(s, hors=()):
        """Plus forte contrainte (equivalente, traction entre couches) moyennee dans une boule, E = 1 MPa. `hors` : zones de charge ignorees."""
        g = s.base.interpolate(s.u).grad
        e = (g + g.transpose(1, 0, 2, 3)) / 2
        t = np.trace(e)
        sig = e / (1 + NU)
        for i in range(3): sig[i, i] += NU / (1 + NU) / (1 - 2 * NU) * t
        vol = s.base.dx
        pts = s.base.global_coordinates().value.reshape(3, -1).T
        w = vol.ravel()
        sig = sig.reshape(9, -1).T
        arbre = cKDTree(pts)
        centres = s.base.mesh.p.T
        for (x0, x1, y0, y1, z0, z1) in hors:
            centres = centres[~((centres > [x0, y0, z0]) & (centres < [x1, y1, z1])).all(1)]
        moy = np.array([w[v] @ sig[v] / w[v].sum() if (v := arbre.query_ball_point(c, RAYON)) else np.zeros(9) for c in centres]).reshape(-1, 3, 3)
        dev = moy - np.trace(moy, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
        vm = np.sqrt(1.5 * (dev ** 2).sum((1, 2)))
        zz = moy[:, 2, 2]
        s.pire = centres[vm.argmax()], centres[zz.argmax()]
        return vm.max(), max(zz.max(), 0)


def bilan(nom, vm, zz, par_force):
    """Marge de chaque matiere. Force imposee : contrainte independante de E. Deplacement impose : proportionnelle a E."""
    t = []
    for m, (e, plat, couche, *_) in MATIERES.items():
        k = 1 if par_force else e
        t.append((m, vm * k, zz * k, min(plat / (vm * k), couche / max(zz * k, 1e-9))))
    for m, v, z, marge in t: print(f'       {m:5} {v:5.1f} MPa, {z:4.1f} MPa entre couches : marge × {marge:.1f}')
    dit(all(marge >= MARGE_MIN for m, *_, marge in t if m != 'PLA'), f'{nom} : PETG et ASA gardent une marge de {MARGE_MIN} ou plus')


def temoin():
    """Poutre encastree de 40 x 6 x 2 mm, 1 N au bout : formule connue, pour juger le calcul."""
    p = Piece(b.pave(0, 40, 0, 6, 0, 2))
    p.resout([(p.ou(x=(0, 0)), a, 0) for a in range(3)], (p.ou(x=(40, 40)), 2, -1))
    fleche, attendu = -p.u[p.ddl[p.ou(x=(40, 40)), 2]].mean(), 40 ** 3 / 3 / (6 * 2 ** 3 / 12)
    dit(abs(fleche / attendu - 1) < .05, f'poutre témoin : {100 * (fleche / attendu - 1):+.1f} % par rapport à la formule')


def temoins():
    print(f'Forme {b.FORME}, maille de {MAILLE} mm')
    temoin()
    poids = {m: sum(p.val().Volume() for p in (b.fond(), b.plateau(), b.couvercle())) / 1000 * d for m, (*_, d) in MATIERES.items()}
    print('     plastique, pièces pleines : ' + ', '.join(f'{m} {g:.0f} g' for m, g in poids.items()))


def crochets():
    # Crochets : chaque bourrelet recule la paroi de 0,35 mm, dessous du fond pose et colle
    recul = .35
    lieux = [(x0, x1, MARGE, 1) for x0, x1 in b.CROCHETS] + [(x0, x1, -LY - MARGE, -1) for x0, x1 in b.CROCHETS_BAS]
    p = Piece(b.fond())
    sol = p.ou(z=(b.Z_SOL - b.SOL, b.Z_SOL - b.SOL))
    zones = [p.ou(x=(x0, x1), y=(c, c), z=(HAUT - 2, HAUT - 2)) for x0, x1, c, _ in lieux]          # arete haute de la gorge : la ou le bourrelet appuie le plus longtemps
    p.resout([(sol, a, 0) for a in range(3)] + [(z, 1, s * recul) for z, (*_, s) in zip(zones, lieux)])
    vm, zz = p.contraintes([(x0 - 1, x1 + 1, c - 1, c + 1, HAUT - 2.9, HAUT - 1.1) for x0, x1, c, _ in lieux])
    f = [abs(p.r[p.ddl[z, 1]].sum()) for z in zones]
    print(f'     crochets : paroi reculée de {recul} mm, ' + ', '.join(f'{m} {max(f) * e:.0f} N au plus' for m, (e, *_) in MATIERES.items()) + f' ; pire point {p.pire[1].round(0)}')
    bilan('crochets', vm, zz, False)


def couvercle():
    # Couvercle : 30 N du pouce au milieu, pose sur le haut des parois
    bx, by = P['SW2']
    p = Piece(b.couvercle(), [(bx - 4, bx + 4, by - 20, by + 4, HAUT - 1, HAUT + b.TOIT + 1, 1.)])
    f0, xm, ym = 30, 50, -27
    haut = HAUT + b.TOIT
    pouce = p.ou(x=(xm - 9, xm + 9), y=(ym - 9, ym + 9), z=(haut - .61, haut))
    pouce = pouce[p.x[pouce, 2] > haut - 1e-3]
    bord = p.ou(z=(HAUT, HAUT))
    q = p.x[bord]
    bord = bord[(q[:, 0] < -MARGE - .01) | (q[:, 0] > LX + MARGE + .01) | (q[:, 1] > MARGE + .01) | ((q[:, 1] < -LY - MARGE - .01) & ((q[:, 0] < b.POCHE[0]) | (q[:, 0] > b.POCHE[1]))) | (q[:, 1] < -LY - MARGE - b.POCHE[2] - .01)]
    coin = bord[np.argmin(p.x[bord] @ [1, 1, 0])], bord[np.argmax(p.x[bord] @ [1, -1, 0])]
    cale = [([coin[0]], 0, 0), ([coin[0]], 1, 0), ([coin[1]], 1, 0)]                      # empeche le glissement, sans tenir la flexion
    p.resout(cale, (pouce, 2, -f0), bord)
    vm, zz = p.contraintes()
    creux = -p.u[p.ddl[pouce, 2]].mean()
    bout = p.ou(x=(bx - 1.6, bx + 1.6), y=(by - 1.6, by + 1.6), z=(0, b.EP + 1.91))
    boot = -p.u[p.ddl[bout, 2]].mean()
    for m, (e, *_) in MATIERES.items():
        print(f'     couvercle, {m:5}: {f0} N au milieu le creusent de {creux / e:.1f} mm')
    bilan(f'couvercle, {f0} N au milieu', vm, zz, True)

    # Languette BOOT : 0,65 mm de course
    doigt = p.ou(x=(bx - 2.9, bx + 2.9), y=(by - 3, by + 2.9), z=(haut, haut))
    p.resout(cale + [(bord, 2, 0)], (doigt, 2, -1))                                      # le doigt appuie sur le dessus
    force = .65 / -p.u[p.ddl[bout, 2]].mean()
    vm, zz = (force * v for v in p.contraintes())
    print('     languette BOOT : ' + ', '.join(f'{m} {force * e:.1f} N' for m, (e, *_) in MATIERES.items()) + ', sans le bouton')
    bilan('languette BOOT', vm, zz, False)
    # Appui au milieu du couvercle : 0,4 mm pour toucher le bouton, puis 0,25 mm et 1,6 N pour le declencher, languette comprise
    for m, (e, *_) in MATIERES.items():
        print(f'     appui au milieu, {m:5}: le poussoir touche BOOT vers {f0 * .4 * e / boot:.0f} N et le déclenche vers {f0 * (.65 + 1.6 * .65 / (force * e)) * e / boot:.0f} N')


def prise():
    # Prise USB : 40 N vers l'interieur, repris par les quatre poteaux. La carte, rigide, les deplace ensemble
    p = Piece(b.plateau(), [(x - 4, x + 4, y - 4, y + 4, b.Z_PLATEAU, 0, .9) for x, y in b.TROUS])
    tetes = p.ou(z=(0, 0))
    butee = p.ou(y=(MARGE - b.JEU, MARGE - b.JEU))
    b0 = b.logement().val().BoundingBox()
    porte = np.concatenate([p.ou(x=(x, x + b.CLOISON), z=(b.Z_PLATEAU, b.Z_PLATEAU)) for x in (b0.xmin - b.CLOISON, b0.xmax)])
    p.resout([(butee, 1, 0), (butee, 0, 0), (porte, 2, 0), (tetes, 0, 0), (tetes, 2, 0), (tetes, 1, 1)])
    vm, zz = p.contraintes([(x - 4, x + 4, y - 4, y + 4, -.8, 1) for x, y in b.TROUS])
    k = 40 / p.r[p.ddl[tetes, 1]].sum()
    bilan('poteaux de la carte, 40 N sur la prise USB', vm * k, zz * k, True)


if __name__ == '__main__':
    cas = dict(temoins=temoins, crochets=crochets, couvercle=couvercle, prise=prise)
    for nom in sys.argv[1:] or cas: cas[nom]()
    print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
    sys.exit(bool(echecs))
