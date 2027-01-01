#!/usr/bin/env python3
"""Lit un multimètre OWON XDM1041 par USB. Il ne change aucun réglage : il lit seulement.

    python3 mesures.py lire                       lit en continu et tient le journal (à laisser ouvert)
    python3 mesures.py derniere                   donne la dernière mesure stable, ou dit pourquoi il n'y en a pas
    python3 mesures.py derniere --fonction tension --min 4.75 --max 5.25
    python3 mesures.py derniere --attendre 60     attend que les pointes soient posées, puis émet un bip

Codes de sortie de « derniere » : 0 mesure stable, 1 hors des limites données, 2 commande mal écrite,
3 hors gamme, 4 débranché, 5 muet, 6 instable, 7 lecteur arrêté, 8 mauvaise fonction, 9 rien touché.
"""
import argparse
import datetime
import json
import math
import pathlib
import statistics
import sys
import time

JOURNAL = pathlib.Path(__file__).resolve().parent / 'journal'
CH340 = (0x1A86, 0x7523)   # puce USB du XDM1041
FENETRE = 2.0              # s : durée pendant laquelle la valeur ne doit pas bouger
FRAIS = 5.0                # s : au-delà, le lecteur ne tourne plus
MINIMUM = 4                # mesures dans la fenêtre

# Réponse de FUNC1? : nom, mot court, unité, plus grande valeur affichable, écart admis autour de zéro, valeur « au repos » (pointes en l'air)
FONCTIONS = {
    'VOLT': ('tension continue', 'tension', 'V', 1000, 0.005, 0.05),
    'VOLT AC': ('tension alternative', 'tension-alternative', 'V', 750, 0.005, 0.05),
    'CURR': ('courant continu', 'courant', 'A', 10, 5e-6, 5e-6),
    'CURR AC': ('courant alternatif', 'courant-alternatif', 'A', 10, 5e-6, 5e-6),
    'RES': ('résistance', 'resistance', 'Ω', 50e6, 0.5, None),
    'CONT': ('continuité', 'continuite', 'Ω', 1000, 0.5, None),
    'DIOD': ('diode', 'diode', 'V', 3, 0.005, None),
    'CAP': ('capacité', 'capacite', 'F', 50e-3, 1e-10, 1e-10),
    'FREQ': ('fréquence', 'frequence', 'Hz', 60e6, 0.1, 0.1),
    'PER': ('période', 'periode', 's', 1e3, 1e-9, 1e-9),
    'TEMP': ('température', 'temperature', '°C', 1372, 0.5, None),   # l'unité réglée sur l'appareil n'est pas lue
}
COURT = {f[1]: f for f in FONCTIONS.values()}


class Muet(Exception):
    """L'appareil est branché, mais ne répond pas ou répond autre chose."""


class Debranche(Exception):
    """Aucun appareil, ou câble retiré."""


def ecrire(valeur, unite):
    """3.2984, 'V' -> '3,298 V' ; 0.000182, 'A' -> '182,0 µA'."""
    prefixe = ''
    if unite not in ('°C',) and valeur:
        for seuil, facteur, p in ((1e6, 1e6, 'M'), (1e3, 1e3, 'k'), (1, 1, ''), (1e-3, 1e-3, 'm'), (1e-6, 1e-6, 'µ'), (0, 1e-9, 'n')):
            if abs(valeur) >= seuil:
                valeur, prefixe = valeur / facteur, p
                break
    chiffres = max(0, 3 - int(math.floor(math.log10(abs(valeur))))) if valeur else 1
    return f'{valeur:.{min(chiffres, 4)}f} {prefixe}{unite}'.replace('.', ',')


# --- Dialogue avec l'appareil ---

def trouver_port():
    from serial.tools import list_ports
    ports = [p.device for p in list_ports.comports() if (p.vid, p.pid) == CH340]
    if not ports:
        raise Debranche('aucun multimètre trouvé sur les ports USB')
    if len(ports) > 1:
        sys.exit('Plusieurs appareils avec la même puce USB : ' + ', '.join(ports) + '\nPréciser lequel : --port …')
    return ports[0]


