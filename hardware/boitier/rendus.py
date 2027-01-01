"""Images du boitier. Demande Python 3.13 et : pip install bpy==5.3.1

    python3 verifier.py /tmp/volumes && python3 rendus.py /tmp/volumes img
"""
import math
import os
import sys

import bpy
from mathutils import Vector as V

SRC, OUT = map(os.path.abspath, sys.argv[1:3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(nom, hexa, alpha=1., metal=0., rug=.5):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = [(int(hexa[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug; b.inputs['Alpha'].default_value = alpha
    return m


COUL = dict(fond=('#8796a1',), plateau=('#e08a3c',), couvercle=('#a9b6bf',), pcb=('#0b6b45',), composants=('#33363b',), U1=('#a9adb3', 1, .8, .35),
            J1=('#c3c7cc', 1, 1, .3), SW1=('#c9ccd0', 1, .7), SW2=('#c9ccd0', 1, .7), Y1=('#c3c7cc', 1, 1, .3), batterie=('#5b7fb5',), cable=('#2a2c30',),
            vis1=('#ffffff',), vis2=('#ffffff',), vis3=('#ffffff',), vis4=('#ffffff',))
O = {}
for n, c in COUL.items():
    bpy.ops.wm.stl_import(filepath=f'{SRC}/{n}.stl')
    O[n] = o = bpy.context.selected_objects[0]
    o.data.materials.clear(); o.data.materials.append(mat(n, *c))

sol = bpy.data.meshes.new('sol'); sol.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
SOL = bpy.data.objects.new('sol', sol); sc.collection.objects.link(SOL); sol.materials.append(mat('sol', '#f3f1ea', rug=.9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
for p, e, t in (((-80, -180, 220), 260000, 150), ((230, 60, 160), 90000, 120)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size = e, t
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V((50, -25, 0)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 3000
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 800; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; sc.render.use_stamp = False


def vue(nom, cible, dist, azimut, elev, montre, leve={}, coupe=None):
    a, e = math.radians(azimut), math.radians(elev)
    c = V(cible); cam.location = c + dist * V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for n, o in O.items():
        o.hide_render = n not in montre; o.location.z = leve.get(n, 0)
        for m in list(o.modifiers): o.modifiers.remove(m)
        if coupe and n in montre:
            m = o.modifiers.new('coupe', 'BOOLEAN'); m.object = COUTEAU; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    if coupe: COUTEAU.location = coupe
    SOL.location.z = min(min((o.matrix_world @ V(b)).z for b in o.bound_box) + leve.get(n, 0) - o.matrix_world.translation.z for n, o in O.items() if n in montre) - .05
    bpy.context.view_layer.update()
    sc.render.filepath = f'{OUT}/{nom}.jpg'; bpy.ops.render.render(write_still=True)


bpy.ops.mesh.primitive_cube_add(size=400); COUTEAU = bpy.context.object; COUTEAU.hide_render = True
CARTE = {'pcb', 'composants', 'U1', 'J1', 'SW1', 'SW2', 'Y1'}; VIS = {'vis1', 'vis2', 'vis3', 'vis4'}
VUES = {
    'ferme': lambda: vue('ferme', (50, -28, 0), 260, -62, 38, {'fond', 'couvercle', 'cable'} | CARTE),
    'eclate': lambda: vue('eclate', (50, -28, 38), 430, -62, 24, set(O) - {'cable'},
                          {'batterie': 14, 'plateau': 34, **{n: 48 for n in CARTE}, **{n: 62 for n in VIS}, 'couvercle': 82}),
    'ouvert': lambda: vue('ouvert', (50, -28, 0), 250, -70, 62, set(O) - {'couvercle', 'cable'}),
    'coupe-usb': lambda: vue('coupe-usb', (83, -34, -2), 170, 0, 6, set(O), coupe=(b_x + 200, 0, 0)),
    'coupe-batterie': lambda: vue('coupe-batterie', (50, -25, -2), 215, -90, 8, set(O) - {'cable'}, coupe=(0, -4.4 - 200, 0)),
    'dessous-couvercle': lambda: vue('dessous-couvercle', (50, 28, 0), 270, -62, 48, {'couvercle'}),
}
b_x = 83.05
for n in sys.argv[3:] or VUES:
    if n == 'dessous-couvercle': O['couvercle'].rotation_euler.x = math.pi; bpy.context.view_layer.update()
    VUES[n]()
    O['couvercle'].rotation_euler.x = 0; bpy.context.view_layer.update()
