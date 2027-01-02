#!/usr/bin/env python3
"""LED de statut et bouton BOOT sur PC : motifs (led.h), puis firmware entier (test/host.yaml) pilote par son API.

    esphome compile test/host.yaml && python3 test/test_led.py     # avec le Python d'ESPHome
"""
import asyncio
import os
import pathlib
import subprocess as sp
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
PROGRAMME = ICI/'.esphome/build/garage-gateway/.pioenvs/garage-gateway/program'
NOMS = ['recherche', 'connecté', 'refusé', 'à reconfigurer', 'mise à jour']
echecs = 0


def dit(ok, texte):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', texte, flush=True)


def motifs():
    """Lit les durees dans led.h."""
    src = r'''#include <cstdio>
#include "led.h"
int main() {
  for (int m = 0; m < LED_COUNT; m++, puts("")) for (int i = 0; led_step(m, i); i++) printf("%d ", led_step(m, i));
  for (int i = 0; i < 8; i++) printf("%d ", led_status(i & 4, i & 2, i & 1));
}'''
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t/'m.cpp').write_text(src)
        sp.run(['g++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', ICI.parent, t/'m.cpp', '-o', t/'m'], check=True)
        *l, etats = sp.run([t/'m'], capture_output=True, text=True, check=True).stdout.splitlines()
    return [list(map(int, x.split())) for x in l], list(map(int, etats.split()))


M, ETATS = motifs()
dit(len(M) == 5 and all(M), '5 motifs, pas un de plus')
dit(ETATS == [0, 1, 3, 3, 4, 4, 4, 4], 'priorité : mise à jour, portes à reconfigurer, puis réseau')
# Sans couleur : nombre d'eclats d'affilee (pause de moins de 0,5 s) sur 4 s, et part du temps allumee.
def signature(m):
    n, suite = 0, (m * 8)[:40] if len(m) % 2 == 0 else m
    for i in range(0, len(suite), 2):
        n += 1
        if sum(suite[:i + 2]) > 4000 or (i + 1 < len(suite) and suite[i + 1] >= 500): break
    return n, sum(m[::2]) / sum(m)


S = [signature(m) for m in M]
dit(all(a[0] != b[0] or abs(a[1] - b[1]) >= .25 for i, a in enumerate(S) for b in S[:i]),
    'motifs distincts sans la couleur : ' + ', '.join(f'{n} {k} éclat(s) {100 * p:.0f} %' for n, (k, p) in zip(NOMS, S)))
dit(min(x for m in M for x in m[::2]) >= 100, 'aucun éclat de moins de 100 ms')


class Firmware:
    def __init__(self, abimee=False):
        self.memoire = tempfile.TemporaryDirectory()
        if abimee:
            for k in ('portes_a', 'portes_b'): (pathlib.Path(self.memoire.name)/k).write_bytes(b'abime')

    async def __aenter__(self):
        try: return await self._demarre()
        except BaseException: self.p.kill(); raise

    async def _demarre(self):
        import aioesphomeapi
        self.p = await asyncio.create_subprocess_exec(PROGRAMME, stdout=sp.PIPE, stderr=sp.DEVNULL,
                                                      env=os.environ | {'GARAGE_MEMOIRE': self.memoire.name, 'ESPHOME_PREFDIR': self.memoire.name})
        self.lignes, self.t0 = [], asyncio.get_running_loop().time()
        self.tache = asyncio.create_task(self._lire())
        self.c = aioesphomeapi.APIClient('127.0.0.1', 16053, None)
        for _ in range(50):
            try: await self.c.connect(login=False); break
            except Exception: await asyncio.sleep(.1)
        ent, serv = await self.c.list_entities_services()
        self.serv = next(s for s in serv if s.name == 'simuler')
        self.serv_appuis = next(s for s in serv if s.name == 'appuis')
        self.serv_rebond = next(s for s in serv if s.name == 'rebond')
        self.serv_ordre = next(s for s in serv if s.name == 'door_press')
        self.ent = {e.name: e for e in ent}
        self.etat = dict(boot=False, reseau=False, panne=False)
        return self

    async def _lire(self):
        while l := await self.p.stdout.readline():
            l = l.decode(errors='replace').strip()
            if l.startswith(('LED', 'EMISSION')): self.lignes.append((asyncio.get_running_loop().time(), l))

    async def __aexit__(self, *_):
        self.p.kill()
        await self.p.wait()
        await self.c.disconnect(force=True)

    async def service(self, s, donnees):
        r = self.c.execute_service(s, donnees)
        if asyncio.iscoroutine(r): await r                     # selon la version d'aioesphomeapi

    async def regle(self, **k):
        self.etat |= k
        await self.service(self.serv, self.etat)

    async def choisit(self, nom, valeur):
        e = self.ent[nom]
        (self.c.switch_command if type(valeur) is bool else self.c.select_command if type(valeur) is str else self.c.number_command)(e.key, valeur)
        await asyncio.sleep(.3)

    async def appui(self, duree):
        await self.regle(boot=True); await asyncio.sleep(duree); await self.regle(boot=False)

    async def vu(self, secondes):
        """Durees (allumee, eteinte, ...) en ms et portes commandees pendant ce temps."""
        n = len(self.lignes)
        await asyncio.sleep(secondes)
        l = self.lignes[n:]
        led = [x.split() for _, x in l if x.startswith('LED')]
        while led and led[0][1] == '0': led.pop(0)
        t = [int(x[2]) for x in led]
        return [b - a for a, b in zip(t, t[1:])], [int(x.split()[1]) for _, x in l if x.startswith('EMISSION')]


