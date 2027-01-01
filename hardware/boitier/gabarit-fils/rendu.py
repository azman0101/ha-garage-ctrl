"""Images du gabarit. Demande Python 3.13 et : pip install bpy==5.3.1. Lancer depuis ce dossier :

    python3 gabarit_fils.py --volumes /tmp/gabarit && python3 rendu.py /tmp/gabarit .
"""
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
COULEURS = dict(fond=('#8796a1',), plateau=('#e08a3c',), couvercle=('#a9b6bf',), carte=('#0b6b45',), batterie=('#5b7fb5',), pige=('#c9b458',))
code = (ICI.parent/'rendus.py').read_text().split('bpy.ops.mesh.primitive_cube_add')[0]
a, z = code.index('COUL = dict('), code.index('O = {}')
exec(code[:a] + 'COUL = COULEURS\n' + code[z:])                                  # meme scene et memes lumieres que le boitier
COUTEAU = None
vue('eclate', (69, -28, 34), 380, -62, 26, set(O) - {'pige'}, {'batterie': 20, 'plateau': 40, 'carte': 54, 'couvercle': 84})
vue('poche', (64, -46, 0), 190, -75, 52, {'fond', 'plateau', 'carte', 'batterie'})
