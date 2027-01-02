#!/usr/bin/env python3
"""Animations du calcul de resistance : un essai par video, les quatre boitiers cote a cote.

    export CHAMPS=/tmp/champs
    for f in actuel galet bloc technique; do FORME=$f python3 hardware/archive-batterie/boitier/resistance.py; done
    pip install vtk==9.6.2 pillow==12.3.0        # et ffmpeg, libegl1, libgl1-mesa-dri
    python3 hardware/archive-batterie/boitier/resistance_animee.py [paroi levre milieu boot usb]

Calcul lineaire : toutes les images d'une video viennent de la meme solution, mise a l'echelle de la charge.
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import vtk
from PIL import Image, ImageDraw, ImageFont
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

ICI = Path(__file__).resolve().parent
CHAMPS = Path(os.environ.get('CHAMPS', '/tmp/champs'))
POLICE = ICI.parents[2]/'docs/presentation/media/lexend.woff2'
FORMES = dict(actuel='Référence', galet='Galet', bloc='Bloc', technique='Technique')
L, H, TETE, PIED, NOM = 1280, 960, 92, 108, 62
ENCRE, GRIS, FOND, VIDE, FORCE = '#0b0b0b', '#52514e', '#fcfcfb', '#c3c2b7', '#0b0b0b'
RAMPE = ('#eef4fb', '#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e')      # une teinte, clair vers fonce

CROCHETS = [(30, 5), (84, 5), (30, -55)]      # milieu des trois crochets : voir CROCHETS et CROCHETS_BAS de boitier.py
# titre, geste, grossissement de la deformation, haut de l'echelle (%), vue (azimut, hauteur), recul, fleches (point, direction)
ESSAIS = {}


def rgb(c): return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))


def police(t, gras=420):
    f = ImageFont.truetype(str(POLICE), t)
    f.set_variation_by_axes([gras])
    return f


def table(haut):
    t = vtk.vtkLookupTable()
    t.SetNumberOfTableValues(256)
    r = np.array([rgb(c) for c in RAMPE])
    for i in range(256): t.SetTableValue(i, *[np.interp(i / 255, np.linspace(0, 1, len(r)), r[:, k]) for k in range(3)], 1)
    t.SetRange(0, haut / 100)
    t.SetNanColor(*rgb(VIDE), 1)
    return t


class Vue:
    """Une piece dans son cadre ; `charge(k)` la deforme a la fraction k de l'effort."""
    def __init__(s, forme, nom, taille):
        e = ESSAIS[nom]
        d = np.load(CHAMPS/f'{forme}-{nom}.npz')
        s.p, s.u, s.part, s.marge, s.grossi = d['points'], d['deplacement'], d['part'], float(d['marge']), e['grossi']
        s.depl = np.linalg.norm(s.u, axis=1).max()
        pouce = (abs(s.p - (50, -27, s.p[:, 2].max())) < (9, 9, .01)).all(1)            # la ou resistance.py appuie
        s.creux = -s.u[pouce, 2].mean() if nom == 'milieu' else 0
        cellules = vtk.vtkCellArray()
        cellules.SetData(3, numpy_to_vtkIdTypeArray(d['faces'].astype(np.int64).ravel(), deep=True))
        s.points = vtk.vtkPoints()
        s.maille = vtk.vtkPolyData()
        s.maille.SetPoints(s.points)
        s.maille.SetPolys(cellules)
        s.points.SetData(numpy_to_vtk(s.p, deep=True))
        oriente = vtk.vtkPolyDataNormals()                                           # le maillage donne les triangles dans un sens quelconque
        oriente.SetInputData(s.maille)
        oriente.SplittingOff()
        oriente.ConsistencyOn()
        oriente.AutoOrientNormalsOn()
        oriente.Update()
        s.maille.SetPolys(oriente.GetOutput().GetPolys())
        normales = vtk.vtkPolyDataNormals()
        normales.SetInputData(s.maille)
        normales.SetFeatureAngle(35)
        normales.ConsistencyOff()
        m = vtk.vtkPolyDataMapper()
        m.SetInputConnection(normales.GetOutputPort())
        m.SetLookupTable(table(e['haut']))
        m.SetScalarRange(0, e['haut'] / 100)
        m.InterpolateScalarsBeforeMappingOn()
        a = vtk.vtkActor()
        a.SetMapper(m)
        a.GetProperty().SetAmbient(.45)
        a.GetProperty().SetDiffuse(.62)
        aretes = vtk.vtkFeatureEdges()
        aretes.SetInputData(s.maille)
        aretes.SetFeatureAngle(40)
        aretes.ColoringOff()
        aretes.BoundaryEdgesOff()
        ma = vtk.vtkPolyDataMapper()
        ma.SetInputConnection(aretes.GetOutputPort())
        ma.ScalarVisibilityOff()
        ma.SetResolveCoincidentTopologyToPolygonOffset()
        b = vtk.vtkActor()
        b.SetMapper(ma)
        b.GetProperty().SetColor(*rgb('#52514e'))
        b.GetProperty().SetOpacity(.45)
        s.scene = vtk.vtkRenderer()
        s.scene.SetBackground(*rgb(FOND))
        s.scene.AddActor(a)
        s.scene.AddActor(b)
        s.fleches = [s.fleche(np.array(x, float), np.array(v, float), e) for x, v in e['fleches'](s.p)]
        s.fenetre = vtk.vtkRenderWindow()
        s.fenetre.SetOffScreenRendering(1)
        s.fenetre.SetMultiSamples(8)
        s.fenetre.SetSize(*taille)
        s.fenetre.AddRenderer(s.scene)
        s.charge(0, rendre=False)
        az, el = np.radians(e['vue'])
        c, cible = s.scene.GetActiveCamera(), np.array(e['cible'](s.p))
        c.SetFocalPoint(*cible)
        c.SetPosition(*(cible + 400 * np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])))
        c.SetViewUp(0, 0, 1)
        c.ParallelProjectionOn()
        c.SetParallelScale(e['cadre'])
        s.scene.ResetCameraClippingRange()

    def fleche(s, bout, vers, e):
        """Fleche de 16 mm dont la pointe touche `bout`."""
        vers, t = vers / np.linalg.norm(vers), e.get('fleche', 16)
        src = vtk.vtkArrowSource()
        src.SetTipRadius(.16)
        src.SetShaftRadius(.055)
        src.SetTipLength(.38)
        src.SetTipResolution(24)
        src.SetShaftResolution(16)
        x = vers
        y = np.cross(x, [0, 0, 1] if abs(x[2]) < .9 else [1, 0, 0])
        y /= np.linalg.norm(y)
        m = vtk.vtkMatrix4x4()
        for i in range(3):
            for j, v in enumerate((x, y, np.cross(x, y))): m.SetElement(i, j, v[i] * t)
            m.SetElement(i, 3, (bout - x * t)[i])
        a = vtk.vtkActor()
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputConnection(src.GetOutputPort())
        a.SetMapper(mp)
        a.SetUserMatrix(m)
        a.GetProperty().SetColor(*rgb(FORCE))
        a.GetProperty().LightingOff()
        s.scene.AddActor(a)
        return a

    def charge(s, k, rendre=True):
        s.points.SetData(numpy_to_vtk(s.p + s.u * k * s.grossi, deep=True))
        s.maille.GetPointData().SetScalars(numpy_to_vtk(s.part * k, deep=True))
        s.maille.Modified()
        for f in s.fleches: f.SetVisibility(bool(k > .02))
        if not rendre: return
        s.fenetre.Render()
        g = vtk.vtkWindowToImageFilter()
        g.SetInput(s.fenetre)
        g.ReadFrontBufferOff()
        g.Update()
        i = g.GetOutput()
        w, h, _ = i.GetDimensions()
        return Image.fromarray(vtk_to_numpy(i.GetPointData().GetScalars()).reshape(h, w, -1)[::-1, :, :3].copy())


