#!/usr/bin/env python3
"""Firmware compile pour PC et vrai Home Assistant, pilotes par l'API web. Emploi : voir SKILL.md.

    pilote.py gestes | ordres [periode de reveil en s]
"""
import asyncio, json, os, pathlib, re, secrets, shutil, sys, tempfile, time
import aiohttp

RACINE = pathlib.Path(__file__).resolve().parents[4]
EXE = RACINE/'firmware/gateway/test/.esphome/build/garage-gateway/.pioenvs/garage-gateway/program'
HA = 'http://127.0.0.1:8123'
MODE, PERIODE = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0
vus = []                                                   # (instant, ligne) : LED, EMISSION, REVEIL


async def relais(r, w):
    """Les octets vers la carte attendent le reveil suivant, comme chez le routeur Thread."""
    try: r2, w2 = await asyncio.open_connection('127.0.0.1', 16053)
    except OSError: return w.close()
    async def copie(a, b, attend):
        while x := await a.read(65536):
            if attend and PERIODE: await asyncio.sleep(PERIODE - time.monotonic() % PERIODE)
            b.write(x); await b.drain()
        b.close()
    await asyncio.gather(copie(r, w2, True), copie(r2, w, False), return_exceptions=True)


async def main():
    d = pathlib.Path(tempfile.mkdtemp(prefix='ha-pilote-')); print('dossier', d)
    shutil.copy(RACINE/'home-assistant/garage.yaml', d)
    doc = (RACINE/'hardware/docs/F-mesures-prototype.md').read_text()
    essai = re.search(r'```yaml\n(script:.*?)```', doc, re.S)[1]
    for a, b in (('count: 60', 'count: 12'), ('range(10000, 13001)', 'range(2500, 5501)')):
        assert a in essai, a
        essai = essai.replace(a, b)
    (d/'essai.yaml').write_text(essai)
    (d/'configuration.yaml').write_text('homeassistant:\n  packages:\n    garage: !include garage.yaml\n    essai: !include essai.yaml\n'
                                        'http:\napi:\nconfig:\nonboarding:\nsystem_log:\nlogger:\n  default: warning\n')
    carte = await asyncio.create_subprocess_exec(EXE, stdout=-1, stderr=-3)
    async def lit():
        async for l in carte.stdout:
            if l.startswith((b'EMISSION', b'LED', b'REVEIL')): vus.append((time.monotonic(), l.decode().strip()))
    lecture = asyncio.create_task(lit())
    serveur = await asyncio.start_server(relais, '127.0.0.1', 16054)
    bin_ = pathlib.Path(sys.executable).parent
    with open(d/'sortie.txt', 'w') as log:
        ha = await asyncio.create_subprocess_exec(bin_/'hass', '-c', d, stdout=log, stderr=log, env=os.environ | {'PATH': f'{bin_}:{os.environ["PATH"]}'})
    try:
        async with aiohttp.ClientSession() as s:
            async def post(url, **k):
                async with s.post(HA + url, timeout=aiohttp.ClientTimeout(600), **k) as r: return r.status, json.loads(await r.text() or 'null')
            async def etat(e):
                async with s.get(HA + '/api/states/' + e) as r: return (await r.json())['state'] if r.status == 200 else None
            async def attend(f, quoi):
                for _ in range(600):
                    try:
                        if await f(): return
                    except aiohttp.ClientError: pass
                    await asyncio.sleep(.5)
                raise TimeoutError(quoi)
            async def pret():
                async with s.get(HA + '/api/onboarding') as r: return r.status == 200
            await attend(pret, 'demarrage de Home Assistant')
            _, x = await post('/api/onboarding/users', json=dict(client_id=HA + '/', name='Essai', username='essai', password=secrets.token_hex(), language='fr'))
            _, x = await post('/auth/token', data=dict(client_id=HA + '/', grant_type='authorization_code', code=x['auth_code']))
            s.headers['Authorization'] = 'Bearer ' + x['access_token']
            _, x = await post('/api/config/config_entries/flow', json=dict(handler='esphome'))
            _, x = await post('/api/config/config_entries/flow/' + x['flow_id'], json=dict(host='127.0.0.1', port=16054)); print('ajout :', x['type'])
            async def boutons(): return await etat('button.porte_1') not in (None, 'unavailable')
            await attend(boutons, 'button.porte_1 absent : lire sortie.txt'); await asyncio.sleep(4)

            if MODE == 'ordres':
                n = len(vus); await post('/api/services/script/essai_reveil_thread', json={})
                refus, total, erreur = 0, 0, False
                for l in (d/'sortie.txt').read_text().splitlines():
                    if 'trop ancien' in l: erreur = True
                    if m := re.search(r'(Essai \d+ : ticket .*? ms, fin à \d+ ms)', l):
                        print(' ', m[1], ': REFUS' if erreur else ': accepté'); refus += erreur; total += 1; erreur = False
                return print(f'réveil {PERIODE:g} s : {refus} refus sur {total}, {sum("EMISSION" in l for _, l in vus[n:])} émissions')

            serv = lambda nom, dom='esphome', **k: post(f'/api/services/{dom}/{nom}', json=k)
            appuis = lambda un, creux=0, deux=0: serv('garage_gateway_appuis', attente=100, un=un, creux=creux, deux=deux)
            porte = lambda n: serv('press', 'button', entity_id=f'button.porte_{n}')
            await serv('garage_gateway_simuler', boot=False, reseau=True, batterie=False); await asyncio.sleep(3)
            for nom, *suite in (
                    ('Bouton Porte 1', porte(1)), ('Bouton Porte 2', porte(2)),
                    ('BOOT, 1 appui', appuis(120)), ('BOOT, 2 appuis', appuis(120, 150, 120)), ('BOOT, 30 ms', appuis(30)),
                    ('BOOT, réappui 0,6 s après', appuis(120), .72, appuis(120)), ('BOOT, réappui 3 s après', appuis(120), 3.2, appuis(120)),
                    ('BOOT, rebond et paquets', serv('garage_gateway_rebond', un=700, creux=400, deux=200)),
                    ('Porte 2 pendant l’attente de BOOT', appuis(120), .5, porte(2)),
                    ('Ticket inventé', serv('garage_gateway_door_press', door=1, ticket=12345, elapsed_ms=0)),
                    ('Réactivité 2 s', serv('select_option', 'select', entity_id='select.garage_reactivite', option='Économe (2 s)')),
                    ('Réactivité inconnue', serv('select_option', 'select', entity_id='select.garage_reactivite', option='3 s')),
                    ('Mode mise à jour', serv('turn_on', 'switch', entity_id='switch.garage_mode_mise_a_jour')),
                    ('Fin du mode', serv('turn_off', 'switch', entity_id='switch.garage_mode_mise_a_jour')),
                    ('Réactivité 1 s', serv('select_option', 'select', entity_id='select.garage_reactivite', option='Normale (1 s)'))):
                n, t, rep = len(vus), time.monotonic(), []
                for x in suite:
                    if isinstance(x, float): await asyncio.sleep(x)
                    else:
                        st, r = await x
                        if st != 200: rep.append(f'HA {st} {r.get("message", "") if r else ""}')
                await asyncio.sleep(3)
                led = sum(l.startswith('LED 1') for _, l in vus[n:])
                print(f'{nom} -> ' + (', '.join([f'{l} à {a - t:.1f} s' for a, l in vus[n:] if not l.startswith('LED')] + [f'{led} éclat(s)'] * bool(led) + rep) or 'rien'), flush=True)
    finally:
        serveur.close(); carte.kill(); ha.terminate(); await ha.wait(); lecture.cancel()


if MODE not in ('gestes', 'ordres'): sys.exit(__doc__)
asyncio.run(main())
