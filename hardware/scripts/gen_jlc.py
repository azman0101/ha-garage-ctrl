#!/usr/bin/env python3
"""BOM et CPL au format JLCPCB (fab/jlcpcb/). Exclus : pieces non montees, U1 et J2 (soudure manuelle).
Rotations : l'orientation zero de JLCPCB differe de celle de KiCad pour certains boitiers. Corrections obtenues en
superposant nos pastilles, numero par numero, a celles de la bibliotheque officielle JLCEDA/EasyEDA
(https://easyeda.com, https://lceda.cn)."""
import os,csv,math,pcbnew as p,circuit as K
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=HW+'/fab/jlcpcb/'
MANUEL={'U1','J2'}
ROT={'C2827654':270,'C424093':270,'C39051':180,'C15127':180,'C7420339':180,'C481380':180}   # degres, sens trigo
OFF={'C165948':(0,1.575)}                                                                  # mm, repere empreinte, y vers le haut
b=p.LoadBoard(HW+'/garage-gateway.kicad_pcb'); L=[c for c in K.P if c['lcsc'] and not c['dnp'] and c['ref'] not in MANUEL]
g={}
for c in L: g.setdefault(c['lcsc'],[]).append(c)
with open(O+'garage-gateway-BOM-JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for k,v in g.items(): w.writerow([v[0]['mpn'],','.join(c['ref'] for c in v),v[0]['fp'].split(':')[1],k])
with open(O+'garage-gateway-CPL-JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for c in L:
        q=b.FindFootprintByReference(c['ref']); a=q.GetOrientationDegrees(); r=math.radians(a); dx,dy=OFF.get(c['lcsc'],(0,0))
        x=p.ToMM(q.GetPosition().x)+dx*math.cos(r)-dy*math.sin(r); y=-p.ToMM(q.GetPosition().y)+dx*math.sin(r)+dy*math.cos(r)
        w.writerow([c['ref'],f'{x:.4f}mm',f'{y:.4f}mm','Top',f'{(a+ROT.get(c["lcsc"],0))%360:g}'])
print(len(L),'pieces placees,',len(g),'references')
