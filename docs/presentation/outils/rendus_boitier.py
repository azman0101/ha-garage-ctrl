"""Images de la vidéo du boîtier (boitier.py les assemble). Demande Python 3.13 et : pip install bpy==5.3.1 numpy

    for f in actuel galet bloc technique; do FORME=$f python3 boitier.py; FORME=$f python3 verifier.py V/$f; done   # dans hardware/boitier
    FORME=galet python3 montage.py V/galet/fils.npz
    python3 rendus_boitier.py V sortie [plan ...]     # une image déjà rendue est gardée

Les scènes viennent de looks.py et animation.py : mêmes volumes, mêmes matières que la doc G.
"""
import json
import math
import os
import sys
from pathlib import Path

B = Path(__file__).resolve().parents[3]/'hardware'/'boitier'
sys.path.insert(0, str(B))
V_, OUT = (str(Path(x).resolve()) for x in sys.argv[1:3])
L, H, IPS = 840, 720, 12
TOURS = 60                                      # images d'un tour, 5 s
os.environ['FORME'] = 'galet'                   # pivot du couvercle, dans ouverture.py
import looks                                    # noqa: E402


def doux(u):
    return u*u*(3-2*u)


def regler(echantillons):
    r = looks.sc.render
    r.resolution_x, r.resolution_y, r.use_persistent_data = L, H, True
    looks.sc.cycles.samples, looks.sc.cycles.max_bounces = echantillons, 4


def absent(f):
    Path(f).parent.mkdir(parents=True, exist_ok=True)
    return not Path(f).exists()


def tour(forme):
    """La caméra passe du petit côté gauche à l'angle commun des quatre allures."""
    tout = looks.preparer(V_, forme, OUT); regler(8)
    for k in range(TOURS):
        f = f'{OUT}/{forme}/{k:04d}.jpg'
        if absent(f): looks.prise(f, (50, -30, -5), 285, -140+82*doux(k/(TOURS-1)), 30+6*k/(TOURS-1), tout)


def interieur():
    """Le galet s'ouvre : couvercle, carte, plateau, batterie."""
    tout = looks.preparer(V_, 'galet', OUT); regler(12)
    O, n = looks.O, 48
    carte = {'pcb', 'composants', 'U1', 'J1', 'SW1', 'SW2', 'Y1'}; vis = {'vis1', 'vis2', 'vis3', 'vis4'}
    haut = {'batterie': 14, 'plateau': 38, **{x: 54 for x in carte}, **{x: 68 for x in vis}, 'couvercle': 88}
    for k in range(n):
        u = doux(k/(n-1))
        for x, z in haut.items(): O[x].location.z = z*u
        f = f'{OUT}/interieur/{k:04d}.jpg'
        if absent(f): looks.prise(f, (50, -28, -3+40*u), 285+165*u, -60, 32-8*u, {'fond', *haut})


