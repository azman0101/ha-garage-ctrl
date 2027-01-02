#!/usr/bin/env python3
"""Vrai Home Assistant + ESPHome compile pour le PC, relies par un relais TCP qui simule une coupure.

    esphome compile test/host.yaml
    python3.14 test/e2e.py     # dans un environnement ou homeassistant est installe
"""
import asyncio, logging, pathlib, shutil, sys, tempfile, time

from homeassistant import bootstrap, config_entries
from homeassistant.exceptions import HomeAssistantError
from homeassistant.runner import RuntimeConfig

ICI = pathlib.Path(__file__).resolve().parent
PORT, RELAIS = 16053, 16054
echecs = 0


def dit(ok, quoi):
    global echecs
    echecs += not ok
    print('ok   ' if ok else 'ECHEC', quoi, flush=True)


class Relais:
    """Retient les octets sans les perdre, comme TCP pendant une coupure."""
    def __init__(self):
        self.ouvert = {'vers_carte': asyncio.Event(), 'vers_ha': asyncio.Event()}
        self.ouvre()

    def ouvre(self):
        for e in self.ouvert.values(): e.set()

    def coupe(self, *sens):
        for s in sens or self.ouvert: self.ouvert[s].clear()

    async def demarre(self):
        self.serveur = await asyncio.start_server(self.client, '127.0.0.1', RELAIS)

    async def client(self, r, w):
        try:
            r2, w2 = await asyncio.open_connection('127.0.0.1', PORT)
        except OSError:
            w.close(); return
        async def copie(a, b, sens):
            try:
                while d := await a.read(4096):
                    await self.ouvert[sens].wait()
                    b.write(d); await b.drain()
            except OSError: pass
            finally: b.close()
        await asyncio.gather(copie(r, w2, 'vers_carte'), copie(r2, w, 'vers_ha'))


class Carte:
    def __init__(self, exe): self.exe, self.emis, self.reveils = exe, [], []

    async def demarre(self):
        self.p = await asyncio.create_subprocess_exec(self.exe, stdout=asyncio.subprocess.PIPE)
        self.t = asyncio.create_task(self.lit())

    async def lit(self):
        async for l in self.p.stdout:
            if l.startswith(b'EMISSION'): self.emis.append(int(l.split()[1]))
            if l.startswith(b'REVEIL'): self.reveils.append(int(l.split()[1]))

    async def arrete(self):
        self.p.kill(); await self.p.wait(); await self.t


async def jusqua(cond, delai=60):
    fin = time.monotonic() + delai
    while not cond():
        if time.monotonic() > fin: raise TimeoutError('condition non atteinte')
        await asyncio.sleep(.1)