class Multimetre:
    def __init__(self, port=None, delai=1.0):
        import serial
        self.port = port or trouver_port()
        try:
            self.serie = serial.Serial(self.port, 115200, timeout=delai, write_timeout=delai, exclusive=True)
        except (OSError, ValueError) as e:
            occupe = getattr(e, 'errno', None) in (11, 16, 35) or 'lock' in str(e).lower()
            raise Debranche(f'{self.port} est déjà ouvert par un autre programme' if occupe else f'impossible d\'ouvrir {self.port}') from e
        try:
            self.envoyer('SYST:LOC')             # garde les boutons de l'appareil utilisables
            identite = self.demander('*IDN?')    # contient le numéro de série : ne jamais l'afficher ni le noter
            if 'XDM' not in identite.upper():
                raise Muet('l\'appareil branché n\'est pas un OWON XDM')
        except Exception:
            self.fermer()
            raise

    def fermer(self):
        try: self.serie.close()
        except OSError: pass

    def _usb(self, action):
        import serial
        import termios
        try:
            return action()
        except serial.SerialTimeoutException as e:
            raise Muet('le multimètre n\'accepte plus les commandes') from e
        except (OSError, termios.error) as e:    # SerialException est une OSError
            raise Debranche('câble USB retiré ou multimètre éteint') from e

    def envoyer(self, commande):
        self._usb(lambda: self.serie.write(commande.encode() + b'\n'))

    def demander(self, commande):
        self._usb(self.serie.reset_input_buffer)
        self.envoyer(commande)
        brut = self._usb(self.serie.readline)
        if not brut.endswith(b'\n'):
            raise Muet('le multimètre ne répond pas')
        return brut.decode('latin-1').strip().strip('"').strip()

    def mesurer(self):
        """Une mesure, ou None si le bouton de fonction a été tourné pendant la lecture."""
        avant = self.demander('FUNC1?').upper()
        texte = self.demander('MEAS1?')
        if self.demander('FUNC1?').upper() != avant:
            return None
        if avant not in FONCTIONS:
            raise Muet('réponse incompréhensible du multimètre')
        nom, _, unite, maximum, _, _ = FONCTIONS[avant]
        try:
            valeur = float(texte)
        except ValueError:
            # La réponse exacte de l'appareil hors gamme reste à confirmer : on accepte un mot ou un nombre énorme.
            if texte and not any(c.isdigit() for c in texte):
                return dict(etat='hors_gamme', fonction=nom, unite=unite)
            raise Muet('réponse incompréhensible du multimètre') from None
        if not math.isfinite(valeur) or abs(valeur) > maximum * 1.1:
            return dict(etat='hors_gamme', fonction=nom, unite=unite)
        return dict(etat='ok', fonction=nom, unite=unite, valeur=valeur)


# --- Journal ---

def noter(dossier, mesure):
    t = time.time()
    dossier.mkdir(exist_ok=True)
    heure = datetime.datetime.fromtimestamp(t)
    with open(dossier / f'{heure:%Y-%m-%d}.jsonl', 'a') as f:
        f.write(json.dumps(dict(t=t, heure=f'{heure:%H:%M:%S}', **mesure), ensure_ascii=False) + '\n')
    return f'{heure:%H:%M:%S}'


def relire(dossier, depuis):
    """Lignes du journal plus récentes que `depuis`. Lit la fin des deux derniers jours : minuit ne coupe rien."""
    lignes = []
    for f in sorted(dossier.glob('*.jsonl'))[-2:]:
        with open(f, 'rb') as g:
            g.seek(max(0, f.stat().st_size - 200_000))
            for brut in g.read().split(b'\n'):
                try:
                    ligne = json.loads(brut)
                except ValueError:
                    continue                     # première ligne coupée, ou dernière en cours d'écriture
                if ligne['t'] >= depuis: lignes.append(ligne)
    return lignes


def lire(port, dossier, intervalle=0.25, sortie=sys.stdout):
    """Boucle sans fin. Un appareil débranché ou muet est noté, puis réessayé."""
    appareil, dernier = None, None
    vivant = sortie.isatty()

    def montrer(texte, signe):
        nonlocal dernier
        if vivant: sortie.write(f'\r\033[K{texte}')
        elif signe != dernier: sortie.write(texte + '\n')
        dernier = signe
        sortie.flush()

    try:
        while True:
            debut = time.monotonic()
            try:
                if appareil is None: appareil = Multimetre(port)
                mesure = appareil.mesurer()
                if mesure is None: continue
            except (Debranche, Muet) as e:
                if appareil: appareil.fermer()
                appareil = None
                mesure = dict(etat='debranche' if isinstance(e, Debranche) else 'muet', detail=str(e))
            heure = noter(dossier, mesure)
            if mesure['etat'] == 'ok':
                montrer(f'{heure}   {ecrire(mesure["valeur"], mesure["unite"]):>12}   {mesure["fonction"]}', (mesure['fonction'], mesure['valeur']))
            elif mesure['etat'] == 'hors_gamme':
                montrer(f'{heure}     hors gamme   {mesure["fonction"]}', (mesure['fonction'], None))
            else:
                montrer(f'{heure}   {mesure["detail"]}. Nouvel essai…', mesure['detail'])
            time.sleep(max(0, (intervalle if appareil else 1) - (time.monotonic() - debut)))
    except KeyboardInterrupt:
        pass
    finally:
        if appareil: appareil.fermer()
        noter(dossier, dict(etat='arret'))
        if vivant: sortie.write('\n')


# --- Dernière mesure ---

