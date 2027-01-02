#!/usr/bin/env python3
"""Perte de chaque placement par rapport au conseil d'Espressif, d'apres resultats.json. Code de retour 1 si une limite est depassee.

Hypothese : le circuit interne du module est adapte a ce placement conseille. Perte = desadaptation + rendement."""
import json, pathlib, sys
import numpy as np
import simuler as s
R = json.loads((pathlib.Path(__file__).resolve().parent/'resultats.json').read_text()); MAX = 2.0
Z = lambda n: np.interp(np.arange(2400, 2485), R[n]['f_MHz'], R[n]['R'])+1j*np.interp(np.arange(2400, 2485), R[n]['f_MHz'], R[n]['X'])
def perte(n, ref='conseil'):
    """dB, au pire de 2400 a 2484 MHz."""
    z, r = Z(n), Z(ref); m = 1-abs((z-r)/(z+r.conj()))**2; e = np.interp(np.arange(2400, 2485), (2405, 2442, 2480), np.array(R[n]['rendement'])/R[ref]['rendement'])
    return float(-10*np.log10((m*e).min()))
if __name__ == '__main__':
    d = R['dipole']; x = np.array(d['X']); i = np.where(np.diff(np.sign(x)) > 0)[0][0]; ko = not 2420 < d['f_MHz'][i] < 2600
    print(f"dipôle témoin : résonance vers {d['f_MHz'][i]} MHz (théorie 2 516 à 2 570)")
    for n, (t, _) in s.CAS.items():
        p = perte(n, 'conseil-fin' if n.endswith('-fin') else 'conseil'); z = Z(n)[42]; print(f'{n:22} {z.real:5.1f}{z.imag:+6.1f}j ohm  perte {p:4.1f} dB   {t}')
    for n in ('decoupee-boitier', 'complet'): ko |= perte(n) > MAX
    print('limite :', MAX, 'dB, carte découpée', 'ECHEC' if ko else 'ok'); sys.exit(bool(ko))
