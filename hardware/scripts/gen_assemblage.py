#!/usr/bin/env python3
"""BOM et CPL d'assemblage : JLCPCB (fab/jlcpcb/) et Seeed Fusion (fab/seeed/).
Sans argument : carte B.1, sans les pieces non montees, ni U1 et J2 (soudure manuelle). Avec le dossier scripts d'une autre carte : cette carte.
JLCPCB : reference LCSC, rotations corrigees (voir JLC dans circuit.py).
Seeed  : reference fabricant, position et rotation KiCad telles quelles, comme l'export .pos demande par Seeed."""
import os,sys,csv,math,pcbnew as p
if len(sys.argv)>1: sys.path.insert(0,os.path.abspath(sys.argv[1]))
import circuit as K
HW=os.path.dirname(os.path.dirname(os.path.abspath(K.__file__)))
b=p.LoadBoard(f'{HW}/{K.NOM}.kicad_pcb'); L=K.MONTEES
g={}
for c in L: g.setdefault(c['lcsc'],[]).append(c)
refs=lambda v: ','.join(c['ref'] for c in v)
def ecrit(chemin,entete,lignes):
    os.makedirs(os.path.dirname(HW+'/fab/'+chemin),exist_ok=True)
    with open(HW+'/fab/'+chemin,'w',newline='') as f: w=csv.writer(f); w.writerow(entete); w.writerows(lignes)
def pos(c,corr=(0,0,0)):
    """x, y (mm, y vers le haut) et rotation, avec correction eventuelle (rotation, dx, dy)"""
    q=b.FindFootprintByReference(c['ref']); a=q.GetOrientationDegrees(); r=math.radians(a); rot,dx,dy=corr
    x=p.ToMM(q.GetPosition().x)+dx*math.cos(r)-dy*math.sin(r); y=-p.ToMM(q.GetPosition().y)+dx*math.sin(r)+dy*math.cos(r)
    return x,y,f'{(a+rot)%360:g}'
ecrit(f'jlcpcb/{K.NOM}-BOM-JLCPCB.csv',['Comment','Designator','Footprint','JLCPCB Part #'],
      [[v[0]['mpn'],refs(v),v[0]['fp'].split(':')[1],k] for k,v in g.items()])
ecrit(f'jlcpcb/{K.NOM}-CPL-JLCPCB.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],
      [[c['ref'],f'{x:.4f}mm',f'{y:.4f}mm','Top',a] for c in L for x,y,a in [pos(c,K.JLC.get(c['lcsc'],(0,0,0)))]])
ecrit(f'seeed/{K.NOM}-BOM-Seeed.csv',['Designator','MPN/Seeed SKU','Qty','Link'],
      [[refs(v),v[0]['mpn'],len(v),f'https://www.lcsc.com/product-detail/{k}.html'] for k,v in g.items()])
ecrit(f'seeed/{K.NOM}-CPL-Seeed.csv',['Designator','Mid X (mm)','Mid Y (mm)','Rotation','Layer'],
      [[c['ref'],f'{x:.4f}',f'{y:.4f}',a,'Top'] for c in L for x,y,a in [pos(c)]])
print(len(L),'pieces placees,',len(g),'references')
