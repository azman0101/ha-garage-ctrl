"""Images du boitier. Demande Python 3.13 et : pip install bpy==5.3.1

    python3 verifier.py /tmp/volumes && python3 rendus.py /tmp/volumes img [vue...]
"""
import math
import os
import sys

import bpy
from mathutils import Vector as V

SRC, OUT = map(os.path.abspath, sys.argv[1:3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(nom, hexa, metal=0., rug=.5):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[(int(hexa[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], 1)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    return m


COUL = dict(fond=('#8796a1',), couvercle=('#c3ced6',), pcb=('#0b6b45',), composants=('#33363b',), U1=('#a9adb3', .8, .35), J1=('#c3c7cc', 1, .3),
            SW1=('#c9ccd0', .7), SW2=('#c9ccd0', .7), Y1=('#c3c7cc', 1, .3), cable=('#2a2c30',), gabarit=('#e08a3c',))
O = {}
for n, c in COUL.items():
    bpy.ops.wm.stl_import(filepath=f'{SRC}/{n}.stl')
    O[n] = o = bpy.context.selected_objects[0]; o.data.materials.clear(); o.data.materials.append(mat(n, *c))

plan = bpy.data.meshes.new('sol'); plan.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
SOL = bpy.data.objects.new('sol', plan); sc.collection.objects.link(SOL); plan.materials.append(mat('sol', '#f3f1ea', rug=.9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; f = w.node_tree.nodes['Background'].inputs; f[0].default_value = (1, 1, 1, 1); f[1].default_value = .45
for p, e, t in (((-80, -180, 220), 260000, 150), ((230, 60, 160), 90000, 120)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size = e, t
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V((50, -25, 0)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 3000
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 800; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; sc.render.use_stamp = False

CARTE = {'pcb', 'composants', 'U1', 'J1', 'SW1', 'SW2', 'Y1'}; BOITE = {'fond', 'couvercle'}
VUES = {                         # cible, distance, azimut, elevation, pieces, pieces levees, tourne
    'ferme': ((50, -22, 0), 290, 62, 36, BOITE | {'cable'}, {}, 0),
    'eclate': ((50, -25, 24), 330, -62, 26, BOITE | CARTE, {n: 26 for n in CARTE} | {'couvercle': 58}, 0),
    'ouvert': ((50, -25, 0), 270, -80, 62, {'fond'} | CARTE, {}, 0),
    'dessous-couvercle': ((50, 25, -4), 270, -62, 42, {'couvercle'}, {}, math.pi),
    'dos': ((50, 25, 0), 270, -62, 48, BOITE, {}, math.pi),
    'gabarit': ((70, -22, 0), 210, -62, 42, {'gabarit'}, {}, 0),
}
for nom in sys.argv[3:] or VUES:
    cible, dist, az, el, montre, leve, tour = VUES[nom]; a, e, c = math.radians(az), math.radians(el), V(cible)
    cam.location = c + dist * V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for n, o in O.items(): o.hide_render = n not in montre; o.location.z = leve.get(n, 0); o.rotation_euler.x = tour
    bpy.context.view_layer.update()
    SOL.location.z = min((O[n].matrix_world @ V(q)).z for n in montre for q in O[n].bound_box) - .05
    sc.render.filepath = f'{OUT}/{nom}.jpg'; bpy.ops.render.render(write_still=True)