async def main():
    exe = ICI/'.esphome/build/garage-gateway/.pioenvs/garage-gateway/program'
    d = pathlib.Path(tempfile.mkdtemp(prefix='ha-e2e-'))
    (d/'configuration.yaml').write_text('homeassistant:\n  packages:\n    garage: !include garage.yaml\n')
    shutil.copy(ICI.parents[2]/'home-assistant/garage.yaml', d)
    carte, relais, hass = Carte(exe), Relais(), None
    try:
        await carte.demarre(); await relais.demarre()
        hass = await bootstrap.async_setup_hass(RuntimeConfig(config_dir=str(d), skip_pip=False))
        await hass.async_start()
        r = await hass.config_entries.flow.async_init('esphome', context={'source': config_entries.SOURCE_USER},
                                                      data={'host': '127.0.0.1', 'port': RELAIS})
        if r['type'] != 'create_entry': raise RuntimeError(f"ajout ESPHome : {r.get('errors') or r}")
        etat = lambda e: (s := hass.states.get(e)) and s.state
        pret = lambda: etat('button.porte_1') not in (None, 'unavailable') and hass.services.has_service('esphome', 'garage_gateway_door_press')
        await jusqua(pret)

        async def appuie(entite='button.porte_1'):
            try:
                await hass.services.async_call('button', 'press', {'entity_id': entite}, blocking=True)
            except HomeAssistantError as e:
                return str(e)
        nouveaux = lambda: (e := carte.emis[:], carte.emis.clear())[0]

        # Le defaut : le bouton natif d'ESPHome execute un appui vieux de 8 s.
        relais.coupe(); await appuie('button.garage_ancien_bouton'); await asyncio.sleep(8)
        avant = nouveaux(); relais.ouvre(); await asyncio.sleep(1)
        dit((avant, nouveaux()) == ([], [9]), 'defaut reproduit : le bouton natif emet 8 s apres l’appui')

        dit(await appuie() is None and nouveaux() == [1], 'ordre normal, porte 1')
        dit(await appuie('button.porte_2') is None and nouveaux() == [2], 'ordre normal, porte 2')

        relais.coupe(); t = asyncio.create_task(appuie()); await asyncio.sleep(1.5); relais.ouvre()
        dit(await t is None and nouveaux() == [1], 'retard de 1,5 s : accepte')

        relais.coupe(); t = asyncio.create_task(appuie()); await asyncio.sleep(7); relais.ouvre()
        err = await t; await asyncio.sleep(.5)
        dit(bool(err) and 'trop ancien' in err and nouveaux() == [], f'retard avant le ticket : refuse ({err})')

        # Coupure entre le ticket et l'ordre : le ticket arrive, l'ordre est retenu.
        relais.coupe('vers_ha'); t = asyncio.create_task(appuie()); await asyncio.sleep(.5)
        relais.coupe('vers_carte'); relais.ouvert['vers_ha'].set(); await asyncio.sleep(7); relais.ouvre()
        err = await t; await asyncio.sleep(.5)
        dit(bool(err) and 'trop ancien' in err and nouveaux() == [], 'retard apres le ticket : refuse')

        await asyncio.gather(appuie(), appuie('button.porte_2'))
        dit(sorted(nouveaux()) == [1, 2], 'les deux portes en meme temps : une emission chacune')

        await asyncio.gather(appuie(), appuie())
        n = nouveaux(); dit(n in ([1], [1, 1]), f'double appui rapide : {len(n)} emission(s), jamais plus que d’appuis')

        relais.coupe(); ts = [asyncio.create_task(appuie()) for _ in range(3) if not await asyncio.sleep(.5)]
        await asyncio.sleep(7); relais.ouvre(); await asyncio.gather(*ts); await asyncio.sleep(.5)
        dit(nouveaux() == [], 'trois appuis pendant une coupure : aucune emission')

        async def regle(dom, service, **k):
            await hass.services.async_call(dom, service, k, blocking=True); await asyncio.sleep(.3)
            return (carte.reveils[:], carte.reveils.clear())[0]
        choix, maj = 'select.garage_reactivite', 'switch.garage_mode_mise_a_jour'
        depart = lambda: regle('select', 'select_option', entity_id=choix, option='Immédiate')  # un essai precedent a pu l'enregistrer
        await depart()
        for nom, ms in (('Normale (1 s)', 1000), ('Immédiate', 0), ('Économe (2 s)', 2000)):
            dit(await regle('select', 'select_option', entity_id=choix, option=nom) == [ms], f'reactivite : {nom}')
        dit(await regle('switch', 'turn_on', entity_id=maj) == [0], 'mode mise a jour : ecoute continue')
        dit(await depart() == [], 'reactivite changee pendant la mise a jour : attend la fin du mode')
        dit(await regle('switch', 'turn_off', entity_id=maj) == [0], 'fin du mode : reactivite choisie, immediate')
        for nom, ms in (('Normale (1 s)', 1000), ('Économe (2 s)', 2000)):
            await regle('select', 'select_option', entity_id=choix, option=nom)
            await regle('switch', 'turn_on', entity_id=maj)
            dit(await regle('switch', 'turn_off', entity_id=maj) == [ms], f'fin du mode : {nom}')

        # Redemarrage entre le ticket et l'ordre.
        tk = (await hass.services.async_call('esphome', 'garage_gateway_door_ticket', {'door': 1}, blocking=True, return_response=True))['ticket']
        await carte.arrete(); await jusqua(lambda: etat('button.porte_1') == 'unavailable')
        dit(True, 'carte arretee : bouton indisponible')
        await carte.demarre(); await jusqua(pret, 120)
        async def presse(**k):
            try: await hass.services.async_call('esphome', 'garage_gateway_door_press', k, blocking=True)
            except HomeAssistantError as e: return str(e)
        dit('trop ancien' in (await presse(door=1, ticket=tk, elapsed_ms=0) or '') and nouveaux() == [], 'redemarrage : ancien ticket refuse, rien n’est emis')
        dit(await appuie() is None and nouveaux() == [1], 'redemarrage : un nouvel appui marche')
        dit(etat(choix) == 'Économe (2 s)' and carte.reveils[-1:] == [2000], 'redemarrage : reactivite gardee, 2 s')
        for nom, ms in (('Normale (1 s)', 1000), ('Immédiate', 0)):
            await regle('select', 'select_option', entity_id=choix, option=nom)
            await carte.arrete(); await jusqua(lambda: etat('button.porte_1') == 'unavailable')
            carte.reveils.clear()
            await carte.demarre(); await jusqua(pret, 120)
            dit(etat(choix) == nom and carte.reveils[-1:] == [ms], f'redemarrage : reactivite gardee, {nom}')
    finally:
        relais.ouvre()
        if hass: await hass.async_stop(force=True)
        await carte.arrete(); shutil.rmtree(d, ignore_errors=True)
    print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')


logging.basicConfig(level=logging.ERROR)
asyncio.run(main())
sys.exit(bool(echecs))
