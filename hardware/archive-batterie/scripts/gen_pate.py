#!/usr/bin/env python3
"""Pochoir pour l'assemblage partiel : pas de pate sur les pieces que le fabricant ne pose pas (voir MONTEES dans circuit.py).
gen_pate.py SORTIE.kicad_pcb            copie de la carte, sans pate sur ces pieces
gen_pate.py --verifier COMPLET PARTIEL  compare les deux calques de pate a la carte"""
import os,re,sys,pcbnew as p,circuit as K
from collections import Counter
b=p.LoadBoard(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/garage-gateway.kicad_pcb')
M={c['ref'] for c in K.MONTEES}
pate=lambda garde: [d for f in b.GetFootprints() if garde(f.GetReference()) for d in f.Pads() if d.IsOnLayer(p.F_Paste)]
if sys.argv[1]=='--verifier':
    def ouvertures(f):
        """(position, forme) de chaque ouverture, en comptant les doublons"""
        s=open(f).read(); forme=dict(re.findall(r'%ADD(\d+)([^*]*)\*%',s)); o=Counter(); d=None
        if 'G36' in s or 'D01*' in s.split('%LPD*%')[-1]: sys.exit('ECHEC : calque de pate avec des traces, controle impossible')
        for l in s.splitlines():
            if m:=re.fullmatch(r'D(\d+)\*',l): d=forme[m[1]]
            elif m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',l): o[int(m[1]),int(m[2]),d]+=1
        return o
    def positions(o): return Counter((x,y) for x,y,_ in o.elements())
    attendu=lambda garde: Counter((d.GetPosition().x,-d.GetPosition().y) for d in pate(garde))   # nm, comme le format 4.6 mm
    c,a=map(ouvertures,sys.argv[2:4])
    if a-c or positions(c)!=attendu(lambda r:True) or positions(a)!=attendu(lambda r:r in M): sys.exit('ECHEC : ouvertures de pate inattendues')
    print(f'pate : {c.total()} ouvertures, {a.total()} pour assemblage partiel, sans',', '.join(sorted({d.GetParentFootprint().GetReference() for d in pate(lambda r:r not in M)})))
else:
    for d in pate(lambda r:r not in M):
        s=d.GetLayerSet(); s.RemoveLayer(p.F_Paste); d.SetLayerSet(s)
    p.SaveBoard(sys.argv[1],b)
