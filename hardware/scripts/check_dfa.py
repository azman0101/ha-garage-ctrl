"""Contrôle du PCB chargé par KiCad, en complément de l'ERC et du DRC."""
from pathlib import Path
import math
import pcbnew as k
import circuit

board = k.LoadBoard(str(Path(__file__).resolve().parents[1] / 'garage-gateway.kicad_pcb'))
parts = {f.GetReference(): f for f in board.GetFootprints()}

def require(condition, message):
    if not condition:
        raise SystemExit('DFA : ' + message)

def pad(ref, number):
    return next(p for p in parts[ref].Pads() if p.GetNumber() == str(number))

def net(p):
    return p.GetNetname().lstrip('/')

def connections(name):
    return {(r,p.GetNumber()) for r,f in parts.items() for p in f.Pads() if net(p)==name}

require(board.GetCopperLayerCount()==4, 'quatre couches requises')
for layer,name in [(k.In1_Cu,'GND'), (k.In2_Cu,'+3V3')]:
    zones = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetLayer()==layer]
    require(len(zones)==1 and net(zones[0])==name and zones[0].IsFilled(), 'plan '+name)
    require(zones[0].GetFilledPolysList(layer).OutlineCount()==1, 'plan fragmenté '+name)
for name in ['ANT_2G4_KEEPOUT','ANT_433_KEEPOUT']:
    keep = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName()==name]
    require(len(keep)==1 and len(list(keep[0].GetLayerSet().CuStack()))==4
            and keep[0].GetDoNotAllowCopperPour() and keep[0].GetDoNotAllowTracks()
            and keep[0].GetDoNotAllowVias(), 'exclusion incomplète '+name)
for f in board.GetFootprints():
    r=f.GetReference()
    require(f.GetLayer()==k.F_Cu, r+' hors face avant')
    package=str(f.GetFPID().GetLibItemName())
    if r.startswith(('R','C','L','D')):
        require('_0805_' in package or '_1206_' in package, r+' format interdit')
    if r.startswith(('Q','U')) and r!='U1':
        require(package.startswith(('SOT-23','SOT-223','SOIC-')),r+' boîtier interdit')
    for p in f.Pads():
        if p.GetAttribute()!=k.PAD_ATTRIB_NPTH:
            require(k.ToMM(p.GetBoundingBox().GetRight())<=93.45, r+' sous antenne H2')

require({c['ref'] for c in circuit.MONTEES}.issuperset({'J1','U3','C8','R20'}),'PCBA incomplet')
require(parts['R20'].GetValue()=='15R' and not parts['R20'].IsDNP()
        and 'R20 drain vr 15' in (Path(__file__).resolve().parents[1] / 'sim/ldo_transient.cir').read_text().splitlines(),
        'R20 doit correspondre au modèle de démarrage RF')
require(parts['U3'].GetValue()=='AP2112K-3.3TRG1','U3 non qualifié')
require(parts['JP1'].IsDNP() and 'Open' in str(parts['JP1'].GetFPID().GetLibItemName()),'JP1 fermé')
require(connections('REG_3V3')=={('U3','5'),('C4','1'),('JP1','1'),('TP3','1')},'bypass de JP1')
for ref,values in {'J4':['TXD0','RXD0','GND','+3V3'],'JP1':['REG_3V3','+3V3'],
                   'U3':['VBAT','GND','VBAT'],'R20':['RF_SW','VDD_RF']}.items():
    for i,n in enumerate(values,1):
        require(net(pad(ref,i))==n, f'{ref}.{i} attendu {n}')
for i,n in enumerate(['VBUS','VBAT','REG_3V3','GND','+3V3'],1):
    require(net(pad(f'TP{i}',1))==n, f'TP{i}')
for pin,n,nodes in [(7,'IO8',{('R11','2')}),(8,'BOOT',{('R12','2'),('SW2','1')}),(20,'IO25',{('R19','1')})]:
    require(connections(n)==nodes|{('U1',str(pin))}, 'strapping '+n)
for r,n in [('R11','+3V3'),('R12','+3V3'),('R19','GND')]:
    require(net(pad(r,2 if r=='R19' else 1))==n and parts[r].GetValue()=='10k',r+' rappel')
for module,pin,refs in [('U1',1,['C5','C6']),('U5',3,['C8','C9'])]:
    for r,value in zip(refs,['10uF','100nF']):
        a,b=pad(module,pin),pad(r,1)
        require(parts[r].GetValue()==value and not parts[r].IsDNP() and net(a)==net(b)
                and net(pad(r,2))=='GND' and parts[r].IsLocked()
                and math.dist(k.ToMM(a.GetPosition()), k.ToMM(b.GetPosition()))<5,r+' découplage')
for i in range(1,29):
    require(max(k.ToMM(pad('U1',i).GetSize()))==2.0, 'longueur U1')
for t in board.GetTracks():
    if isinstance(t,k.PCB_VIA):
        continue
    require(t.GetLayer() in (k.F_Cu,k.B_Cu),'piste interne')
    if net(t) in ('VBUS','VBAT','REG_3V3','+3V3'):
        require(0.5<=k.ToMM(t.GetWidth())<=0.8,'largeur '+net(t))
print('DFA : quatre couches, alimentation, cavaliers, straps et assemblage contrôlés')
