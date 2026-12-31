#!/usr/bin/env python3
"""Compare une capture radio (bladeRF, SC16 Q11) a ce que la passerelle doit emettre.

    python3 scripts/analyse_capture.py porte1.sc16q11 [porte2.sc16q11 ...]

Valeurs attendues : hardware/docs/F-mesures-prototype.md. Demande numpy. Le code de la porte n'est
jamais affiche ni enregistre ; la capture, elle, le contient : la garder en local.
Code de retour : 0 conforme, 1 ecart, 2 capture inutilisable.
"""
import argparse
import sys
from dataclasses import dataclass, field

import numpy as np

UNITE = 320e-6                       # s
SYNCHRO = {24: 76, 12: 47}           # silence avant chaque trame, en unites
REPETITIONS = 20
PORTEUSE = 433.92e6
ECART_PORTEUSE = 200e3               # recherche autour de 433,92 MHz : evite la composante continue
PAS = 10                             # decimation de l'enveloppe : 5 us a 2 Mech/s
TOL_HORLOGE = .01                    # periode et duree : quartz
TOL_IMPULSION = 80e-6                # une impulsion s'etire ou se raccourcit dans l'emetteur et le recepteur


@dataclass
class Resultat:
    fichier: str
    lignes: list = field(default_factory=list)      # (etat, texte) ; etat : ok, ECART, info
    inutilisable: str = ''
    code: tuple = field(default=(), repr=False)     # jamais affiche : sert a comparer deux captures

    def note(self, ok, texte):
        self.lignes.append(('ok' if ok else 'ECART', texte))

    def info(self, texte):
        self.lignes.append(('info', texte))

    @property
    def retour(self):
        return 2 if self.inutilisable else int(any(e == 'ECART' for e, _ in self.lignes))


def fr(x, d=1):
    return f'{x:.{d}f}'.replace('.', ',')


def dbfs(x):
    return 20 * np.log10(max(x, 1e-9) / 2048)


