#!/usr/bin/env python3
"""Appairage complet sur PC : reseau.py <-> « port USB » <-> protocol.h et OpenThread <-> routeur Thread, radio simulee.

    cmake -GNinja -S test/thread -B build -DOPENTHREAD=<sources d'OpenThread> && ninja -C build carte routeur
    python3 test/thread/test_appairage.py build

Les reseaux sont fictifs et tires au hasard. Rien n'est mesure sur une vraie carte.
"""
import os
import pathlib
import pty
import re
import select
import subprocess as sp
import sys
import tempfile
import threading
import time
import tty
import zlib

B = pathlib.Path(sys.argv[1]).resolve()
OUTIL = pathlib.Path(__file__).resolve().parents[2]/'reseau.py'
T = tempfile.TemporaryDirectory()
ENV = os.environ | {'PORT_OFFSET': str(os.getpid() % 400)}
tout, echecs = [], 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte, flush=True)


class Routeur:
    def __init__(self, n):
        self.p = sp.Popen([B/'routeur', str(n)], stdin=sp.PIPE, stdout=sp.PIPE, text=True, cwd=T.name, env=ENV)
        self.lignes = []
        threading.Thread(target=lambda: self.lignes.extend(iter(self.p.stdout.readline, '')), daemon=True).start()
        attendre(lambda: any('leader' in l for l in self.lignes), 20)
        self.code = next(l.split()[1] for l in self.lignes if l.startswith('RESEAU'))

    def enfants(self): return int([l for l in self.lignes if l.startswith('ENFANTS')][-1].split()[1])
    def changements(self): return [l.split()[1] for l in self.lignes if l.startswith('CHANGE') and l.split()[1] != self.code]
    def stop(self): self.p.stdin.close(); self.p.wait(5)


class Carte:
    """Relance la carte a chaque redemarrage. Sa memoire est un fichier, comme la flash."""
    def __init__(self, n):
        self.n, self.fin, self.demarrages = n, False, 0
        self.usb, ordi = pty.openpty()
        tty.setraw(ordi)
        self.ordi, self.port = ordi, os.ttyname(ordi)
        threading.Thread(target=self._vie, daemon=True).start()

    def _vie(self):
        while not self.fin:
            self.demarrages += 1
            self.p = sp.Popen([B/'carte', str(self.n)], stdin=self.usb, stdout=self.usb, cwd=T.name, env=ENV)
            self.sortie = self.p.wait()
            if self.sortie not in (3, -9): return

    def coupure(self): self.p.kill(); time.sleep(.5)
    def stop(self): self.fin = True; self.p.kill()


def attendre(f, s):
    fin = time.monotonic() + s
    while time.monotonic() < fin:
        if f(): return True
        time.sleep(.1)
    return False


def outil(carte, *args, saisie='', attente=40, script=OUTIL):
    """Lance reseau.py, ou portes.py, dans un vrai terminal : (code de retour, tout ce qui s'affiche)."""
    pid, fd = pty.fork()
    if not pid: os.execv(sys.executable, [sys.executable, str(script), '--port', carte.port, *(['--attente', str(attente)] if script == OUTIL else []), *args])
    a_dire, lu = [saisie] if isinstance(saisie, str) else list(saisie), 0
    vu, fin = b'', time.monotonic() + attente + 30
    while time.monotonic() < fin:
        if select.select([fd], [], [], .2)[0]:
            try: d = os.read(fd, 4096)
            except OSError: break
            if not d: break
            vu += d
        if a_dire and a_dire[0] and any(x in vu[lu:] for x in (b'Entr', b'[o/N]', b'pas) :')):
            time.sleep(.2)
            lu = len(vu)
            os.write(fd, a_dire.pop(0).encode() + b'\n')
    texte = vu.decode(errors='replace')
    tout.append(texte)
    return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), texte


def brut(carte, ligne):
    """Envoie une ligne sans passer par les controles de l'outil."""
    import serial
    with serial.Serial(carte.port, timeout=3) as s:
        s.write(b'\n' + ligne.encode() + b'\n')
        r = s.read_until(b'!THREAD ') + s.read_until(b'\n')
    tout.append(r.decode(errors='replace'))
    return r.split(b'!THREAD ')[-1].strip().decode()


