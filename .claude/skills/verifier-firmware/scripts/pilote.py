#!/usr/bin/env python3
"""Firmware compile pour PC et vrai Home Assistant, pilotes par l'API web. Emploi : voir SKILL.md.

    pilote.py gestes | ordres [periode de reveil en s] | secrets
"""
import asyncio, json, os, pathlib, re, secrets, shutil, struct, sys, tempfile, time
import aiohttp

RACINE = pathlib.Path(__file__).resolve().parents[4]
EXE = RACINE/'firmware/gateway/test/.esphome/build/garage-gateway/.pioenvs/garage-gateway/program'
HA = 'http://127.0.0.1:8123'
MODE, PERIODE = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0
journal = []                                               # tout ce que dit la carte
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


def codes(d):
    """Codes des deux portes, lus dans la memoire de la carte : format, numero, code 1, code 2."""
    return [f'{c & 0xFFFFFF:06X}' for c in struct.unpack_from('<4I', (d/'memoire/portes_a').read_bytes())[2:]]


async def sans_trace(d, s, post):
    """Un compte standard essaie tout. Puis les codes sont cherches partout dans Home Assistant."""
    avant, ok = codes(d), True
    def dit(bon, texte):
        nonlocal ok
        ok &= bon; print('ok   ' if bon else 'ECHEC', texte, flush=True)
    ws = await s.ws_connect(HA + '/api/websocket'); n = 0
    await ws.receive_json(); await ws.send_json(dict(type='auth', access_token=s.headers['Authorization'][7:])); await ws.receive_json()
    async def commande(**k):
        nonlocal n
        n += 1; await ws.send_json(dict(id=n, **k))
        return await ws.receive_json()
    passe = secrets.token_hex()
    u = (await commande(type='config/auth/create', name='Standard', group_ids=['system-users']))['result']['user']
    await commande(type='config/auth_provider/homeassistant/create', user_id=u['id'], username='standard', password=passe)
    _, f = await post('/auth/login_flow', json=dict(client_id=HA + '/', handler=['homeassistant', None], redirect_uri=HA + '/'))
    _, f = await post('/auth/login_flow/' + f['flow_id'], json=dict(client_id=HA + '/', username='standard', password=passe))
    _, x = await post('/auth/token', data=dict(client_id=HA + '/', grant_type='authorization_code', code=f['result']))
    std = {'Authorization': 'Bearer ' + x['access_token']}
    async with s.post(HA + '/api/config/config_entries/flow', json=dict(handler='esphome'), headers=std) as r: dit(r.status in (401, 403), f'compte standard, sans droits d’administrateur : {r.status}')
    async with s.get(HA + '/api/services', headers=std) as r: actions = next(x['services'] for x in await r.json() if x['domain'] == 'esphome')
    async with s.get(HA + '/api/states', headers=std) as r: etats = await r.json()
    print('     actions :', ', '.join(sorted(a.removeprefix('garage_gateway_') for a in actions)))
    for nom, k in (('set_code', dict(door=1, code='A1B2C4')), ('show_codes', {}), ('new_code', dict(door=1))):
        async with s.post(f'{HA}/api/services/esphome/garage_gateway_{nom}', json=k, headers=std) as r: dit(r.status == 400, f'compte standard, action {nom} : refusee ({r.status})')
    faits = 0
    for e in etats:                                        # il actionne tout ce qui lui est permis
        i = e['entity_id']; dom = i.split('.')[0]
        suite = {'button': [('press', {})], 'switch': [('turn_off', {}), ('turn_on', {})],
                 'number': [('set_value', {'value': e['attributes'].get(m)}) for m in ('min', 'max')],
                 'select': [('select_option', {'option': o}) for o in e['attributes'].get('options', [])]}.get(dom, [])
        for service, k in suite:
            async with s.post(f'{HA}/api/services/{dom}/{service}', json=dict(entity_id=i, **k), headers=std) as r: faits += 1
    await asyncio.sleep(2)
    dit(faits > 30 and codes(d) == avant, f'compte standard : {faits} commandes envoyees, codes de la carte inchanges')
    async with s.get(HA + '/api/config/config_entries/entry') as r: entree = next(x['entry_id'] for x in await r.json() if x['domain'] == 'esphome')
    async with s.get(f'{HA}/api/diagnostics/config_entry/{entree}') as r: diag = await r.text(); dit(r.status == 200, 'diagnostic lu')
    async with s.get(HA + '/api/states') as r: diag += await r.text()
    (d/'diagnostic.json').write_text(diag); (d/'carte.txt').write_bytes(b''.join(journal))
    formes = [f for c in avant for f in (c, str(int(c, 16)), str(24 << 24 | int(c, 16)))]
    lus = [p for p in d.rglob('*') if p.is_file() and 'memoire' not in p.parts]
    assert any(p.name.startswith('home-assistant_v2.db') and p.stat().st_size for p in lus)
    def contient(p, f): return f.lower().encode() in p.read_bytes().lower()
    temoin = [p.name for p in lus if contient(p, 'garage_gateway') or contient(p, 'porte_1')]
    trouves = sorted({p.name for p in lus for f in formes if contient(p, f)})
    dit(not trouves and {'sortie.txt', 'diagnostic.json'} <= set(temoin) and any('.db' in x for x in temoin),
        f'codes cherches dans {len(lus)} fichiers (base, journaux, diagnostic, etats) : {trouves or "aucun"}')
    await ws.close()
    if not ok: raise SystemExit('ECHEC')
    print('TOUT EST BON')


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
                                        'http:\napi:\nconfig:\nonboarding:\nsystem_log:\nlogbook:\nhistory:\ndiagnostics:\nlogger:\n  default: debug\nrecorder:\n  commit_interval: 0\n'
                                        if MODE == 'secrets' else 'homeassistant:\n  packages:\n    garage: !include garage.yaml\n    essai: !include essai.yaml\n'
                                        'http:\napi:\nconfig:\nonboarding:\nsystem_log:\nlogger:\n  default: warning\n')
    (d/'memoire').mkdir()
    carte = await asyncio.create_subprocess_exec(EXE, stdout=-1, stderr=-2, env=os.environ | {'GARAGE_MEMOIRE': str(d/'memoire'), 'ESPHOME_PREFDIR': str(d/'memoire')})
    async def lit():
        async for l in carte.stdout:
            if l.startswith((b'EMISSION', b'LED', b'REVEIL')): vus.append((time.monotonic(), l.decode().strip()))
            journal.append(l)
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

            if MODE == 'secrets': return await sans_trace(d, s, post)

            serv = lambda nom, dom='esphome', **k: post(f'/api/services/{dom}/{nom}', json=k)
            appuis = lambda un, creux=0, deux=0: serv('garage_gateway_appuis', attente=100, un=un, creux=creux, deux=deux)
            porte = lambda n: serv('press', 'button', entity_id=f'button.porte_{n}')
            await serv('garage_gateway_simuler', boot=False, reseau=True, panne=False); await asyncio.sleep(3)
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
                    ('Réactivité 1 s', serv('select_option', 'select', entity_id='select.garage_reactivite', option='Normale (1 s)')),
                    ('Porte 2 désactivée', serv('turn_off', 'switch', entity_id='switch.garage_porte_2_active'), porte(2), serv('turn_on', 'switch', entity_id='switch.garage_porte_2_active'))):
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


if MODE not in ('gestes', 'ordres', 'secrets'): sys.exit(__doc__)
asyncio.run(main())
