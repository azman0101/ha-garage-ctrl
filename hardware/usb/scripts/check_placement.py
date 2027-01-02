#!/usr/bin/env python3
"""Controle la carte : DRC et coherence avec le schema. Avec un fichier en argument : memes positions que dans ce fichier.
Les liaisons sans piste sont comptees, pas refusees : la carte n'est pas encore routee."""
import json,os,subprocess,sys,tempfile
import pcbnew as p
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PCB=HW+'/garage-gateway-usb.kicad_pcb'; t=tempfile.mktemp('.json')
subprocess.run(['kicad-cli','pcb','drc',PCB,'--severity-all','--schematic-parity','--format','json','-o',t],check=True,stdout=subprocess.DEVNULL)
r=json.load(open(t)); ko=[]
for v in r['violations']+r['schematic_parity']:
    d=' / '.join(i['description'] for i in v['items'])
    if not (v['type']=='silk_edge_clearance' and 'of J1 ' in d): ko.append(f"{v['type']} : {d}")   # J1 depasse le bord : voulu
pos=lambda f:{q.GetReference():(q.GetPosition().x,q.GetPosition().y,q.GetOrientationDegrees()) for q in p.LoadBoard(f).GetFootprints()}
if len(sys.argv)>1:
    a,b=pos(PCB),pos(sys.argv[1]); ko+=[f'{k} : position differente, relancer gen_pcb.py' for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
print('\n'.join('ECHEC '+x for x in ko) or 'placement correct',f"- {len(r['unconnected_items'])} liaisons a router"); sys.exit(bool(ko))