def nombre(x, n=1): return f'{x:.{n}f}'.replace('.', ',')


def image(nom, vues, k):
    e = ESSAIS[nom]
    im = Image.new('RGB', (L, H), FOND)
    d = ImageDraw.Draw(im)
    d.text((32, 16), e['titre'], ENCRE, police(32, 650))
    d.text((32, 58), e['geste'], GRIS, police(20))
    cols = 1 if len(vues) == 1 else 2
    w, h = L // cols, (H - TETE - PIED) // cols
    for n, (forme, v) in enumerate(vues.items()):
        x, y = n % cols * w, TETE + n // cols * h
        im.paste(v.charge(k), (x, y + NOM))
        d.text((x + 32, y + 8), 'Plateau, identique dans les quatre boîtiers' if cols == 1 else FORMES[forme], ENCRE, police(24, 600))
        t = f'Marge × {nombre(v.marge)}' + (f', creux de {nombre(v.creux)} mm' if nom == 'milieu' else '')
        d.text((x + 32, y + 38), t, GRIS, police(20))
    y = H - PIED + 14
    d.text((32, y), 'Part de la limite du PETG utilisée', ENCRE, police(20, 600))
    r = np.array([rgb(c) for c in RAMPE]) * 255
    for i in range(480): d.line((420 + i, y + 4, 420 + i, y + 24), tuple(int(np.interp(i / 479, np.linspace(0, 1, len(r)), r[:, c])) for c in range(3)))
    for q in (0, .5, 1): d.text((420 + 480 * q, y + 30), f"{nombre(e['haut'] * q, 0 if e['haut'] * q % 1 == 0 else 1)}\xa0%", GRIS, police(18), anchor='ma')
    if any(np.isnan(v.part).any() for v in vues.values()):
        d.rectangle((960, y + 4, 980, y + 24), VIDE)
        d.text((990, y + 2), 'Zone d’appui, non évaluée', GRIS, police(18))
    d.text((32, y + 58), f"Calcul sur des pièces pleines, rien n’est mesuré. Déformation grossie {e['grossi']} fois.", GRIS, police(18))
    return im


