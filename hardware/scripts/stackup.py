"""Empilage publié par JLCPCB, profil JLC04161H-7628.
https://jlcpcb.com/impedance — épaisseurs en mm, hors masque.
"""
from pathlib import Path

STACK = '''(stackup
 (layer "F.SilkS" (type "Top Silk Screen"))
 (layer "F.Paste" (type "Top Solder Paste"))
 (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
 (layer "F.Cu" (type "copper") (thickness 0.035))
 (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4))
 (layer "In1.Cu" (type "copper") (thickness 0.0152))
 (layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4"))
 (layer "In2.Cu" (type "copper") (thickness 0.0152))
 (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4))
 (layer "B.Cu" (type "copper") (thickness 0.035))
 (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
 (layer "B.Paste" (type "Bottom Solder Paste"))
 (layer "B.SilkS" (type "Bottom Silk Screen"))
 (copper_finish "ENIG")
 (dielectric_constraints yes)
)'''

def apply(path):
    # La création du stackup n'est pas exposée par le module SWIG de KiCad 9.
    path = Path(path)
    text = path.read_text()
    if text.count('(setup\n') != 1 or '(stackup' in text:
        raise ValueError('Structure KiCad inattendue pour le stackup')
    path.write_text(text.replace('(setup\n', '(setup\n' + STACK + '\n'))
