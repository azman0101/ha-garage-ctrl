#!/usr/bin/env python3
"""BOM et CPL au format JLCPCB (fab/jlcpcb/). Exclus : pieces non montees, U1 et J2 (soudure manuelle).
Corrections de rotation : voir JLC dans circuit.py."""
import os,csv,math,pcbnew as p,circuit as K
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=HW+'/fab/jlcpcb/'
b=p.LoadBoard(HW+'/garage-gateway.kicad_pcb'); L=[c for c in K.P if c['lcsc'] and not c['dnp'] and c['ref'] not in K.MANUEL]
g={}
for c in L: g.setdefault(c['lcsc'],[]).append(c)
with open(O+'garage-gateway-BOM-JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for k,v in g.items(): w.writerow([v[0]['mpn'],','.join(c['ref'] for c in v),v[0]['fp'].split(':')[1],k])
with open(O+'garage-gateway-CPL-JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for c in L:
        q=b.FindFootprintByReference(c['ref']); a=q.GetOrientationDegrees(); r=math.radians(a); rot,dx,dy=K.JLC.get(c['lcsc'],(0,0,0))
        x=p.ToMM(q.GetPosition().x)+dx*math.cos(r)-dy*math.sin(r); y=-p.ToMM(q.GetPosition().y)+dx*math.sin(r)+dy*math.cos(r)
        w.writerow([c['ref'],f'{x:.4f}mm',f'{y:.4f}mm','Top',f'{(a+rot)%360:g}'])
print(len(L),'pieces placees,',len(g),'references')
