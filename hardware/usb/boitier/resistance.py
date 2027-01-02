#!/usr/bin/env python3
"""Resistance des pieces imprimees, par elements finis 3D. Rien n'est mesure sur une piece reelle.

    pip install cadquery==2.8.0 numpy==2.5.3 gmsh==5.0.0 scikit-fem==13.1.0 scipy==1.18.1 pypardiso==0.4.7
    python3 hardware/usb/boitier/resistance.py        # ou un seul cas : temoin, crochets, couvercle, prise, mur
                                                      # MAILLE=1.5 : maillage plus fin

Calcul lineaire, matiere pleine et isotrope : une seule resolution avec E = 1 MPa, puis mise a l'echelle de chaque matiere.
"""
import os
import sys
import tempfile

import gmsh
import numpy as np
from pypardiso import PyPardisoSolver
from scipy.sparse import triu
from skfem import Basis, ElementTetP1, ElementTetP2, ElementVector, MeshTet, asm, BilinearForm
from skfem.helpers import ddot, eye, sym_grad, trace

import boitier as b
from boitier import EP, HAUT, LY, MARGE, P, Z_SOL

# Fiches Prusament : module (MPa), limite a plat (MPa), tenue entre couches (MPa), deformation sous charge a 0,45 MPa (deg C), densite
MATIERES = {'PLA': (2350, 51, 17, 55, 1.24), 'PETG': (1550, 47, 18, 68, 1.27), 'ASA': (1650, 42, 11, 93, 1.07)}
NU = .38
MARGE_MIN = 2                 # contrainte admise : la moitie de la limite
FIN = float(os.environ.get('FIN', .5))     # mm : maille des zones les plus chargees. Un angle vif du modele surestime la contrainte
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
        for _ in range(80):                              # le contact du bloc en demande plus de 25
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

    def contraintes(s, hors=(), dans=None):
        """Plus forte contrainte (equivalente, traction entre couches) aux sommets, donc en surface, avec E = 1 MPa.

        `hors` : zones de charge ignorees. `dans` : seule zone regardee."""
        m = s.base.mesh
        coins = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)          # les quatre sommets de chaque tetraedre
        b4 = Basis(m, s.base.elem, quadrature=(coins, np.full(4, 1 / 24)))
        g = b4.interpolate(s.u).grad
        e = (g + g.transpose(1, 0, 2, 3)) / 2
        sig = e / (1 + NU)
        for i in range(3): sig[i, i] += NU / (1 + NU) / (1 - 2 * NU) * np.trace(e)
        w, somme, moy = b4.dx.ravel(), np.zeros(m.p.shape[1]), np.zeros((m.p.shape[1], 3, 3))
        np.add.at(somme, m.t.T.ravel(), w)                                           # moyenne des tetraedres voisins
        np.add.at(moy, m.t.T.ravel(), sig.reshape(3, 3, -1).transpose(2, 0, 1) * w[:, None, None])
        moy /= somme[:, None, None]
        p = m.p.T
        boite = lambda z: ((p > np.array(z[::2]) - 1e-6) & (p < np.array(z[1::2]) + 1e-6)).all(1)
        garde = boite(dans) if dans else np.ones(len(p), bool)
        for z in hors: garde &= ~boite(z)
        p, moy = p[garde], moy[garde]
        dev = moy - np.trace(moy, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
        vm = np.sqrt(1.5 * (dev ** 2).sum((1, 2)))
        zz = moy[:, 2, 2]
        s.champ = np.full((2, len(garde)), np.nan)                                   # a dessiner ; vide la ou rien n'est evalue
        s.champ[:, garde] = vm, np.maximum(zz, 0)
        s.pire = p[vm.argmax()], p[zz.argmax()]
        return vm.max(), max(zz.max(), 0)


def bilan(nom, vm, zz, par_force):
    """Marge de chaque matiere ; seul le PETG, retenu, doit atteindre MARGE_MIN. Force imposee : contrainte independante de E. Deplacement impose : proportionnelle a E."""
    t = []
    for m, (e, plat, couche, *_) in MATIERES.items():
        k = 1 if par_force else e
        t.append((m, vm * k, zz * k, min(plat / (vm * k), couche / max(zz * k, 1e-9))))
    for m, v, z, marge in t: print(f'       {m:5} {v:5.1f} MPa, {z:4.1f} MPa entre couches : marge × {marge:.1f}')
    petg = next(marge for m, *_, marge in t if m == 'PETG')
    dit(petg >= MARGE_MIN, f'{nom} : le PETG garde une marge de {MARGE_MIN} ou plus')
    return petg


def temoin():
    """Poutre encastree de 40 x 6 x 2 mm, 1 N au bout : formule connue, pour juger le calcul."""
    p = Piece(b.pave(0, 40, 0, 6, 0, 2))
    p.resout([(p.ou(x=(0, 0)), a, 0) for a in range(3)], (p.ou(x=(40, 40)), 2, -1))
    fleche, attendu = -p.u[p.ddl[p.ou(x=(40, 40)), 2]].mean(), 40 ** 3 / 3 / (6 * 2 ** 3 / 12)
    dit(abs(fleche / attendu - 1) < .05, f'poutre témoin : {100 * (fleche / attendu - 1):+.1f} % par rapport à la formule')
    sx = p.contraintes(dans=(15, 25, 0, 6, 0, 2))[0] / (25 * 6 / (6 * 2 ** 2))
    dit(abs(sx - 1) < .1, f'poutre témoin : contrainte en surface {100 * (sx - 1):+.1f} %')


def crochets():
    """Chaque bourrelet force de SERRAGE : la paroi et la levre cedent ensemble, comme deux ressorts en serie. Dessous du fond pose et colle."""
    recul, h = b.SERRAGE, HAUT - b.BOURRELET
    lieux = [(x0, x1, paroi, s) for n, s, paroi in b.COTES for x0, x1 in b.CROCHETS[n]]
    fin = lambda z0, z1, e0, e1: [(x0 - 2, x1 + 2, min(c + e0 * n, c + e1 * n), max(c + e0 * n, c + e1 * n), z0, z1, FIN) for x0, x1, c, n in lieux]
    fond, couv = Piece(b.fond(), fin(h - 1, h + 2, -.5, 2.5)), Piece(b.couvercle(), fin(h - 1, HAUT + .6, -2, .5))
    sol, pose = fond.ou(z=(Z_SOL - b.SOL, Z_SOL - b.SOL)), couv.ou(z=(HAUT + b.TOIT, HAUT + b.TOIT))
    for x0, x1, c, n in lieux:
        nom = f'x = {x0} à {x1}, côté ' + ('USB' if n > 0 else 'boutons')
        zf = fond.ou(x=(x0, x1), y=(c, c), z=(h + .8, h + .8))                          # arete haute de la gorge : la ou le bourrelet appuie le plus longtemps
        zc = couv.ou(x=(x0, x1), y=(c + recul * n, c + recul * n), z=(h, h))
        fond.resout([(sol, a, 0) for a in range(3)] + [(zf, 1, n)])
        couv.resout([(pose, a, 0) for a in range(3)] + [(zc, 1, -n)])
        kf, kc = abs(fond.r[fond.ddl[zf, 1]].sum()), abs(couv.r[couv.ddl[zc, 1]].sum())   # raideurs, pour E = 1 MPa
        part = recul * kf / (kf + kc)                                                    # recul de la levre ; la paroi prend le reste
        print(f'     {nom} : lèvre {part:.2f} mm, paroi {recul - part:.2f} mm, ' + ', '.join(f'{m} {part * kc * e:.0f} N' for m, (e, *_) in MATIERES.items()))
        vm, zz = (v * (recul - part) for v in fond.contraintes([(x0 - 1, x1 + 1, c - 1, c + 1, h - .1, h + 1.7)], dans=(x0 - 6, x1 + 6, c - 4, c + 4, Z_SOL - 3, HAUT + 1)))
        bilan(f'paroi, {nom}', vm, zz, False)
        vm, zz = (v * part for v in couv.contraintes([(x0 - 1, x1 + 1, min(c, c + n), max(c, c + n), h - .7, h + .7)], dans=(x0 - 3, x1 + 3, c - 3, c + 3, Z_SOL, HAUT + 1)))
        print(f'       pire point {couv.pire[1].round(1)}')
        bilan(f'lèvre, {nom}', vm, zz, False)


def couvercle():
    """30 N du pouce au milieu, pose sur le haut des parois ; puis languette BOOT."""
    bx, by = P['SW2']
    p = Piece(b.couvercle(), [(bx - 4, bx + 4, by - 4, by + 20, HAUT - 1, HAUT + b.TOIT + 1, 1.)])
    f0, xm, ym = 30, 50, -25
    haut = HAUT + b.TOIT
    pouce = p.ou(x=(xm - 9, xm + 9), y=(ym - 9, ym + 9), z=(haut, haut))
    bord = p.ou(z=(HAUT, HAUT))
    q = p.x[bord]
    bord = bord[(q[:, 0] < -MARGE - .01) | (q[:, 0] > b.LX + MARGE + .01) | (q[:, 1] > MARGE + .01) & (abs(q[:, 0] - b.J1X) > b.USB[0] / 2) | (q[:, 1] < -LY - MARGE - .01)]
    coin = bord[np.argmin(p.x[bord] @ [1, 1, 0])], bord[np.argmax(p.x[bord] @ [1, -1, 0])]
    cale = [([coin[0]], 0, 0), ([coin[0]], 1, 0), ([coin[1]], 1, 0)]                      # empeche le glissement, sans tenir la flexion
    p.resout(cale, (pouce, 2, -f0), bord)
    vm, zz = p.contraintes()
    creux = -p.u[p.ddl[pouce, 2]].mean()
    bout = p.ou(x=(bx - 1.6, bx + 1.6), y=(by - 1.6, by + 1.6), z=(0, EP + b.BOUTON_H + .41))
    boot = -p.u[p.ddl[bout, 2]].mean()
    for m, (e, *_) in MATIERES.items(): print(f'     {m:5}: {f0} N au milieu creusent le couvercle de {creux / e:.1f} mm')
    bilan(f'couvercle, {f0} N au milieu', vm, zz, True)
    doigt = p.ou(x=(bx - 2.9, bx + 2.9), y=(by - 2.9, by + 3), z=(haut, haut))
    p.resout(cale + [(bord, 2, 0)], (doigt, 2, -1))
    force = .65 / -p.u[p.ddl[bout, 2]].mean()                                              # 0,4 mm de jeu et 0,25 mm de course
    vm, zz = (force * v for v in p.contraintes())
    bilan('languette BOOT', vm, zz, False)
    for m, (e, *_) in MATIERES.items():
        print(f'     {m:5}: BOOT demande {force * e + 1.6:.1f} N, bouton compris ; un appui au milieu le déclenche vers {f0 * (.65 + 1.6 * .65 / (force * e)) * e / boot:.0f} N')


def prise():
    """40 N sur la prise USB, dans un sens puis dans l'autre, repris par les butees de la carte."""
    for n, s, sens in ((1, -1, 'brancher'), (0, 1, 'débrancher')):
        y = (0 if s > 0 else -LY) + s * b.JEU
        p = Piece(b.fond(), [(x0 - 1, x1 + 1, y - 2, y + 2, -1.5, EP, FIN) for x0, x1 in b.BUTEES[n]])
        sol = p.ou(z=(Z_SOL - b.SOL, Z_SOL - b.SOL))
        faces = np.concatenate([p.ou(x=(x0, x1), y=(y, y), z=(0, EP)) for x0, x1 in b.BUTEES[n]])
        p.resout([(sol, a, 0) for a in range(3)] + [(faces, 1, s)])                        # la carte, rigide, les pousse ensemble
        vm, zz = p.contraintes()
        k = 40 / abs(p.r[p.ddl[faces, 1]].sum())
        bilan(f'butées de la carte, 40 N pour {sens}', vm * k, zz * k, True)


def mur():
    """20 N repris par une seule des deux vis murales : cable tire vers le bas, dos contre le mur ; puis boitier decolle du mur."""
    x, y = b.MURALES[1]
    p = Piece(b.fond(), [(x - 6, x + 6, y - 14, y + 2, Z_SOL - b.SOL, Z_SOL + .5, FIN)])
    r = np.hypot(p.x[:, 0] - x, p.x[:, 1] - y + 8)                                         # distance a l'axe de la vis, au bout de la fente
    z = p.x[:, 2]
    haut = p.ou(z=(HAUT, HAUT))                                                            # le boitier est tenu par le haut, la vis pousse
    corps = np.flatnonzero((r < b.CORPS_VIS / 2 + .01) & (p.x[:, 1] < y - 8) & (z < Z_SOL + 1e-4))
    tete = np.flatnonzero((r < 4) & (abs(z - Z_SOL) < 1e-4))
    for nom, force in (('câble tiré vers le bas', (corps, 1, -20)), ('boîtier décollé du mur', (tete, 2, -20))):
        p.resout([(haut, a, 0) for a in range(3)], force)
        vm, zz = p.contraintes()
        print(f'     {nom} : pire point {p.pire[0].round(1)}')
        bilan(f'une seule vis murale, 20 N, {nom}', vm, zz, True)


if __name__ == '__main__':
    cas = dict(temoin=temoin, crochets=crochets, couvercle=couvercle, prise=prise, mur=mur)
    for nom in sys.argv[1:] or cas: cas[nom]()
    print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
    sys.exit(bool(echecs))
