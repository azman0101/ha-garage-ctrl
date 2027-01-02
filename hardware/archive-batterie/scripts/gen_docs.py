#!/usr/bin/env python3
"""Genere docs/B2-table-connexions.md depuis circuit.py (meme source que le schema et la carte)."""
import os,circuit as K
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o=['# B2 – Table de connexions (générée, ne pas éditer)','','> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).','','Produite par `scripts/gen_docs.py` à partir de `scripts/circuit.py`.','','## Par composant','']
for b,t in K.BLOCKS.items():
    o+=[f'### {t}','','| Réf. | Valeur | Broche → net | Rôle |','|---|---|---|---|']
    for c in K.P:
        if c['blk']==b: o.append(f"| {c['ref']}{' (non monté)' if c['dnp'] else ''} | {c['val']} | "+', '.join(f"{k}→{v or 'NC'}" for k,v in c['pins'].items())+f" | {c['role']} |")
    o.append('')
o+=['## Par net','','| Net | Broches |','|---|---|']+[f"| {n} | "+', '.join(f'{r}.{k}' for r,k in q)+' |' for n,q in sorted(K.nets().items())]
open(HW+'/docs/B2-table-connexions.md','w').write('\n'.join(o)+'\n')
