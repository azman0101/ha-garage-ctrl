#!/usr/bin/env python3
"""Faux OWON XDM1041, pour essayer mesures.py sans matériel (Mac ou Linux).

    python3 simulateur.py        affiche un port, à donner à : python3 mesures.py lire --port …

Puis taper : VOLT 3.3 | CURR 0.000182 | RES 1000 | RES ouvert | muet | parle | debranche
Les réponses suivent la liste de commandes de TheHWcave. Celle des pointes en l'air est supposée.
"""
import argparse
import os
import select
import sys
import threading
import tty


class Faux:
    def __init__(self, fonction='VOLT', valeur=3.3):
        self.fonction, self.valeur, self.muet, self.bruit = fonction, valeur, False, 0.0
        self.recu, self._n = [], 0
        self.maitre, esclave = os.openpty()
        tty.setraw(esclave)
        self.port, self._esclave = os.ttyname(esclave), esclave
        self._fin = threading.Event()
        self._fil = threading.Thread(target=self._servir, daemon=True)
        self._fil.start()

    def repondre(self, c):
        if c == '*IDN?': return 'OWON,XDM1041,00000000,V0.0.0,0'
        if c == 'FUNC1?': return f'"{self.fonction}"'
        if c == 'MEAS1?':
            self._n += 1
            return self.valeur if isinstance(self.valeur, str) else f'{self.valeur + self.bruit * (-1) ** self._n:E}'

    def _servir(self):
        tampon = b''
        while not self._fin.is_set():
            try:
                if not select.select([self.maitre], [], [], 0.05)[0]: continue
                tampon += os.read(self.maitre, 256)
                while b'\n' in tampon:
                    ligne, tampon = tampon.split(b'\n', 1)
                    self.recu.append(ligne.decode().strip())
                    r = self.repondre(self.recu[-1])
                    if r is not None and not self.muet: os.write(self.maitre, r.encode('latin-1') + b'\r\n')
            except OSError:
                return

    def debrancher(self):
        if self._fin.is_set(): return
        self._fin.set()
        self._fil.join()
        os.close(self._esclave)
        os.close(self.maitre)


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    f = Faux()
    print(f'Multimètre simulé. Dans une autre fenêtre :\n  python3 mesures.py lire --port {f.port}', flush=True)
    for mot in sys.stdin:
        mot = mot.split()
        if not mot: continue
        if mot[0] in ('muet', 'parle'): f.muet = mot[0] == 'muet'
        elif mot[0] == 'debranche': break
        elif len(mot) >= 2:
            f.fonction = ' '.join(mot[:-1]).upper()
            f.valeur = '1.000000E+09' if mot[-1] == 'ouvert' else float(mot[-1].replace(',', '.'))
    f.debrancher()
