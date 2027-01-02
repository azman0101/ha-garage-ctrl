#!/usr/bin/env python3
"""Genere la carte USB : contour, placement, zones d'exclusion, plan de masse, serigraphie. Aucune piste : le routage vient ensuite.
Echoue si une regle de placement n'est pas respectee. Necessite le python de KiCad 9 (module pcbnew)."""
import sys,os,json,math,subprocess,tempfile,xml.etree.ElementTree as ET
import pcbnew as p
HERE=os.path.dirname(os.path.abspath(__file__)); HW=os.path.dirname(HERE); sys.path[:0]=[HW+'/../antenna',HERE]
import circuit as K, geometry as G
FPD=os.environ.get('KICAD9_FOOTPRINT_DIR','/usr/share/kicad/footprints'); N=HW+'/garage-gateway-usb'
MM=p.FromMM; V=lambda x,y:p.VECTOR2I(MM(float(x)),MM(float(y))); W,H=G.BOARD[2:]; GX=G.GX; XK=93.4   # cuivre de GX a XK, comme la B.1
PRO=json.load(open(N+'.kicad_pro'))
# Partie radio : positions lues dans la B.1, pour garder le meme dessin.
B1=p.LoadBoard(HW+'/../garage-gateway.kicad_pcb')
RADIO='AE1 C16 L3 C15 R17 C14 L2 C13 R18 J3 U5 L1 R16 C10 C9 Q3 R14 Y1 C11 C12'.split()
def lu(r): f=B1.FindFootprintByReference(r); q=f.GetPosition(); return p.ToMM(q.x),p.ToMM(q.y),f.GetOrientationDegrees()
POS={r:lu(r) for r in RADIO}
# Module : antenne au bord droit. USB (broches 13 et 14) en haut a gauche, BOOT (15) en bas a gauche, 3,3 V (2) en haut a droite.
UX,UY=86.9,25.5
POS.update(U1=(UX,UY,270),
 J1=(80.2,3.7,180),U4=(79.6,11.9,90),R1=(76.6,11.9,90),R2=(82.6,11.9,90),                        # USB, en haut
 C6=(92.0,11.9,90),C5=(89.8,11.9,90),C17=(91.2,7.4,180),R20=(91.2,4.9,180),R11=(85.0,11.9,270),        # au pied du module
 F1=(70.2,22.9,180),D3=(70.2,25.9,0),C3=(70.2,28.6,0),C1=(70.2,31.1,0),U3=(61.4,30.5,180),C4=(54.6,31.5,90),   # 5 V puis 3,3 V
 R15=(70.5,36.4,0),
 SW2=(75.6,45.6,0),R12=(73.8,38.9,90),R13=(77.6,38.9,90),D2=(81.9,46.3,90),SW1=(88.2,45.6,0),     # boutons et LED, en bas
 J4=(49.0,46.6,90))
b=p.CreateEmptyBoard(); ds=b.GetDesignSettings(); b.SetCopperLayerCount(2); ds.SetBoardThickness(MM(1.6))
_t=tempfile.mktemp('.xml'); subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',_t,N+'.kicad_sch'],check=True,stdout=subprocess.DEVNULL)
nets={}; NC={}
for z in ET.parse(_t).getroot().iter('net'):
    n=z.get('name'); ni=p.NETINFO_ITEM(b,n.replace('/','{slash}') if n.startswith('unconnected') else n); b.Add(ni); nets[n.lstrip('/')]=ni
    for q in z.iter('node'): NC[(q.get('ref'),q.get('pin'))]=n.lstrip('/')
for n,ps in K.nets().items():
    for q in ps: assert NC[q]==n,('netliste schema != circuit.py',q,n,NC.get(q))
fps={}
for c in K.P:
    lib,n=c['fp'].split(':'); f=p.FootprintLoad(HW+'/lib/garage.pretty' if lib=='garage' else f'{FPD}/{lib}.pretty',n)
    f.SetFPID(p.LIB_ID(lib,n)); f.SetReference(c['ref']); f.SetValue(c['val'])
    x,y,r=POS[c['ref']]; f.SetPosition(V(x,y)); f.SetOrientationDegrees(r); f.SetPath(p.KIID_PATH('/'+K.uid(c['ref']))); f.SetDNP(c['dnp'])
    for k,v in(('MPN',c['mpn']),('LCSC',c['lcsc']),('Role',c['role'])): f.SetField(k,v); f.GetFieldByName(k).SetVisible(False)
    for q in f.Pads():
        v=NC.get((c['ref'],q.GetNumber()))
        if v: q.SetNet(nets[v])
    f.Value().SetVisible(False); b.Add(f); fps[c['ref']]=f
HOLES=[(42,4.2),(42,45.8),(97,3.4),(97,46.6)]
for i,(x,y) in enumerate(HOLES):
    f=p.FootprintLoad(FPD+'/MountingHole.pretty','MountingHole_2.7mm_M2.5'); f.SetReference(f'H{i+1}'); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(V(x,y))
    f.SetAttributes(f.GetAttributes()|p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES); b.Add(f); fps[f.GetReference()]=f
# ---------- regles de placement ----------
def ecart(a,na,c,nc):
    """Distance entre pastilles, au plus pres si la broche en a plusieurs."""
    return min(math.hypot(p.ToMM(q.GetPosition().x-z.GetPosition().x),p.ToMM(q.GetPosition().y-z.GetPosition().y)) for q in fps[a].Pads() if q.GetNumber()==na for z in fps[c].Pads() if z.GetNumber()==nc)