def fixes():
    tout = looks.preparer(V_, 'galet', OUT); regler(48)
    if absent(f'{OUT}/dessous.jpg'): looks.SOL.hide_render = True; looks.prise(f'{OUT}/dessous.jpg', (50, -30, -5), 290, -62, -42, tout-{'lueur'})
    looks.SOL.hide_render = False
    if absent(f'{OUT}/reperes.json'): looks.prise(f'{OUT}/dessus.jpg', (68, -28, 10), 190, -80, 52, tout)
    from bpy_extras.object_utils import world_to_camera_view
    sys.path.insert(0, str(B))
    import re
    carte = (B.parent/'garage-gateway.kicad_pcb').read_text(); p = {}
    for bloc in re.split(r'\n\t\(footprint ', carte)[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', bloc)[1]; at = re.search(r'\n\t\t\(at ([\d.-]+) ([\d.-]+)', bloc); p[ref] = (float(at[1]), -float(at[2]))
    looks.bpy.context.view_layer.update()
    z = max(v.co.z for v in looks.O['couvercle'].data.vertices); rep = {}
    for nom, (x, y, h) in {'BOOT': (p['SW2'][0], p['SW2'][1]-8, z), 'RESET': (*p['SW1'], z), 'D1': (*p['D1'], z), 'D2': (*p['D2'], z), 'USB': (p['J1'][0], -67, 3.2)}.items():
        q = world_to_camera_view(looks.sc, looks.cam, looks.V((x, y, h))); rep[nom] = [round(q.x*L), round((1-q.y)*H)]
    json.dump(rep, open(f'{OUT}/reperes.json', 'w')); print(rep)


def coupes():
    """Boîtier actuel : coupe de la batterie, puis ouvert, vu du côté de la bosse."""
    sys.argv = ['rendus.py', f'{V_}/actuel', OUT, 'aucune']
    code = (B/'rendus.py').read_text().split('for n in sys.argv[3:] or VUES:')[0]
    exec(code, g := {'__name__': 'coupes'}); looks.sc = g['sc']; regler(48); O, CARTE = g['O'], g['CARTE']
    g['vue']('coupe', (56, -25, 1), 185, -90, 10, set(O)-{'cable'}, coupe=(0, -204.4, 0))
    g['vue']('ouvert', (54, -32, 0), 265, -78, 52, set(O)-{'couvercle', 'cable'})


def impression():
    """Fichiers STL, dans le sens où ils s'impriment."""
    looks.preparer(V_, 'galet', OUT); regler(48); bpy = looks.bpy
    for o in looks.O.values(): o.hide_render = True
    def poser(nom, x, y, teinte):
        bpy.ops.wm.stl_import(filepath=str(B/('galet' if nom != 'gabarit' else '.')/f'{nom}.stl')); o = bpy.context.selected_objects[0]
        b = [looks.V(c) for c in o.bound_box]; cx, cy = (min(c[i] for c in b)/2+max(c[i] for c in b)/2 for i in (0, 1)); z = min(c.z for c in b)
        o.location = (x-cx, y-cy, -z); o.data.materials.clear(); o.data.materials.append(looks.mat(nom, teinte, rug=.5)); return o
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -1.5)); lit = bpy.context.object; lit.scale = (250, 210, 3); lit.data.materials.append(looks.mat('lit', '#30363a', rug=.7))
    def vue(nom, cible, dist, az, el):
        a, h = math.radians(az), math.radians(el); c = looks.V(cible)
        looks.cam.location = c+dist*looks.V((math.cos(h)*math.cos(a), math.cos(h)*math.sin(a), math.sin(h)))
        looks.cam.rotation_euler = (c-looks.cam.location).to_track_quat('-Z', 'Y').to_euler(); looks.SOL.location.z = -3.1
        looks.sc.render.filepath = f'{OUT}/{nom}.jpg'; bpy.ops.render.render(write_still=True)
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']: l.location.x -= 50; l.location.y += 25
    g = poser('gabarit', 0, 0, '#e08a3c'); vue('gabarit', (0, 0, 2), 190, -60, 42); g.hide_render = True
    poser('fond', -58, 42, '#efece4'); poser('couvercle', -58, -48, '#efece4'); poser('plateau', 62, 0, '#e08a3c'); vue('pieces', (0, 0, 5), 430, -65, 46)


def montage():
    """Mêmes mouvements que animation.py, sur le galet, à 12 images par seconde."""
    sys.argv = ['animation.py', f'{V_}/galet', OUT]
    code = (B/'animation.py').read_text().split('cam.data.lens, cam.data.clip_start')[0]
    exec(code, g := {'__name__': 'montage', '__file__': str(B/'animation.py')}); looks.sc = g['sc']; regler(8); g['TITRE'].hide_render = True
    for n, c in zip(('fond', 'couvercle'), looks.TEINTES['galet']): g['O'][n].data.materials.clear(); g['O'][n].data.materials.append(g['mat'](n, c, rug=.42))
    for k in range(g['DUREE']*IPS):
        f = f'{OUT}/montage/{k:04d}.jpg'
        if absent(f): g['image'](k/IPS); g['bpy'].context.view_layer.update(); g['sc'].render.filepath = f; g['bpy'].ops.render.render(write_still=True)


PLANS = {'fixes': fixes, 'coupes': coupes, 'impression': impression, 'interieur': interieur, **{f: lambda f=f: tour(f) for f in ('galet', 'actuel', 'bloc', 'technique')}, 'montage': montage}
for n in sys.argv[3:] or PLANS: PLANS[n]()