def pareil(vu, motif, fois=1):
    """Les durees vues suivent le motif, a 60 ms pres. La derniere pause n'est pas vue."""
    attendu = (motif * fois)[:max(1, len(motif) * fois - (len(motif) % 2 == 0))]
    return len(vu) >= len(attendu) and all(abs(a - b) <= 60 for a, b in zip(vu, attendu))


def contient(vu, motif):
    """Le motif apparait, meme si la mesure a commence au milieu d'un autre."""
    return any(pareil(vu[i:], motif) for i in range(0, len(vu), 2))


async def scenario():
    async with Firmware() as f:
        await f.choisit("Durée d'affichage de la LED", 10.)
        await f.regle(reseau=True); await f.regle(reseau=False)         # une perte du reseau : affichage de 10 s
        v, e = await f.vu(4)
        dit(pareil(v, M[0], 2), f'démarrage sans réseau : recherche {v[:4]}')
        v, e = await f.vu(8)
        v, e = await f.vu(2.5)
        dit(not v and not e, 'réseau introuvable : éteinte à la fin du délai')
        await f.regle(reseau=True)
        v, e = await f.vu(4)
        dit(pareil(v, M[1]) and len(v) == 1, f'réseau trouvé : allumée 2 s, puis éteinte {v}')
        v, e = await f.vu(3)
        dit(not v, 'usage normal : éteinte')

        for nom, duree in (('2,5 s', 2.5), ('6 s', 6)):
            t = asyncio.create_task(f.vu(duree + 3.5))
            await asyncio.sleep(.05); await f.appui(duree)
            v, e = await t
            dit(pareil(v, M[1]) and not e, f'BOOT tenu {nom} : état affiché, aucune porte commandée {v} {e}')
        t = asyncio.create_task(f.vu(4)); await asyncio.sleep(.05); await f.appui(1.5)
        v, e = await t
        dit(not v and not e, 'BOOT tenu 1,5 s : rien')
        t = asyncio.create_task(f.vu(2.5)); await asyncio.sleep(.05); await f.appui(.2)
        v, e = await t
        dit(e == [1] and len(v) == 1 and 150 < v[0] < 400, f'BOOT 1 appui : porte 1, LED allumée pendant l’émission {v}')
        t = asyncio.create_task(f.vu(3)); await asyncio.sleep(.05); await f.appui(.2); await asyncio.sleep(.3); await f.appui(.2)
        v, e = await t
        dit(e == [2] and len(v) == 1, f'BOOT 2 appuis : porte 2 {e}')

        # Appuis brefs, a trois instants du tour de boucle. Ne rien faire est permis sous 60 ms, se tromper de porte jamais.
        for un, creux, deux in ((65, 0, 0), (65, 80, 65), (40, 80, 40), (40, 80, 120), (120, 80, 40)):
            porte, vus = [2 if deux else 1], []
            for k in range(3):
                await f.service(f.serv_appuis, dict(attente=100 + 11 * k, un=un, creux=creux, deux=deux))
                vus.append((await f.vu(2.5))[1])
            bref = min(x for x in (un, deux) if x) < 60
            dit(all(e == porte or (bref and not e) for e in vus), f'BOOT {un}/{creux}/{deux} ms : porte {porte[0]}{" ou rien" * bref} {vus}')

        # Rebond du bouton pendant que des paquets reseau arrivent. Le dernier : second appui plus de 1 s apres le debut du premier.
        for un, creux, deux in ((200, 0, 0), (150, 150, 150), (700, 400, 200)):
            await f.service(f.serv_rebond, dict(un=un, creux=creux, deux=deux))
            e = (await f.vu((un + creux + deux) / 1000 + 2))[1]
            dit(e == [2 if deux else 1], f'BOOT {un}/{creux}/{deux} ms, rebond et paquets réseau : porte {2 if deux else 1} {e}')

        t = asyncio.create_task(f.vu(3)); await f.service(f.serv_ordre, dict(door=1, ticket=5, elapsed_ms=0))
        v, e = await t
        dit(pareil(v, M[2]) and not e, 'ordre refusé : scintille 2 s')

        await f.regle(reseau=False)
        v, e = await f.vu(3)
        dit(pareil(v, M[0], 2), 'réseau perdu : recherche')
        await asyncio.sleep(8); await f.regle(reseau=True); await asyncio.sleep(3)

        await f.regle(panne=True)
        t = asyncio.create_task(f.vu(5)); await asyncio.sleep(.05); await f.appui(.2)
        v, e = await t
        dit(not e and pareil(v[-19:], M[2]), 'émetteur en panne : scintille, aucune porte')
        await f.regle(panne=False)

        async def boot(un, creux=0, deux=0):
            await f.service(f.serv_appuis, dict(attente=100, un=un, creux=creux, deux=deux))
            return await f.vu(4.5)
        await f.choisit('BOOT, 1 appui', 'Porte 2'); await f.choisit('BOOT, 2 appuis', 'Rien')
        v, e = await boot(200)
        dit(e == [2], f'BOOT réglé, 1 appui : porte 2 {e}')
        v, e = await boot(200, 200, 200)
        dit(not e and not v, 'BOOT réglé sur « Rien » : rien')
        await f.choisit('Porte 2 active', False)
        v, e = await boot(200)
        dit(not e and pareil(v, M[2]), 'porte désactivée : scintille, aucune émission')
        await f.choisit('Porte 2 active', True)
        await f.choisit('LED active', False)
        v, e = await boot(200)
        dit(e == [2] and not v, 'LED arrêtée : la porte marche, rien ne s’allume')
        t = asyncio.create_task(f.vu(6)); await asyncio.sleep(.05); await f.appui(2.5)
        v, e = await t
        dit(pareil(v, M[1]) and not e, f'LED arrêtée, BOOT tenu : état affiché quand même {v}')
        await f.choisit('LED active', True)

        f.c.switch_command(f.ent['Mode mise à jour'].key, True)
        v, e = await f.vu(.1)
        t = asyncio.create_task(f.vu(5)); await asyncio.sleep(.05); await f.appui(2.5)
        v, e = await t
        dit(contient(v, M[4] * 2), f'mise à jour : allumée, brefs creux {v[:6]}')


