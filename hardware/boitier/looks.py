"""Trois allures sous le meme angle. Demande Python 3.13 et : pip install bpy==5.3.1

    for f in galet bloc technique; do FORME=$f python3 boitier.py; FORME=$f python3 verifier.py /tmp/$f; done
    python3 looks.py /tmp img [nom ...]
"""
import pathlib
import sys

D, OUT = sys.argv[1:3]
VUES = sys.argv[3:] or ['galet', 'bloc', 'technique', 'galet-face', 'galet-dessous']
code = (pathlib.Path(__file__).parent/'rendus.py').read_text().split("bpy.ops.mesh.primitive_cube_add")[0]
TEINTES = {'galet': ('#efece4', '#efece4'), 'bloc': ('#3c4248', '#eef0f1'), 'technique': ('#5a646c', '#d5dade')}
for nom in VUES:
    forme = nom.split('-')[0]
    sys.argv = ['rendus.py', f'{D}/{forme}', OUT]
    exec(code)
    for n, c in zip(('fond', 'couvercle'), TEINTES[forme]):
        O[n].data.materials.clear(); O[n].data.materials.append(mat(n, c, rug=.42))
    SOL.scale = (12, 12, 1)
    zmin = min(v.co.z for v in O['fond'].data.vertices)
    haut = max(v.co.z for v in O['couvercle'].data.vertices)
    xs = [v.co.x for v in O['fond'].data.vertices]
    g0, g1 = min(xs), max(xs)
    for x in (g0 + 13, g1 - 13):
        for y in (-48 if forme == 'technique' else -54.5, -4):
            bpy.ops.mesh.primitive_cylinder_add(radius=5, depth=3, location=(x, y, zmin + .8 - 1.5)); p = bpy.context.object
            p.name = 'patin'; p.data.materials.append(mat('patin', '#55585c', rug=.9)); O[f'patin{x:.0f}{y:.0f}'] = p
    m = bpy.data.materials.new('led'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value, e.inputs[1].default_value = (1, .12, .06, 1), 1.3
    t, mix, so = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeOutputMaterial')
    geo, grad, pente = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexGradient'), nt.nodes.new('ShaderNodeValToRGB')
    grad.gradient_type = 'SPHERICAL'; pente.color_ramp.elements[1].position = .7
    nt.links.new(geo.outputs['Object'], grad.inputs[0]); nt.links.new(grad.outputs[1], pente.inputs[0]); nt.links.new(pente.outputs[0], mix.inputs[0])
    nt.links.new(t.outputs[0], mix.inputs[1]); nt.links.new(e.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], so.inputs[0])
    bpy.ops.mesh.primitive_circle_add(radius=1, fill_type='NGON', location=(73.8, -26.6, haut + .02)); l = bpy.context.object
    l.scale = (3, 3, 1); l.data.materials.append(m); O['lueur'] = l                 # statut allume, tel que calcule a travers 0,6 mm
    tout = {n for n in O if n.startswith('patin')} | {'fond', 'couvercle', 'pcb', 'J1', 'composants', 'lueur'}
    positions = {n: o.location.copy() for n, o in O.items()}
    def prise(nom, cible, dist, az, el, montre):
        a, h = math.radians(az), math.radians(el); c = V(cible)
        cam.location = c + dist * V((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        for n, o in O.items(): o.hide_render = n not in montre
        SOL.location.z = zmin - 2.25
        sc.render.filepath = f'{OUT}/{nom}.jpg'; bpy.ops.render.render(write_still=True)
    if nom.endswith('face'): prise(nom, (50, -30, -3), 250, -90, 14, tout | {'cable'})
    elif nom.endswith('dessous'):
        SOL.hide_render = True; prise(nom, (50, -30, -5), 270, -62, -42, tout - {'lueur'})
    else: prise('look-' + nom, (50, -30, -3), 265, -58, 36, tout)