def roles(carte):
    """Journal de la carte pendant les 3 s qui suivent un redemarrage."""
    import serial
    with serial.Serial(carte.port, timeout=3) as s:
        carte.coupure()
        return s.read(4096).decode(errors='replace')


def ordre(code): return f'!THREAD SET {code} {zlib.crc32(bytes.fromhex(code)):08x}'


def detection():
    """Recherche du port USB : seule la prise native d'Espressif compte."""
    sys.path.insert(0, str(OUTIL.parent))
    import reseau
    from types import SimpleNamespace as N
    autre, carte1, carte2 = N(device='/dev/a', vid=0x10C4, pid=0xEA60), N(device='/dev/b', vid=0x303A, pid=0x1001), N(device='/dev/c', vid=0x303A, pid=0x1001)
    def essai(*ports):
        reseau.list_ports = N(comports=lambda: ports)
        try: return reseau.trouver_port()
        except SystemExit as e: return str(e)
    dit(essai(autre, carte1) == '/dev/b' and 'introuvable' in essai(autre) and 'plusieurs' in essai(carte1, carte2), 'port USB trouvé seul, prise « UART » ignorée')


detection()
a, b = Routeur(1), Routeur(2)
c = Carte(3)
try:
    time.sleep(1)
    r, t = outil(c, '--etat')
    dit(r == 0 and 'aucun réseau' in t, 'carte neuve : aucun réseau')
    dit('disabled' in roles(c) and 'detached' not in roles(c), 'carte neuve : radio coupée, aucune recherche')

    r, t = outil(c, saisie=a.code)
    dit(r == 0 and 'Terminé' in t and a.enfants() == 1, 'premier appairage : la carte rejoint le routeur A')
    dit(attendre(lambda: 'connectée' in outil(c, '--etat')[1], 5), 'état : connectée')

    c.coupure()
    dit(attendre(lambda: 'connected' in brut(c, '!THREAD STATE'), 30), 'après une coupure de courant : elle retrouve le réseau seule')

    for nom, l, voulu in (
            ('caractère modifié', ordre(b.code).replace(b.code[:60], b.code[:59] + ('1' if b.code[59] != '1' else '2')), 'ERR transfer'),
            ('ligne coupée', ordre(b.code)[:-20], 'ERR transfer'), ('code impair', '!THREAD SET abc 00000000', 'ERR transfer'),
            ('code trop long', ordre('00' * 255), 'ERR transfer'), ('réseau incomplet', ordre(b.code[:20]), 'ERR invalid'),
            ('ordre inconnu', '!THREAD SHOW', 'ERR command')):
        if nom == 'code trop long':                            # plus long que la memoire de ligne : ignore en entier
            brut_ok = brut(c, l + '00' * 50 + '\n!THREAD STATE').startswith('STATE')
            dit(brut_ok, f'{nom} : ligne ignorée')
        else:
            dit(brut(c, l) == voulu, f'{nom} : refusé')
    dit(brut(c, '!THREAD STATE') == 'STATE connected', 'après ces refus : réseau A toujours en place')

    # Redemarrage lent : sans couper Thread d'abord, la carte enverrait a A le reseau B, plus recent.
    c.coupure(); ENV['DELAI_REDEMARRAGE'] = '9000'; c.coupure()
    dit(attendre(lambda: 'connected' in brut(c, '!THREAD STATE'), 30), 'encore reliée à A')
    del ENV['DELAI_REDEMARRAGE']; n = c.demarrages
    r, t = outil(c, saisie=' '.join(re.findall('.{1,40}', b.code)).upper())
    dit(r == 0 and 'remplacera' in t and b.enfants() == 1 and c.demarrages == n + 1, 'remplacement : elle rejoint le routeur B (code avec espaces et majuscules)')
    time.sleep(2)
    dit(not a.changements() and not b.changements(), "le réseau A n'a pas reçu les paramètres de B")

    r, t = outil(c, '--effacer', saisie='o')
    dit(r == 0 and 'aucun réseau' in t, 'effacement : plus aucun réseau')
    flash = next((pathlib.Path(T.name)/'tmp').glob('*_3.flash'), None)
    dit(attendre(lambda: brut(c, '!THREAD STATE') == 'STATE none', 5) and flash is not None, 'toujours aucun réseau après le redémarrage')

    b.stop()
    r, t = outil(c, saisie=b.code, attente=8)
    dit(r == 1 and 'réseau non trouvé' in t and 'recherche' in t, 'routeur absent : message clair, réseau gardé en recherche')
    r, t = outil(c, saisie=a.code)
    dit(r == 0 and attendre(lambda: a.enfants() >= 1, 5), 'correction : elle rejoint A')

    dit(not a.changements(), "A n'a jamais changé de réseau")

    # Codes des portes, fictifs : portes.py, protocol.h et config.h.
    portes = lambda *args, saisie='': outil(c, *args, saisie=saisie, script=OUTIL.parent/'portes.py')
    lire = lambda: re.findall(r'Porte \d : ([0-9A-F]+)', portes('--afficher', saisie='o')[1])
    r, t = portes()
    dit(r == 0 and '24 bits (porte 1), 24 bits (porte 2)' in t and 'A1B2C4' not in t, 'portes : état sans les codes')
    dit(lire() == ['A1B2C4', 'D1E2F4'], 'portes : codes affichés sur demande')
    dit(portes('--nouveau', '1', saisie='n')[0] == 1 and lire() == ['A1B2C4', 'D1E2F4'], 'portes : sans confirmation, rien ne change')
    r, t = portes('--nouveau', '1', saisie='o'); n = lire()
    dit(r == 0 and n[0] != 'A1B2C4' and len(n[0]) == 6 and n[1] == 'D1E2F4' and n[0] not in t, 'portes : nouveau code pour la porte 1 seulement')
    r, t = portes('--nouveau', '2', '--bits', '12', saisie='o')
    dit(r == 0 and [len(x) for x in lire()] == [6, 3], 'portes : code de 12 bits')
    r, t = portes('--imposer', '2', saisie=['o', 'b0c1d4'])
    dit(r == 0 and lire() == [n[0], 'B0C1D4'] and 'b0c1d4' not in t.lower(), 'portes : code imposé, jamais affiché')
    r, t = portes('--imposer', '1', saisie=['o', 'B0C1D4'])
    dit(r == 1 and "l'autre porte" in t and lire() == [n[0], 'B0C1D4'], "portes : code de l'autre porte refusé")
    r, t = portes('--imposer', '1', saisie=['o', '12345'])
    dit(r == 1 and 'hexadécimaux' in t and '12345' not in t, 'portes : mauvaise longueur refusée')
    c.coupure(); dit(attendre(lambda: lire() == [n[0], 'B0C1D4'], 20), 'portes : codes gardés après une coupure')
    for k in ('portes_a', 'portes_b'): (pathlib.Path(T.name)/k).write_bytes(b'abime')
    c.coupure(); time.sleep(1)
    dit('à reconfigurer' in portes()[1] and portes('--afficher')[0] == 1, 'portes : mémoire abîmée, bloquées')
    r, t = portes('--reconfigurer', saisie='o'); m = lire()
    dit(r == 0 and len(m) == 2 and not set(m) & {n[0], 'B0C1D4'}, 'portes : reconfigurées avec deux nouveaux codes')

    for mauvais, mot in ((a.code[:-2], 'incomplet'), ('zz' + a.code, 'chiffres'), ('000300000f', 'clé')):
        r, t = outil(c, saisie=mauvais)
        dit(r == 1 and mot in t, f'outil : saisie refusée ({mot})')
    vu = ''.join(tout).lower().replace(' ', '')
    cles = [re.search('0510(.{32})', x.code)[1] for x in (a, b)]
    dit(not any(k in vu for k in cles) and not any(x.code[i:i + 24] in vu for x in (a, b) for i in range(0, len(x.code) - 24, 2)),
        'aucun morceau des codes affiché par la carte ou par l’outil')
finally:
    c.stop()
    for x in (a, b):
        if x.p.poll() is None: x.stop()
print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
sys.exit(bool(echecs))