def porteuse(z, debit, centre):
    """Raie la plus forte autour de 433,92 MHz (la moyenne des spectres ecrase le bruit)."""
    n = 4096
    blocs = z[:len(z) // n * n].reshape(-1, n)
    puissance = np.zeros(n)
    for i in range(0, len(blocs), 256):
        puissance += (np.abs(np.fft.fft(blocs[i:i + 256] * np.hanning(n), axis=1)) ** 2).sum(0)
    f = np.fft.fftfreq(n, 1 / debit) + centre
    puissance[np.abs(f - PORTEUSE) > ECART_PORTEUSE] = 0
    return f[puissance.argmax()]


def enveloppe(z, debit, f):
    """Amplitude autour de f, moyennee sur deux fenetres de 20 us, un point tous les PAS echantillons."""
    n = np.arange(len(z))
    base = z * np.exp(-2j * np.pi * f / debit * n)
    larg = int(20e-6 * debit)
    for _ in range(2):
        s = np.cumsum(np.concatenate([[0], base]))
        base = (s[larg:] - s[:-larg]) / larg
    return np.abs(base[::PAS])


def impulsions(env, debit):
    """(debuts, fins) en s des impulsions, niveau haut, bruit, ou None si le signal se confond avec le bruit."""
    seuil = (np.percentile(env, 5) + np.percentile(env, 99)) / 2
    if not (env > seuil).any(): return None
    bruit, haut = np.median(env[env <= seuil]), np.median(env[env > seuil])
    seuil = (bruit + haut) / 2                    # fronts interpoles au demi-niveau
    dispersion = 1.48 * np.median(np.abs(env[env <= seuil] - bruit))
    if haut - seuil < 5 * dispersion: return None
    actif = env > seuil
    d = np.flatnonzero(actif[1:] != actif[:-1])
    t = (d + (seuil - env[d]) / (env[d + 1] - env[d])) * PAS / debit
    if len(d) and actif[0]: t = t[1:]             # impulsion coupee par le debut du fichier
    t = t[:len(t) // 2 * 2]                       # ou par la fin
    debuts, fins = t[::2], t[1::2]
    if len(debuts):                               # parasites courts : trous, puis pics
        garde = np.concatenate([[True], debuts[1:] - fins[:-1] > UNITE / 4])
        fins = fins[np.concatenate([garde[1:], [True]])]
        debuts = debuts[garde]
        long = fins - debuts > UNITE / 4
        debuts, fins = debuts[long], fins[long]
    return debuts, fins, haut, bruit


def groupes(debuts, fins, trou):
    if not len(debuts): return []
    c = np.flatnonzero(debuts[1:] - fins[:-1] > trou) + 1
    return list(zip(np.split(debuts, c), np.split(fins, c)))


def bits(d, f):
    """Bits d'une trame, ou None. L'impulsion de depart, toujours courte, sert d'etalon :
    0 = silence court puis impulsion longue, 1 = l'inverse, meme si l'unite ou l'etirement sont faux."""
    if len(d) - 1 not in SYNCHRO: return None
    total = f[1:] - f[:-1]                        # silence + impulsion : le meme pour 0 et 1
    if np.abs(total / np.median(total) - 1).max() > .15: return None
    return tuple(f[1:] - d[1:] < 1.4 * (f[0] - d[0]))


def analyse(fichier, debit=2e6, centre=434.17e6):
    r = Resultat(fichier)
    brut = np.fromfile(fichier, dtype='<i2')
    brut = brut[:len(brut) // 2 * 2].reshape(-1, 2)
    if len(brut) < debit * .05:
        r.inutilisable = 'fichier vide ou trop court'
        return r
    if np.abs(brut[::97].astype(int)).max() > 2048:
        r.inutilisable = 'valeurs hors de ±2048 : ce fichier n’est pas au format SC16 Q11'
        return r
    duree = len(brut) / debit
    sature = np.mean((brut >= 2047) | (brut <= -2047))
    z = brut[:, 0].astype(np.float32) + 1j * brut[:, 1].astype(np.float32)
    f = porteuse(z, debit, centre)
    signal = impulsions(enveloppe(z, debit, f - centre), debit)
    if not signal:
        r.inutilisable = 'signal absent ou trop faible : vérifier gain, distance et réglages'
        return r
    debuts, fins, haut, bruit = signal

    sequences, autres = [], 0
    for d, g in groupes(debuts, fins, .1):
        trames = groupes(d, g, 12 * UNITE)
        lus = [bits(*t) for t in trames]
        if any(lus): sequences.append((trames, lus))
        else: autres += 1
    if not sequences:
        r.inutilisable = 'aucune trame CAME dans les signaux reçus'
        return r

    r.note(sature < 1e-5, f'écrêtage : {fr(100 * sature, 2)} % des valeurs au maximum'
           + ('' if sature < 1e-5 else ', baisser le gain ou éloigner le récepteur'))
    r.info(f'porteuse : {fr(f / 1e6, 3)} MHz ({fr((f - PORTEUSE) / 1e3, 0)} kHz de 433,92)')
    r.info(f'niveau : {fr(dbfs(haut))} dBFS, bruit filtré : {fr(dbfs(bruit))} dBFS')
    r.note(len(sequences) == 1, f'{len(sequences)} séquence(s) CAME, attendu 1 par appui')
    if autres: r.info(f'{autres} autre(s) émission(s), non CAME, ignorée(s)')

    codes = set()
    for n, (trames, lus) in enumerate(sequences, 1):
        nom = f'séquence {n} : ' if len(sequences) > 1 else ''
        bons = [i for i, b in enumerate(lus) if b]
        nb = max({len(lus[i]) for i in bons}, key=[len(lus[i]) for i in bons].count)
        codes |= {lus[i] for i in bons}
        sync = SYNCHRO[nb] * UNITE
        periode = sync + (1 + 3 * nb) * UNITE
        debut, fin = trames[0][0][0], trames[-1][1][-1]
        # Le silence de synchronisation doit tenir dans le fichier, sinon rien ne prouve que l'emission commence ou finit la.
        coupe = debut < sync or duree - fin < sync
        if coupe:
            r.note(False, f'{nom}capture tronquée {"au début" if debut < sync else "à la fin"} : la refaire avant de juger l’émission')
        r.info(f'{nom}{nb} bits par trame')
        r.note(len(bons) == len(trames) == REPETITIONS,
               f'{nom}{len(bons)} trames complètes sur {len(trames)}, attendu {REPETITIONS}'
               + (' (capture tronquée)' if coupe and len(bons) < REPETITIONS else ''))
        r.note(len({lus[i] for i in bons}) == 1, f'{nom}trames complètes toutes identiques')
        t0 = np.array([t[0][0] for t in trames])
        if len(t0) > 1:
            p = np.median(np.diff(t0))
            r.note(abs(p / periode - 1) < TOL_HORLOGE, f'{nom}période : {fr(p * 1e3, 2)} ms, attendu {fr(periode * 1e3, 2)}')
        if not coupe:
            v, attendu = fin - debut, REPETITIONS * periode - sync
            r.note(abs(v / attendu - 1) < TOL_HORLOGE, f'{nom}durée visible : {fr(v * 1e3)} ms, attendu {fr(attendu * 1e3)}')
        impulsion = np.concatenate([(trames[i][1] - trames[i][0])[np.array((True,) + lus[i])] for i in bons])
        silence = np.concatenate([(trames[i][0][1:] - trames[i][1][:-1])[~np.array(lus[i])] for i in bons])
        for quoi, x in (('impulsion courte', impulsion), ('silence court', silence)):
            if not len(x): continue               # aucun bit 0 dans ce code
            pire = np.abs(x - UNITE).max()
            r.note(pire < TOL_IMPULSION, f'{nom}{quoi} : {fr(np.median(x) * 1e6, 0)} µs, attendu 320 (pire écart {fr(pire * 1e6, 0)} µs)')
    r.code = next(iter(codes)) if len(codes) == 1 else ()
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description='Compare une capture SC16 Q11 aux durées attendues. N’affiche jamais le code.')
    p.add_argument('fichiers', nargs='+')
    p.add_argument('--debit', type=float, default=2e6, help='échantillons par seconde (2e6)')
    p.add_argument('--centre', type=float, default=434.17e6, help='fréquence centrale en Hz (434.17e6)')
    a = p.parse_args(argv)
    res = [analyse(f, a.debit, a.centre) for f in a.fichiers]
    for r in res:
        print(f'\n{r.fichier}')
        if r.inutilisable: print('  INUTILISABLE', r.inutilisable)
        for e, t in r.lignes: print(f'  {e:5} {t}')
        print('  =>', ('conforme', 'ÉCART', 'non analysé')[r.retour])
    lisibles = [r.code for r in res if r.code]
    if len(res) > 1 and len(lisibles) == len(res):
        n = len(set(lisibles))
        print(f'\n{n} code(s) différent(s) dans {len(res)} captures (codes non affichés)')
    return max(r.retour for r in res)


if __name__ == '__main__':
    sys.exit(main())
