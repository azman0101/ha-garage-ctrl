#!/usr/bin/env python3
"""Donne un reseau Thread a la carte par USB, sans recompiler. Demande pyserial, installe avec ESPHome.

    python3 reseau.py             # enregistre ou remplace le reseau
    python3 reseau.py --etat      # aucun reseau, recherche ou connectee
    python3 reseau.py --effacer   # avant de donner ou de jeter la carte

Cable sur le port USB natif. Le code du reseau est demande sans etre affiche, et n'est ecrit nulle part.
"""
import argparse
import getpass
import os
import sys
import time
import zlib

import serial
from serial.tools import list_ports

ETATS = {'none': 'aucun réseau enregistré', 'searching': 'réseau enregistré, recherche en cours', 'connected': 'connectée au réseau Thread'}
ERREURS = {'transfer': 'le code est arrivé abîmé, réessayer', 'store': "la carte n'a pas pu l'enregistrer",
           'invalid': 'ce code ne contient pas un réseau Thread complet', 'command': 'firmware trop ancien'}


def arret(texte):
    sys.exit('Échec : ' + texte)


def lire_code(saisie):
    """Octets du code TLV. Ne cite jamais la saisie dans un message."""
    try:
        code = bytes.fromhex(''.join(saisie.split()))
    except ValueError:
        arret('le code ne doit contenir que des chiffres et les lettres a à f')
    if not 1 <= len(code) <= 254: arret('longueur impossible pour un code Thread')
    i, types = 0, set()
    while i < len(code):
        if i + 2 > len(code) or i + 2 + code[i + 1] > len(code): arret('code incomplet, le copier en entier')
        types.add(code[i])
        i += 2 + code[i + 1]
    if 5 not in types: arret('ce code ne contient pas la clé du réseau : choisir le réseau préféré dans Home Assistant')
    return code


def trouver_port():
    p = [p.device for p in list_ports.comports() if (p.vid, p.pid) == (0x303A, 0x1001)]   # USB natif d'Espressif
    if not p: arret("carte introuvable : câble de données sur le port USB natif, et aucun « esphome logs » ouvert")
    if len(p) > 1: arret('plusieurs cartes branchées : préciser --port ' + ' ou '.join(p))
    return p[0]


def demander(port, ordre, attente=6, sujet=b'THREAD'):
    """Envoie un ordre et rend la reponse, ou None. Les lignes du journal sont ignorees."""
    fin = time.monotonic() + attente
    with serial.Serial(port, 115200, timeout=.2, write_timeout=3, exclusive=True) as s:
        s.write(b'\n!' + sujet + b' ' + ordre + b'\n')
        recu = b''
        while time.monotonic() < fin:
            recu += s.read(256)
            *lignes, recu = recu.split(b'\n')
            for l in lignes:
                if l.startswith(b'!' + sujet + b' '): return l[len(sujet) + 2:].strip().decode('ascii', 'replace')
    return None


def etat(port):
    r = demander(port, b'STATE') or ''
    return r[6:] if r.startswith('STATE ') else None


def attendre(port_choisi, voulu, secondes):
    """Suit la carte pendant et apres son redemarrage."""
    fin, vu = time.monotonic() + secondes, None
    while time.monotonic() < fin:
        time.sleep(1)
        try:
            port = port_choisi or next((p.device for p in list_ports.comports() if (p.vid, p.pid) == (0x303A, 0x1001)), None)
            e = port and etat(port)
        except (OSError, serial.SerialException):
            continue
        if e and e != vu:
            vu = e
            print('Carte :', ETATS.get(e, e))
        if e == voulu: return True
    return False


def main():
    a = argparse.ArgumentParser(description='Réseau Thread de la carte, par USB')
    a.add_argument('--port', help='par exemple COM5 ou /dev/ttyACM0 (trouvé tout seul sinon)')
    g = a.add_mutually_exclusive_group()
    g.add_argument('--etat', action='store_true')
    g.add_argument('--effacer', action='store_true')
    a.add_argument('--attente', type=int, default=120, help=argparse.SUPPRESS)
    a = a.parse_args()
    port = a.port or trouver_port()
    try:
        avant = etat(port)
    except (OSError, serial.SerialException):
        arret('port occupé ou refusé : fermer « esphome logs »' + ('' if os.name == 'nt' else ', ou ajouter votre compte au groupe dialout'))
    if avant is None: arret("la carte ne répond pas. Port USB natif ? Firmware de ce dépôt ?")
    print('Carte :', ETATS.get(avant, avant))
    if a.etat: return
    if a.effacer:
        if input('Effacer le réseau enregistré ? Les codes des portes sont gardés. [o/N] ').strip().lower() != 'o': return
        ordre, voulu = b'ERASE', 'none'
    else:
        print('Home Assistant : Paramètres > Appareils et services > Thread > réseau préféré > informations.')
        code = lire_code(getpass.getpass("Coller le code TLV (il ne s'affiche pas) puis Entrée : "))
        if avant != 'none': print('Ce réseau remplacera celui de la carte.')
        ordre, voulu = b'SET %s %08x' % (code.hex().encode(), zlib.crc32(code)), 'connected'
    r = demander(port, ordre, 15)
    if r != 'OK': arret(ERREURS.get((r or '').removeprefix('ERR '), 'pas de réponse'))
    print('Enregistré. La carte redémarre.' if voulu == 'connected' else 'Effacement, puis redémarrage.')
    if attendre(a.port, voulu, a.attente): return print('Terminé.')
    if voulu == 'none': arret("l'effacement n'est pas confirmé, relancer avec --etat")
    arret('réseau non trouvé. Le code est enregistré : rapprocher la carte du routeur Thread, vérifier que le réseau est le bon.')


if __name__ == '__main__':
    main()
