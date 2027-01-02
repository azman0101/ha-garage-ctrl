#!/usr/bin/env python3
"""Vrai Home Assistant + ESPHome compile pour le PC, relies par un relais TCP qui simule une coupure.

    esphome compile test/host.yaml
    python3.14 test/e2e.py     # dans un environnement ou homeassistant est installe
"""
import asyncio, logging, os, pathlib, re, shutil, sys, tempfile, time, zlib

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
    def __init__(self, exe, memoire): self.exe, self.memoire, self.emis, self.reveils, self.repetitions = exe, memoire, [], [], []

    async def demarre(self):
        self.p = await asyncio.create_subprocess_exec(self.exe, stdout=asyncio.subprocess.PIPE,
                                                      env=os.environ | {'GARAGE_MEMOIRE': self.memoire, 'ESPHOME_PREFDIR': self.memoire})
        self.t = asyncio.create_task(self.lit())

    async def lit(self):
        async for l in self.p.stdout:
            if l.startswith(b'EMISSION'): self.emis.append(int(l.split()[1])); self.repetitions.append(int(l.split()[2]))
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
    (d/'memoire').mkdir()
    carte, relais, hass = Carte(exe, str(d/'memoire')), Relais(), None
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

        # Reglages. Chaque entite est cherchee par son nom affiche.
        def ent(nom):
            return next(e for e in hass.states.async_all() if e.attributes.get('friendly_name') == 'Garage ' + nom).entity_id
        lu = lambda nom: etat(ent(nom))
        async def regle(nom, v):
            """Change un reglage et rend les reveils demandes a la radio."""
            e = ent(nom); dom = e.split('.')[0]
            service, k = {'number': ('set_value', {'value': v}), 'select': ('select_option', {'option': v}),
                          'switch': ('turn_on' if v else 'turn_off', {}), 'button': ('press', {})}[dom]
            await hass.services.async_call(dom, service, {'entity_id': e, **k}, blocking=True); await asyncio.sleep(.3)
            return (carte.reveils[:], carte.reveils.clear())[0]
        async def redemarre():
            await carte.arrete(); await jusqua(lambda: etat('button.porte_1') == 'unavailable')
            carte.reveils.clear()
            await carte.demarre(); await jusqua(pret, 120); await asyncio.sleep(.5)
        AGE, REACT, MAJ, FOIS = "Âge maximal d'un ordre", 'Réactivité', 'Mode mise à jour', 'Répétitions de la trame'
        defauts = {AGE: 5, FOIS: 20, 'Puissance Thread': 9, "Durée d'affichage de la LED": 120, 'Durée du mode mise à jour': 15,
                   'Redémarrage sans Home Assistant (0 = jamais)': 1, REACT: 'Immédiate', 'Niveau du journal': 'Infos', 'LED active': 'on',
                   'Porte 1 active': 'on', 'Porte 2 active': 'on', 'BOOT, 1 appui': 'Porte 1', 'BOOT, 2 appuis': 'Porte 2', 'Portes à reconfigurer': 'off'}
        egal = lambda nom, v: float(lu(nom)) == v if isinstance(v, (int, float)) else lu(nom) == v
        ecarts = lambda voulu: [(n, lu(n)) for n, v in voulu.items() if not egal(n, v)]
        dit(not ecarts(defauts) and carte.reveils[-1:] == [0], f'carte neuve : valeurs par defaut, ecoute permanente {ecarts(defauts)}')
        actions = {x for x in hass.services.async_services()['esphome'] if x.startswith('garage_gateway')}
        dit(not any('code' in x for x in actions), 'aucune action ne lit ni ne change un code')
        dit(not [e.entity_id for e in hass.states.async_all() if re.search('code|apprent', str(e.attributes.get('friendly_name')), re.I)], 'aucune entite ne concerne les codes')

        # Les trois reactivites : tout de suite, a la sortie du mode mise a jour, puis apres un redemarrage.
        for nom, ms, depart in (('Normale (1 s)', 1000, 'Immédiate'), ('Économe (2 s)', 2000, 'Immédiate'), ('Immédiate', 0, 'Économe (2 s)')):
            await regle(REACT, depart)
            a = await regle(REACT, nom), await regle(MAJ, True), await regle(MAJ, False)
            await regle(REACT, depart); await regle(MAJ, True)
            b = await regle(REACT, nom), await regle(MAJ, False)
            await redemarre()
            dit(a == ([ms], [0], [ms]) and b == ([], [ms]), f'{nom} : appliquee, suspendue par la mise a jour, puis reprise {a} {b}')
            dit(lu(REACT) == nom and lu(MAJ) == 'off' and carte.reveils[-1:] == [ms], f'{nom} : gardee apres un redemarrage')

        # Bornes et combinaisons : la carte garde l'ancienne valeur.
        for nom, v in (('Économe (2 s)', 4), ('Économe (2 s)', 2), ('Normale (1 s)', 2)):
            await regle(AGE, 5); await regle(REACT, nom); await regle(AGE, v)
            dit(egal(AGE, 5), f'age de {v} s refuse avec « {nom} »')
        await regle(REACT, 'Immédiate'); await regle(AGE, 2); await regle(REACT, 'Économe (2 s)')
        dit(lu(REACT) == 'Immédiate' and egal(AGE, 2), '« Économe (2 s) » refusee avec un age de 2 s')
        for nom, v in ((AGE, 6), (AGE, 1), (FOIS, 41), (FOIS, 4)):
            try: await regle(nom, v); refus = False
            except HomeAssistantError: refus = True
            dit(refus, f'{nom} = {v} : refuse')

        nouveaux(); carte.repetitions.clear()
        relais.coupe(); t = asyncio.create_task(appuie()); await asyncio.sleep(3); relais.ouvre()
        err = await t; await asyncio.sleep(.5)
        dit(bool(err) and 'trop ancien' in err and nouveaux() == [], 'age de 2 s : un appui vieux de 3 s est refuse')
        await regle(FOIS, 7)
        dit(await appuie() is None and carte.repetitions == [7] and nouveaux() == [1], 'repetitions : 7 trames')

        await regle('Porte 2 active', False)
        err = await appuie('button.porte_2')
        dit(bool(err) and 'desactivee' in err and nouveaux() == [], f'porte desactivee : refus clair ({err})')

        # Tout change, puis tout est relu apres une coupure de courant.
        change = {AGE: 3, FOIS: 40, 'Puissance Thread': 0, "Durée d'affichage de la LED": 600, 'Durée du mode mise à jour': 60,
                  'Redémarrage sans Home Assistant (0 = jamais)': 0, REACT: 'Normale (1 s)', 'Niveau du journal': 'Débogage',
                  'BOOT, 1 appui': 'Porte 2', 'BOOT, 2 appuis': 'Rien'}
        for n, v in change.items(): await regle(n, v)
        await regle('LED active', False)
        change |= {'LED active': 'off', 'Porte 1 active': 'on', 'Porte 2 active': 'off'}

        tk = (await hass.services.async_call('esphome', 'garage_gateway_door_ticket', {'door': 1}, blocking=True, return_response=True))['ticket']
        await redemarre()
        async def presse(**k):
            try: await hass.services.async_call('esphome', 'garage_gateway_door_press', k, blocking=True)
            except HomeAssistantError as e: return str(e)
        dit(nouveaux() == [], 'coupure de courant : aucune emission au retour')
        dit('trop ancien' in (await presse(door=1, ticket=tk, elapsed_ms=0) or '') and nouveaux() == [], 'redemarrage : ancien ticket refuse, rien n’est emis')
        dit(await appuie() is None and nouveaux() == [1], 'redemarrage : un nouvel appui marche')
        dit(not ecarts(change), f'redemarrage : tous les reglages gardes {ecarts(change)}')

        await regle('Réglages par défaut', None)
        voulu = defauts | {'Porte 2 active': 'off', 'BOOT, 1 appui': 'Porte 2', 'BOOT, 2 appuis': 'Rien'}
        dit(not ecarts(voulu), f'reglages par defaut : ni porte reactivee, ni BOOT change {ecarts(voulu)}')

        # Memoire abimee : bloquee, meme apres un redemarrage, jusqu'a l'ordre USB.
        for k in ('portes_a', 'portes_b'): (d/'memoire'/k).write_bytes(b'abime')
        for _ in range(2): await redemarre()
        err = await appuie()
        dit(bool(err) and 'reconfigurer' in err and nouveaux() == [] and lu('Portes à reconfigurer') == 'on', f'memoire abimee : emission bloquee ({err})')
        await regle('Porte 1 active', True); await regle('BOOT, 1 appui', 'Porte 1')
        dit(lu('Porte 1 active') == 'off' and lu('BOOT, 1 appui') == 'Rien' and await appuie() and nouveaux() == [], 'memoire abimee : Home Assistant ne debloque rien')
        ordre = 'RESET B1B2C4 C1B2C4'
        await hass.services.async_call('esphome', 'garage_gateway_usb', {'ligne': f'{ordre} {zlib.crc32(ordre.encode()):08X}'}, blocking=True)
        await asyncio.sleep(1); await redemarre()
        dit(await appuie() is None and nouveaux() == [1] and lu('Portes à reconfigurer') == 'off', 'reconfiguree par USB : la porte 1 repond')
    finally:
        relais.ouvre()
        if hass: await hass.async_stop(force=True)
        await carte.arrete(); shutil.rmtree(d, ignore_errors=True)
    print('TOUT EST BON' if not echecs else f'{echecs} ECHEC(S)')


logging.basicConfig(level=logging.ERROR)
asyncio.run(main())
sys.exit(bool(echecs))
