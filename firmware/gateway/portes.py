#!/usr/bin/env python3
"""Codes des portes, par USB seulement. Demande pyserial, installe avec ESPHome.

    python3 portes.py                         # etat, sans montrer les codes
    python3 portes.py --nouveau 1             # tire un nouveau code pour la porte 1 (ajouter --bits 12 : ancien moteur TOP)
    python3 portes.py --imposer 2             # enregistre un code choisi, saisi sans etre affiche
    python3 portes.py --afficher              # montre les codes a l'ecran
    python3 portes.py --reconfigurer          # portes « a reconfigurer » : deux nouveaux codes, tout remis par defaut

Cable sur le port USB natif. Un code peut etre rejoue par n'importe qui : il n'est ecrit nulle part.
"""
import argparse
import getpass
import os
import re
import secrets
import zlib

import serial

from reseau import arret, demander, trouver_port

ERREURS = {'transfer': "l'ordre est arrivé abîmé, réessayer", 'store': "la carte n'a pas pu l'enregistrer, rien n'a changé",
           'code': 'code refusé par la carte', 'same': "ce code est celui de l'autre porte, rien n'a changé",
           'blocked': 'portes à reconfigurer : lancer portes.py --reconfigurer', 'command': 'firmware trop ancien'}


def tirer(bits):
    """Code au hasard, en hexadecimal. 24 bits : meme forme que ceux tires par la carte."""
    if bits == 12: return f'{1 + secrets.randbelow(0xFFF):03X}'
    return f'{(0x10000 + secrets.randbelow(0xF0000)) << 4 | 4:06X}'


def lire_code(saisie):
    """Ne cite jamais la saisie dans un message."""
    code = saisie.strip().upper()
    if not re.fullmatch('[0-9A-F]{3}|[0-9A-F]{6}', code) or not int(code, 16):
        arret('un code a 6 chiffres hexadécimaux (24 bits) ou 3 (12 bits), et pas seulement des zéros')
    return code


def envoyer(port, ordre):
    r = demander(port, b'%s %08X' % (ordre, zlib.crc32(ordre)), 15, b'DOORS')
    if r != 'OK': arret(ERREURS.get((r or '').removeprefix('ERR '), 'pas de réponse'))


def etat(port):
    r = demander(port, b'STATE', sujet=b'DOORS')
    if r == 'STATE blocked': return []
    m = re.fullmatch(r'STATE ok (12|24) (12|24)', r or '')
    if not m: arret("la carte ne répond pas. Port USB natif ? Firmware de ce dépôt ?")
    return [int(b) for b in m.groups()]


def confirmer(question):
    if input(question + ' [o/N] ').strip().lower() != 'o': arret("rien n'a changé")


def main():
    a = argparse.ArgumentParser(description='Codes des portes, par USB')
    a.add_argument('--port', help='par exemple COM5 ou /dev/ttyACM0 (trouvé tout seul sinon)')
    a.add_argument('--bits', type=int, choices=(12, 24), default=24, help='longueur du nouveau code')
    g = a.add_mutually_exclusive_group()
    g.add_argument('--nouveau', type=int, choices=(1, 2), metavar='PORTE')
    g.add_argument('--imposer', type=int, choices=(1, 2), metavar='PORTE')
    g.add_argument('--afficher', action='store_true')
    g.add_argument('--reconfigurer', action='store_true')
    a = a.parse_args()
    port = a.port or trouver_port()
    try:
        bits = etat(port)
        print('Portes : ' + (f'code de {bits[0]} bits (porte 1), {bits[1]} bits (porte 2)' if bits else 'à reconfigurer, émission bloquée'))
        if a.reconfigurer:
            confirmer('Les deux moteurs devront être réappris, les deux portes seront actives et BOOT remis par défaut. Continuer ?')
            un = deux = tirer(a.bits)
            while deux == un: deux = tirer(a.bits)
            envoyer(port, b'RESET %s %s' % (un.encode(), deux.encode()))
        elif a.nouveau or a.imposer:
            if not bits: arret(ERREURS['blocked'])
            porte = a.nouveau or a.imposer
            confirmer(f"Le moteur de la porte {porte} n'obéira plus avant un nouvel apprentissage. Continuer ?")
            code = tirer(a.bits) if a.nouveau else lire_code(getpass.getpass("Code (il ne s'affiche pas) : "))
            envoyer(port, b'SET %d %s' % (porte, code.encode()))
        elif a.afficher:
            if not bits: arret(ERREURS['blocked'])
            confirmer('Les codes vont s’afficher. Personne ne regarde, aucun partage d’écran ?')
            m = re.fullmatch('CODES ([0-9A-F]+) ([0-9A-F]+)', demander(port, b'SHOW', sujet=b'DOORS') or '')
            if not m: arret('pas de réponse')
            return print(f'Porte 1 : {m[1]}\nPorte 2 : {m[2]}\nNe jamais les publier.')
        else:
            return
        print('Enregistré. Apprendre maintenant le code au moteur.')
    except (OSError, serial.SerialException):
        arret('port occupé ou refusé : fermer « esphome logs »' + ('' if os.name == 'nt' else ', ou ajouter votre compte au groupe dialout'))


if __name__ == '__main__':
    main()
