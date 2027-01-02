#!/usr/bin/env python3
"""Stock, categorie et prix indicatif des pieces posees par le fabricant. Lecture seule, sans dependance.

    python3 pieces.py --depot . --cartes 5           # toutes les pieces de circuit.py
    python3 pieces.py --chercher "MICRF113" [-n 10]  # recherche libre
"""
import argparse
import datetime as dt
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = 'https://jlcsearch.tscircuit.com/api/search?'
AGE_MAX = 3                   # jours
FRAIS = 3                     # USD par reference « extended » et par commande


def chercher(q, n=10):
    req = urllib.request.Request(API + urllib.parse.urlencode({'q': q, 'limit': n}), headers={'User-Agent': 'verifier-pieces'})
    for essai in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)['components']
        except OSError:
            if essai == 2: raise
            time.sleep(2 * (essai + 1))


def categorie(c): return 'basic' if c['is_basic'] else 'preferred' if c['is_preferred'] else 'extended'
def net(s): return ''.join(x for x in s.upper() if x.isalnum())


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--depot', default='.'); a.add_argument('--carte', choices=['usb', 'batterie'], default='usb')
    a.add_argument('--cartes', type=int, default=5)
    a.add_argument('--chercher'); a.add_argument('-n', type=int, default=10)
    a = a.parse_args()
    if a.cartes < 1: sys.exit('--cartes : 1 ou plus')
    if a.chercher:
        for c in chercher(a.chercher, a.n):
            print(f"C{c['lcsc']:<9} {c['mfr']:<26} {c['package']:<12} {categorie(c):<9} stock {c['stock']:<9} {c['price']} USD  {c['description'][:90]}")
        return 0
    sys.path.insert(0, str(Path(a.depot)/'hardware'/('usb/scripts' if a.carte == 'usb' else 'archive-batterie/scripts'))); sys.dont_write_bytecode = True
    import circuit
    groupes = {}
    for c in circuit.MONTEES: groupes.setdefault((c['lcsc'], c['mpn']), []).append(c['ref'])
    bloque, alertes, ext, total, vieux = [], [], 0, 0., []
    print(f'| Repères | Référence | LCSC | Catégorie | Besoin | Stock | Relevé | Prix unitaire |\n|---|---|---|---|---|---|---|---|')
    for (lcsc, mpn), refs in groupes.items():
        besoin = len(refs) * a.cartes
        nom = f"{', '.join(refs)} ({mpn}, {lcsc})"
        try: c = next((c for c in chercher(lcsc, 5) if f"C{c['lcsc']}" == lcsc), None)
        except (OSError, ValueError, KeyError) as e:
            c = None; bloque.append(f'{nom} : pas de réponse du catalogue ({type(e).__name__})')
        else:
            if c is None: bloque.append(f'{nom} : absente du catalogue, à chercher sur jlcpcb.com')
        if c is None: print(f"| {', '.join(refs)} | {mpn} | {lcsc} | ? | {besoin} | inconnu | ? | ? |"); continue
        stock, cat = c.get('stock'), categorie(c)
        ext += cat == 'extended'; total += (c['price'] or 0) * besoin
        releve = (c.get('stock_checked_at') or '')[:10]
        age = (dt.datetime.now(dt.timezone.utc).date() - dt.date.fromisoformat(releve)).days if releve else None
        if age is None or age > AGE_MAX: vieux.append(f"{', '.join(refs)} ({releve or 'sans date'})")
        print(f"| {', '.join(refs)} | {mpn} | {lcsc} | {cat} | {besoin} | {'inconnu' if stock is None else stock} | {releve or '?'} | {c['price']} USD |")
        if net(c['mfr']) != net(mpn): bloque.append(f"{nom} : le catalogue donne « {c['mfr']} »")
        if stock is None: alertes.append(f'{nom} : stock inconnu')
        elif stock < besoin: bloque.append(f'{nom} : stock {stock}, besoin {besoin}')
        elif stock < 10 * besoin or stock < 1000: alertes.append(f'{nom} : stock faible, {stock} pour un besoin de {besoin}')
        if c.get('is_standard_only'): alertes.append(f'{nom} : impose l’assemblage « Standard », plus cher')
    print(f'\n{len(groupes)} références, {a.cartes} cartes. Pièces : environ {total:.2f} USD. Frais de chargement : {ext} extended × {FRAIS} = environ {ext * FRAIS} USD en assemblage « Economic », à confirmer dans le devis.')
    if vieux: alertes.append(f'relevés de plus de {AGE_MAX} jours, à confirmer sur jlcpcb.com : ' + ', '.join(vieux))
    if circuit.MANUEL: print('Hors liste : ' + ', '.join(sorted(circuit.MANUEL)) + ' (soudés à la main), à vérifier séparément.')
    for titre, l in (('BLOQUANT', bloque), ('À surveiller', alertes)):
        for x in l: print(f'{titre} : {x}')
    return bool(bloque)


if __name__ == '__main__': sys.exit(main())
