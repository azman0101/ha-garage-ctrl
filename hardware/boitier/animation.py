"""Film du montage, 20 s. Demande Python 3.13, `pip install bpy==5.3.1 numpy` et ffmpeg. Fils dessines pour illustrer : leur mouvement n'est pas controle.

    python3 verifier.py /tmp/volumes && python3 montage.py /tmp/volumes/fils.npz
    python3 animation.py /tmp/volumes /tmp/images [debut fin] && ffmpeg -framerate 10 -i /tmp/images/%04d.png -c:v libx264 -crf 24 -pix_fmt yuv420p -movflags +faststart img/montage.mp4
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ouverture import PIVOT, ouverture

SRC, IMG = sys.argv[1:3]
BORNES = [int(x) for x in sys.argv[3:5]] or None
code = (pathlib.Path(__file__).parent/'rendus.py').read_text().split("bpy.ops.mesh.primitive_cube_add")[0]
sys.argv = ['rendus.py', SRC, IMG]
exec(code)                                                                       # meme scene, memes matieres que les images fixes

IPS = 10
d = np.load(f'{SRC}/fils.npz')
LEVE = float(d['hauteurs'][-1])
CARTE = ['pcb', 'composants', 'U1', 'J1', 'SW1', 'SW2', 'Y1', 'plateau', 'vis1', 'vis2', 'vis3', 'vis4']
fiche_m = mat('fiche', '#f4f1e6')
bpy.ops.mesh.primitive_cube_add(size=1)
FICHE = bpy.context.object; FICHE.scale = (6, 8.6, 4.6); FICHE.data.materials.append(fiche_m)
FILS = []
for c, hexa in ((-1, '#c62828'), (1, '#1c1c1c')):                                # + a gauche, - a droite
    cu = bpy.data.curves.new('fil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .65; cu.bevel_resolution = 3; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(d['fils'].shape[1] - 1)
    o = bpy.data.objects.new('fil', cu); sc.collection.objects.link(o); cu.materials.append(mat(f'fil{c}', hexa)); FILS.append((c, s))

txt = bpy.data.curves.new('titre', 'FONT'); TITRE = bpy.data.objects.new('titre', txt); sc.collection.objects.link(TITRE)
for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
    if pathlib.Path(p).exists(): txt.font = bpy.data.fonts.load(p); break
m = bpy.data.materials.new('encre'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.02, .03, .05, 1); so = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], so.inputs[0])
txt.materials.append(m); txt.size = .031; txt.align_x = 'CENTER'; TITRE.parent = cam; TITRE.location = (0, -.215, -1); TITRE.visible_shadow = False


def doux(t, a, b):
    """0 avant a, 1 apres b, sans a-coup."""
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


TITRES = [(0, '1. Poser la batterie dans le fond, fils vers l’encoche'), (3, '2. Tenir la carte au-dessus : 75 mm de fil au moins'),
          (5.5, '3. Enfoncer la fiche dans J2 : rouge (+) à gauche'), (8, '4. Descendre la carte : les fils se rangent devant'),
          (11, '5. Poser le couvercle bien droit'), (13.5, '6. Appuyer jusqu’au clic, environ 10 kg à deux mains'),
          (16, 'Ouvrir : tournevis plat dans l’encoche, un côté puis l’autre')]
DUREE = 20


def image(t):
    for o in O.values(): o.hide_render, o.rotation_euler, o.location = False, (0, 0, 0), (0, 0, 0)
    O['cable'].hide_render = True
    O['batterie'].location.z = 60 * (1 - doux(t, .5, 2.5))
    h = LEVE * (1 - doux(t, 8, 10.5))
    entree = 90 * (1 - doux(t, 3, 4.8))
    for n in CARTE: O[n].location.z = h + entree; O[n].hide_render = t < 3
    # fiche : approche par le bord, puis enfoncee
    recul = 13 * (1 - doux(t, 5.7, 7))
    i = min(len(d['hauteurs']) - 1, h)
    a, b = int(i), min(int(i) + 1, len(d['hauteurs']) - 1)
    f = d['fils'][a] * (1 - i + a) + d['fils'][b] * (i - a)
    u = np.linspace(0, 1, len(f))[:, None]
    lev = 1 - doux(t, 3.2, 4.8)                                                  # avant : fils couches sur le bord du fond
    f = f + np.array([0, -recul, 0]) * u ** 2 + np.array([0, -6, -22]) * lev * u ** 2
    FICHE.location = f[-1] + [0, 3.9, 0]
    pente = math.radians(-35) * lev; FICHE.rotation_euler = (pente, 0, 0)
    for o in (FICHE, *(x for x in bpy.data.objects if x.name.startswith('fil') and x.type == 'CURVE')):
        o.location.z = (FICHE.location.z if o is FICHE else 0) + (O['batterie'].location.z if t < 3 else 0)
    for c, s in FILS:
        for p, q in zip(s.points, f): p.co = (q[0] + c * (.75 + .25 * 1), q[1], q[2], 1)
    zc = 75 * (1 - doux(t, 11, 13.2)) + 4 * doux(t, 10.9, 11) * (1 - doux(t, 14, 14.7))
    c = O['couvercle']; c.hide_render = t < 11
    angle, levee = ouverture(t)
    c.rotation_euler.y = -math.radians(angle)                                    # le cote droit monte ; pivot sur l'arete de la paroi opposee
    pivot = V(PIVOT); c.location = V((0, 0, zc)) + pivot - c.rotation_euler.to_matrix() @ pivot
    c.location.z += levee
    az, el = math.radians(-66 + 8 * math.sin(t / DUREE * math.tau)), math.radians(40 if t < 10 else 40 - 12 * doux(t, 10, 12))
    cible = V((50, -32, 2 + 10 * (1 - doux(t, 12, 14))))
    dist = 330 - 25 * doux(t, 5, 6) + 25 * doux(t, 10.5, 11.5)
    cam.location = cible + dist * V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    cam.rotation_euler = (cible - cam.location).to_track_quat('-Z', 'Y').to_euler()
    txt.body = [x for a, x in TITRES if t >= a][-1]
    SOL.location.z = min((O['fond'].matrix_world @ V(b)).z for b in O['fond'].bound_box) - .05


cam.data.lens, cam.data.clip_start = 50, .05
TITRE.scale = (1, 1, 1)
sc.cycles.samples = 8; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = 960, 640
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_persistent_data = True
a, b = BORNES or (0, DUREE * IPS)
for k in range(a, b):
    image(k / IPS); bpy.context.view_layer.update()
    sc.render.filepath = f'{IMG}/{k:04d}.png'; bpy.ops.render.render(write_still=True)