async def bloquee():
    async with Firmware(abimee=True) as f:
        await f.regle(reseau=True)
        v, e = await f.vu(5)
        dit(contient(v, M[3]), f'mémoire abîmée : deux éclats {v[:6]}')
        for un, creux, deux in ((200, 0, 0), (200, 200, 200)):
            await f.service(f.serv_appuis, dict(attente=100, un=un, creux=creux, deux=deux))
            v, e = await f.vu(4)
            dit(not e, 'mémoire abîmée, BOOT : aucune émission')
        for nom, x in (('Porte 1 active', True), ('BOOT, 1 appui', 'Porte 1')): await f.choisit(nom, x)
        await f.service(f.serv_appuis, dict(attente=100, un=200, creux=0, deux=0))
        dit(not (await f.vu(3))[1], 'mémoire abîmée : Home Assistant ne peut pas débloquer')
        v, e = await f.vu(33)                                            # apres l'appui, plus rien ne s'affiche que le rappel
        dit(contient(v, M[3]) and len(v) <= 2 * len(M[3]) and not e, f'mémoire abîmée : rappel toutes les 30 s {v}')


# Un port fixe : l'un apres l'autre.
async def tout():
    await scenario()
    await bloquee()

if sys.argv[1:] != ['--motifs']: asyncio.run(tout())
print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')
sys.exit(bool(echecs))