REGLES=[('antenne 2,4 GHz au bord de la carte',W-(UX+12.75),.2,.5),
 ('cuivre arrete avant la zone d\'antenne du module',UX+6.75-XK,.05,2),
 ('prise USB : depasse le bord ou l\'affleure',3.7-3.675,-.5,.1),
 ('C6 (100 nF) pres du 3,3 V du module',ecart('C6','1','U1','2'),0,5),
 ('C5 (10 uF) pres du 3,3 V du module',ecart('C5','1','U1','2'),0,6),
 ('C17 pres de EN',ecart('C17','1','U1','3'),0,10),
 ('protection ESD pres de la prise, D+',ecart('U4','3','J1','A6'),0,7),
 ('protection ESD pres de la prise, D-',ecart('U4','1','J1','A7'),0,7),
 ('fusible vers ecreteur',ecart('F1','2','D3','1'),0,5),
 ('C3 pres de l\'entree du regulateur',ecart('C3','1','U3','3'),0,6),
 ('C4 pres de la sortie du regulateur',ecart('C4','1','U3','2'),0,6),
 ('antennes eloignees l\'une de l\'autre',UX+6.75-GX,55,99),
 ('regulateur loin du quartz',ecart('U3','2','Y1','1'),12,99)]
ko=0
for t,v,lo,hi in REGLES: ok=lo<=v<=hi; ko+=not ok; print('ok   ' if ok else 'ECHEC',f'{t} : {v:.1f} mm')
if ko: sys.exit(f'{ko} regle(s) non respectee(s), carte non ecrite')
# ---------- contour, zones ----------
def line(l,w,*q):
    s=p.PCB_SHAPE(b,p.SHAPE_T_SEGMENT); s.SetStart(V(*q[:2])); s.SetEnd(V(*q[2:])); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
for q in((0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0)): line(p.Edge_Cuts,.1,*q)
def zone(l,net,pts,rule=False,name=''):
    z=p.ZONE(b); z.SetLayerSet(l) if rule else z.SetLayer(l); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(x),MM(y))
    z.SetZoneName(name)
    if rule: z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else: z.SetNet(nets[net]); z.SetLocalClearance(MM(.25)); z.SetMinThickness(MM(.25)); z.SetThermalReliefGap(MM(.3)); z.SetThermalReliefSpokeWidth(MM(.5)); z.SetPadConnection(p.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
rc=lambda a,c,d,e:[(a,c),(d,c),(d,e),(a,e)]
for l in(p.F_Cu,p.B_Cu): zone(l,'GND',rc(GX,.5,XK,H-.5),name='GND')
LS=p.LSET(); LS.AddLayer(p.F_Cu); LS.AddLayer(p.B_Cu)
zone(LS,None,rc(0,0,GX-1.4,H),True,'ANT_433_KEEPOUT'); zone(LS,None,rc(XK+.05,0,W,H),True,'ANT_2G4_KEEPOUT')
# ---------- serigraphie ----------
def txt(s,x,y,sz=1,a=0,l=p.F_SilkS):
    t=p.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetTextSize(V(sz,sz)); t.SetTextThickness(MM(max(.12,sz*.15))); t.SetTextAngleDegrees(a); t.SetLayer(l)
    if l==p.B_SilkS: t.SetMirrored(True)
    b.Add(t)
_jx,_jy=POS['J3'][:2]
for a in(('BOOT',75.6,41.9,1),('RESET',88.2,41.9,1),('STATUS',81.9,43.1,.8),('USB-C 5V',89.4,1.8,.9),('R17: PCB   R18: WIRE',53,1.6,.8),('WIRE 17.3cm/GND',_jx+1.4,_jy+2.4,.8),
 ('3V3 GND TX RX EN BT',55.35,43.9,.8),('3.3V UART',55.35,49.1,.8)): txt(*a)
_xt=GX-G.FINAL['u1']-(G.FINAL['rows']-1)*G.FINAL['pitch']
for k in range(1,7): line(p.F_SilkS,.15,_xt+.3,49-2*k,_xt+1.3,49-2*k)
txt('CUT HERE: +1 MHz/mm',_xt+2.3,37.5,.8,90)
txt('CAME 433.92 MHz / Thread gateway - USB rev A',66,25,1.2,0,p.B_SilkS); txt('NO COPPER UNDER ANTENNAS',18,25,1,90,p.B_SilkS)
for f in b.GetFootprints(): f.Reference().SetTextSize(V(.8,.8)); f.Reference().SetTextThickness(MM(.12))
sys.path.insert(0,HW+'/../scripts'); import silk; silk.place(b,p,U1=(87.5,28.5))
p.SaveBoard(N+'.kicad_pcb',b); b2=p.LoadBoard(N+'.kicad_pcb'); p.ZONE_FILLER(b2).Fill(b2.Zones()); p.SaveBoard(N+'.kicad_pcb',b2)
# ---------- projet : pcbnew vient d'effacer les classes de pistes, on remet le fichier d'origine ----------
PRO['board']['design_settings']['rules']['min_resolved_spokes']=1   # deux pastilles de masse de J1 n'ont qu'une branche thermique, comme sur la B.1
json.dump(PRO,open(N+'.kicad_pro','w'),indent=2,ensure_ascii=False)