def film(nom):
    formes = ['actuel'] if nom == 'usb' else list(FORMES)
    cols = 1 if len(formes) == 1 else 2
    vues = {f: Vue(f, nom, (L // cols, (H - TETE - PIED) // cols - NOM)) for f in formes}
    for f, v in vues.items(): print(f'{nom:7} {f:10} marge × {v.marge:.1f}, déplacement {v.depl:.3f} mm, part {np.nanmax(v.part) * 100:.1f} %')
    haut = max(np.nanmax(v.part) for v in vues.values()) * 100
    assert haut <= ESSAIS[nom]['haut'], f"{nom} : {haut:.1f} % sort de l'échelle"
    pas = [image(nom, vues, (1 - np.cos(np.pi * i / 24)) / 2) for i in range(25)]
    pas[-1].save(ICI/f'img/resistance-{nom}.jpg', quality=88)
    suite = [pas[0]] * 8 + pas + [pas[-1]] * 20 + pas[::-1]
    c = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{L}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '23',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-map_metadata', '-1', str(ICI/f'img/resistance-{nom}.mp4')], stdin=subprocess.PIPE)
    for i in suite * 2: c.stdin.write(i.tobytes())
    c.stdin.close()
    assert c.wait() == 0


milieu = lambda p: (p.min(0) + p.max(0)) / 2
ESSAIS = dict(
    paroi=dict(titre='Fermer ou ouvrir : la paroi du fond', geste='Trois crochets écartent les parois de 0,35 mm.', grossi=12, haut=35, vue=(-62, 42), cadre=52, cible=milieu,
               fleches=lambda p: [((x, y, 7.6), (0, np.sign(y + 28), 0)) for x, y in CROCHETS]),
    levre=dict(titre='Fermer ou ouvrir : la lèvre du couvercle', geste='Vue de dessous. Les mêmes crochets poussent la lèvre vers l’intérieur.', grossi=150, haut=35, vue=(-62, -42), cadre=47, cible=milieu,
               fleches=lambda p: [((x, y, 7), (0, -np.sign(y + 28), 0)) for x, y in CROCHETS]),
    milieu=dict(titre='Appuyer fort au milieu du couvercle', geste='30 N, soit environ 3 kg, avec le pouce.', grossi=6, haut=35, vue=(-62, 32), cadre=40, cible=milieu,
                fleches=lambda p: [((50, -27, p[:, 2].max()), (0, 0, -1))]),
    boot=dict(titre='Appuyer sur BOOT', geste='La languette plie de 0,65 mm.', grossi=6, haut=15, vue=(-62, 38), cadre=26, cible=lambda p: (79, -12, p[:, 2].max()),
              fleches=lambda p: [((79.25, -4.45, p[:, 2].max()), (0, 0, -1))]),
    usb=dict(titre='Pousser sur la prise USB', geste='40 N, soit environ 4 kg, repris par les quatre poteaux de la carte.', grossi=100, haut=15, vue=(-62, 38), cadre=42, cible=milieu,
             fleches=lambda p: [((83, -50, 3.2), (0, 1, 0))]),
)

if __name__ == '__main__':
    for nom in sys.argv[1:] or ESSAIS: film(nom)