def juger(lignes, maintenant, fonction=None):
    """(code, mesure ou None, message) d'après les lignes récentes du journal."""
    if not lignes or lignes[-1]['etat'] == 'arret' or maintenant - lignes[-1]['t'] > FRAIS:
        return 7, None, 'Le lecteur ne tourne pas. Dans une autre fenêtre : python3 mesures.py lire'
    fin = lignes[-1]
    if fin['etat'] == 'debranche':
        return 4, None, f'Multimètre introuvable : {fin["detail"]}. Vérifier qu\'il est allumé et que le câble USB est branché.'
    if fin['etat'] == 'muet':
        return 5, None, f'Multimètre branché, mais sans réponse : {fin["detail"]}. L\'éteindre, le rallumer, et vérifier la vitesse 115200 dans son menu.'
    nom, _, unite, _, plancher, _ = next(f for f in FONCTIONS.values() if f[0] == fin['fonction'])
    if fonction and nom != COURT[fonction][0]:
        return 8, None, f'Le multimètre est réglé sur « {nom} », pas sur « {COURT[fonction][0]} ». Éloigner les pointes, puis changer la fonction.'
    fenetre = [x for x in lignes if x['t'] >= fin['t'] - FENETRE]
    if fin['etat'] == 'hors_gamme':
        if any(x['etat'] != 'hors_gamme' or x['fonction'] != nom for x in fenetre):
            return 6, None, 'La mesure vient de changer. Garder les pointes en place et recommencer.'
        if nom in ('résistance', 'continuité', 'diode'):
            return 3, None, 'Hors gamme : rien ne passe entre les pointes. Normal entre deux lignes séparées, ou si une pointe ne touche pas.'
        return 3, None, 'Hors gamme : la valeur dépasse la gamme choisie. Retirer les pointes, puis choisir une gamme plus grande.'
    if any(x['etat'] != 'ok' or x['fonction'] != nom for x in fenetre) or len(fenetre) < MINIMUM or fenetre[-1]['t'] - fenetre[0]['t'] < FENETRE * 0.6:
        return 6, None, 'Pas encore assez de mesures. Garder les pointes en place et recommencer.'
    v = [x['valeur'] for x in fenetre]
    milieu = statistics.median(v)
    if max(v) - min(v) > max(plancher, abs(milieu) * 0.005):
        return 6, None, f'Mesure instable : entre {ecrire(min(v), unite)} et {ecrire(max(v), unite)}. Mieux appuyer les pointes, ou attendre.'
    return 0, dict(valeur=milieu, unite=unite, fonction=nom, heure=fin['heure']), ''


def derniere(dossier, fonction=None, mini=None, maxi=None, attendre=0):
    """Renvoie (code, message)."""
    debut = time.time()
    while True:
        maintenant = time.time()
        # En mode attente, ce qui précède l'appel ne compte pas : les pointes étaient ailleurs.
        depuis = max(debut, maintenant - 10) if attendre else maintenant - 10
        code, m, message = juger(relire(dossier, depuis), maintenant, fonction)
        if not attendre: break
        repos = code == 3
        if code == 0:
            seuil = next(f[5] for f in FONCTIONS.values() if f[0] == m['fonction'])
            repos = seuil is not None and abs(m['valeur']) <= seuil
            if not repos: break
        elif code in (4, 5, 8) or (code == 7 and maintenant - debut > FRAIS):
            break
        if maintenant - debut > attendre:
            if repos: code, m, message = 9, None, f'Rien de mesuré en {attendre:g} s : {"circuit ouvert" if code == 3 else ecrire(m["valeur"], m["unite"])}. Soit les pointes ne touchent pas, soit la valeur est vraiment nulle ou ouverte.'
            break
        time.sleep(0.2)
    if code: return code, message
    texte = f'{ecrire(m["valeur"], m["unite"])}   {m["fonction"]}   {m["heure"]}   stable'
    if mini is None and maxi is None: return 0, texte
    attendu = ' '.join(x for x in (mini is not None and f'au moins {ecrire(mini, m["unite"])}', maxi is not None and f'au plus {ecrire(maxi, m["unite"])}') if x)
    if (mini is not None and m['valeur'] < mini) or (maxi is not None and m['valeur'] > maxi):
        return 1, f'{texte}\nANORMAL : attendu {attendu}. S\'arrêter et couper l\'alimentation.'
    return 0, f'{texte}\nConforme : attendu {attendu}.'


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--journal', type=pathlib.Path, default=JOURNAL, help=argparse.SUPPRESS)
    s = a.add_subparsers(dest='action', required=True)
    l = s.add_parser('lire', help='lire en continu')
    l.add_argument('--port', help='port USB, si plusieurs appareils se ressemblent')
    d = s.add_parser('derniere', help='dernière mesure stable')
    d.add_argument('--fonction', choices=sorted(COURT))
    d.add_argument('--min', type=float, help='en V, A ou Ω, avec un point : 3.2')
    d.add_argument('--max', type=float)
    d.add_argument('--attendre', type=float, default=0, metavar='SECONDES')
    o = a.parse_args()
    if o.action == 'lire':
        try: import serial  # noqa: F401
        except ImportError: sys.exit('Il manque pyserial : pip install pyserial==3.5')
        return lire(o.port, o.journal)
    if (o.min is not None or o.max is not None) and not o.fonction:
        d.error('--min et --max demandent --fonction : sinon 5 Ω passerait pour 5 V')
    code, message = derniere(o.journal, o.fonction, o.min, o.max, o.attendre)
    if o.attendre and sys.stderr.isatty(): sys.stderr.write('\a')
    print(message)
    sys.exit(code)


if __name__ == '__main__':
    main()
