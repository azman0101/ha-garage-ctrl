#!/usr/bin/env python3
"""Genere la carte Rev D : contour, placement, pistes, plans de masse, serigraphie.
Echoue si une regle de placement n'est pas respectee, ou si une liaison manque.
Necessite le python de KiCad 9 (module pcbnew) + numpy numba scipy pillow. Avec --placement SORTIE : les pieces seules, sans ces quatre modules."""
import sys,os,json,math,subprocess,tempfile,xml.etree.ElementTree as ET
import pcbnew as p
HERE=os.path.dirname(os.path.abspath(__file__)); HW=os.path.dirname(HERE); sys.path[:0]=[HW+'/../archive-batterie/antenna',HERE]
import circuit as K, geometry as G
PLACEMENT=sys.argv[2] if sys.argv[1:2]==['--placement'] else None
FPD=os.environ.get('KICAD9_FOOTPRINT_DIR','/usr/share/kicad/footprints'); N=HW+'/garage-gateway-usb'
MM=p.FromMM; V=lambda x,y:p.VECTOR2I(MM(float(x)),MM(float(y))); W,H=G.BOARD[2:]; GX=G.GX; XK=93.4   # cuivre de GX a XK, comme la B.1
PRO=json.load(open(N+'.kicad_pro'))
# Partie radio : positions lues dans la B.1, pour garder le meme dessin.
B1=p.LoadBoard(HW+'/../archive-batterie/garage-gateway.kicad_pcb')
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
if PLACEMENT: p.SaveBoard(PLACEMENT,b); sys.exit()
# ---------- routage : methode et largeurs de la B.1 ----------
import numpy as np; sys.path.insert(0,HW+'/../archive-batterie/scripts'); import router as R
g=R.Grid(W,H); s_=R.S; YL=G.FINAL['yf']+.5
def polys(sh,layer):
    s=p.SHAPE_POLY_SET(); sh(s,layer); o=[]
    for i in range(s.OutlineCount()):
        c=s.Outline(i); o.append([(p.ToMM(c.CPoint(k).x),p.ToMM(c.CPoint(k).y)) for k in range(c.PointCount())])
    return o
nm=lambda n:n.lstrip('/')
pad_polys=lambda q,l: polys(lambda s,L:q.TransformShapeToPolygon(s,L,0,MM(.01),p.ERROR_OUTSIDE),l)
def addpads():
    for f in b.GetFootprints():
        for q in f.Pads():
            tht=q.HasHole() and q.IsOnLayer(p.F_Cu) and q.IsOnLayer(p.B_Cu)
            for li,l in(((-1,p.F_Cu),) if tht else ((0,p.F_Cu),(1,p.B_Cu))):
                if q.IsOnLayer(l) or q.GetAttribute()==p.PAD_ATTRIB_NPTH:
                    for o in pad_polys(q,l): g.items.append((li,nm(q.GetNetname()) or '~'+f.GetReference()+q.GetNumber(),o,False))
circ=lambda x,y,r:[(x+r*math.cos(a*math.pi/12),y+r*math.sin(a*math.pi/12)) for a in range(24)]
def capsule(x1,y1,x2,y2,w):
    """contour d'une piste a bouts ronds"""
    a=math.atan2(y2-y1,x2-x1); h=w/2
    return [(x1+h*math.cos(a+math.pi/2+k*math.pi/6),y1+h*math.sin(a+math.pi/2+k*math.pi/6)) for k in range(7)]+[(x2+h*math.cos(a-math.pi/2+k*math.pi/6),y2+h*math.sin(a-math.pi/2+k*math.pi/6)) for k in range(7)]
addpads()
def seg(net,l,w,x1,y1,x2,y2):
    if (x1,y1)==(x2,y2): return
    t=p.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(MM(w)); t.SetLayer((p.F_Cu,p.B_Cu)[l]); t.SetNet(nets[net]); b.Add(t)
    g.items.append((l,net,capsule(x1,y1,x2,y2,w),False))
def via(net,x,y,d=.6,dr=.3):
    v=p.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(d)); v.SetDrill(MM(dr)); v.SetNet(nets[net]); v.SetLayerPair(p.F_Cu,p.B_Cu); b.Add(v); g.items.append((-1,net,circ(x,y,d/2),False))
def pad(ref,num): 
    q=[z for z in fps[ref].Pads() if z.GetNumber()==num][0].GetPosition(); return p.ToMM(q.x),p.ToMM(q.y)
# ---------- lignes RF tracees a la main (CPWG W=1.4 G=0.25) ----------
RW=1.4
for net,a,z in(('ANT_FEED',GX-.8,pad('L3','2')[0]),('PI_IN',pad('L3','1')[0],pad('R17','2')[0]),('RF50',pad('R17','1')[0],pad('L2','2')[0])): seg(net,0,RW if net!='ANT_FEED' else 1.0,a,YL,z,YL)
for r in('C16','C15','C14'): x,y=pad(r,'1'); seg([c for c in K.P if c['ref']==r][0]['pins']['1'],0,1.2,x,YL,x,y)
x,y=pad('R18','1'); seg('RF50',0,1.2,x,YL,x,y)
seg('MATCH',0,1.0,pad('L2','1')[0],YL,pad('C13','2')[0],YL); seg('PA_OUT',0,.6,pad('C13','1')[0],YL,pad('U5','1')[0],YL)
x,y=pad('L1','2'); seg('PA_OUT',0,.6,x,YL,x,y); x,y=pad('R18','2'); x2,y2=pad('J3','1'); seg('ANT_WIRE',0,1.2,x,y,x2,y2)
# Zone de cuivre 3,3 V autour de la languette du regulateur : elle evacue sa chaleur
CHAUD=[(50.5,24.5),(59.9,24.5),(59.9,36.5),(50.5,36.5)]
KEEP=np.zeros((g.ny,g.nx),bool); s_=R.S; KEEP[:,:int((GX+.8)/s_)]=1; KEEP[:,int((XK-.3)/s_):]=1
# interdit de croiser la ligne RF sur B.Cu : couloir de masse continu sous RF
RFZ=KEEP.copy(); RFZ[:int(21/s_),:int(62/s_)]=1
# aucune autre piste sous le quartz et l'emetteur (dos), ni entre le module et son antenne (deux faces)
QUARTZ=(67.2,7,75,19); ANT24=(91.3,19.5,XK,41.5)
coin=lambda m,z: m.__setitem__((slice(int(z[1]/s_),int(z[3]/s_)),slice(int(z[0]/s_),int(z[2]/s_))),1)
coin(RFZ,ANT24); RFZ=np.stack([RFZ,RFZ]); coin(RFZ[1],QUARTZ)
def masks(net,sel):
    m=np.zeros((2,g.ny,g.nx),bool)
    for li in(0,1):
        P=[o for l,n,o,h in sel if l in(li,-1)]
        if P: m[li]=g.raster(P)
    return m
# ---------- vias de masse au pied de chaque pastille GND CMS ----------
def gnd_vias():
    miss=[]; d0,d1=g.dist(0,'GND'),g.dist(1,'GND')   # autres nets : inchanges pendant la boucle
    for f in b.GetFootprints():
        for q in f.Pads():
            if nm(q.GetNetname())!='GND' or (f.GetReference()=='J1' and q.GetNumber()[0]=='B') or q.HasHole() or f.GetReference() in('AE1','U4') or (f.GetReference()=='U1' and q.GetNumber()=='29'): continue
            px,py=p.ToMM(q.GetPosition().x),p.ToMM(q.GetPosition().y)
            own=g.raster(pad_polys(q,p.F_Cu)); do=R.edt(~own)*s_
            hol=R.edt(~g.raster([o for l,n,o,h in g.items if l==-1]))*s_ if any(i[0]==-1 for i in g.items) else np.full(do.shape,9.)
            ok=(d0>=.55)&(d1>=.55)&(do>=.4)&(do<=2.2)&(hol>=.45); ok[:, :int((GX+1)/s_)]=0; ok[:,int((XK-.6)/s_):]=0; ok[:16]=0; ok[-16:]=0
            allp=R.edt(~g.raster([o for l,n,o,h in g.items if l==0 and n=='GND']))*s_; ok&=(allp>=.36)
            jj,ii=np.where(ok); done=False
            for k in np.argsort((ii*s_-px)**2+(jj*s_-py)**2)[:16000:40]:
                x,y=ii[k]*s_,jj[k]*s_; n=int(math.hypot(x-px,y-py)/.05)+2
                if all(d0[int(round((py+(y-py)*t)/s_)),int(round((px+(x-px)*t)/s_))]>=.5 for t in np.linspace(0,1,n)):
                    w=.3 if f.GetReference()=='J1' else .5 if min(p.ToMM(q.GetSizeX()),p.ToMM(q.GetSizeY()))>=.5 else .3
                    seg('GND',0,w,px,py,round(x,3),round(y,3)); via('GND',round(x,3),round(y,3)); done=True; break
            if not done: miss.append(f.GetReference()+'.'+q.GetNumber())
    return miss
_x,_y=pad('U4','2'); _cx,_cy=POS['U4'][:2]; seg('GND',0,.4,_x,_y,_cx,_cy); via('GND',_cx,_cy)
_m=gnd_vias(); print('sans via propre (relies par le plan):',_m)
# ---------- autoroutage ----------
WID={'VBUS':.8,'V5':.8,'+3V3':.6,'VDD_RF':.5,'VPA':.5}
SKIP={'GND','ANT_FEED','PI_IN','RF50','MATCH','PA_OUT','ANT_WIRE'}
PRI=['XIN','XOUT','USB_DP','USB_DM','VPA','VDD_RF','CC1','CC2','VBUS','V5','+3V3']
order=PRI+[n for n in K.nets() if n not in PRI and n not in SKIP]
base=list(g.items)
# aucun via dans (ou au ras d') une pastille CMS : l'etain y serait aspire
NOV=R.edt(~g.raster([o for f in b.GetFootprints() for q in f.Pads() if not q.HasHole() and q.IsOnLayer(p.F_Cu) for o in pad_polys(q,p.F_Cu)]))*s_<.36
def try_all(order):
    g.items=list(base); res=[]
    for net in order:
        own=[i for i in g.items if i[1]==net]; comps=[[i] for i in own]
        # fusion des pastilles multiples superposees non necessaire ; on relie tout au composant courant
        cur=[comps[0][0]]; rest=[c[0] for c in comps[1:]]
        while rest:
            w=.2 if net[:3] in('USB','CC1','CC2') else WID.get(net,.25); ok=None
            for ww in dict.fromkeys((w,min(w,.5),min(w,.4),min(w,.25))):
                r=R.route(g,net,masks(net,cur),masks(net,rest),ww,.2,keep=RFZ if net not in('XIN','XOUT','VPA','VDD_RF') else KEEP,cb=1.3 if net in('XIN','XOUT') else 1.6,fin=(0,9.4) if w==.2 else None,nov=NOV)
                if r: ok=(r,ww); break
            if not ok: print('  reste',[(i[0],[round(v,1) for v in i[2][0]]) for i in rest]); return net,res
            pts,ww=ok; T=[]
            for (l,i,j),(m,a,c) in zip(pts,pts[1:]):
                if l!=m: T.append(('v',net,i*s_,j*s_)); g.items.append((-1,net,circ(i*s_,j*s_,.3),False)); cur.append(g.items[-1])
                else:
                    x1,y1,x2,y2=i*s_,j*s_,a*s_,c*s_; T.append(('s',net,l,ww,x1,y1,x2,y2))
                    g.items.append((l,net,capsule(x1,y1,x2,y2,ww),False)); cur.append(g.items[-1])
            res+=T
            m=masks(net,cur); nr=[]
            for z in rest:
                mz=masks(net,[z])
                (cur if (m&mz).any() else nr).append(z)
            rest=nr
    return None,res
for it in range(int(os.environ.get('ESSAIS','14'))):
    bad,res=try_all(order)
    if bad is None: break
    print('essai',it,'echec',bad,flush=True); order.remove(bad); order.insert(max(0,it//5),bad)
if bad: sys.exit('ECHEC : routage incomplet, '+bad)
print('routage complet')
g.items=list(base)
for t in res:
    if t[0]=='v': via(t[1],round(t[2],3),round(t[3],3))
    else: seg(t[1],t[2],t[3],*[round(v,3) for v in t[4:]])
# ---------- couture de vias ----------
def stitch(x,y,lim=.5):
    j,i=int(round(y/s_)),int(round(x/s_))
    if D0[j,i]>=lim+.3 and D1[j,i]>=lim+.1 and DH[j,i]>=.6 and DP[j,i]>=.6: via('GND',round(x,2),round(y,2)); return 1
    return 0
D0,D1=g.dist(0,'GND'),g.dist(1,'GND'); n=0
import itertools
cand=[(GX+1.0,y) for y in np.arange(3.5,H-1,2.5)]+[(XK-.9,y) for y in np.arange(1.5,H-1,2.5)]+[(x,y) for y in(YL-1.7,YL+1.7,YL+3.2) for x in np.arange(GX+1.4,62,1.6)]+[(x,y) for y in(1.2,H-1.2) for x in np.arange(GX+3,XK-1,4)]+list(itertools.product(np.arange(GX+4,XK-2,5),np.arange(4,H-2,5)))
gm=lambda: (R.edt(~g.raster([o for l,nn,o,h in g.items if l==-1]))*s_, R.edt(~g.raster([o for l,nn,o,h in g.items if l==0 and nn=='GND' and len(o)!=14]))*s_)
DH,DP=gm()
for x,y in cand:
    if stitch(float(x),float(y),.25): n+=1; DH,DP=gm()
print('vias de couture',n)
# ---------- contour, zones ----------
def line(l,w,*q):
    s=p.PCB_SHAPE(b,p.SHAPE_T_SEGMENT); s.SetStart(V(*q[:2])); s.SetEnd(V(*q[2:])); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
# decoupe autour de l'antenne du module : 6,5 mm de chaque cote, angles rentrants de 1 mm de rayon (fraise). Sans elle, 10 dB de perte (antenne/)
DX,DY0,DY1=XK+.35,UY-15.5,UY+15.5
for q in((0,0,W,0),(W,0,W,DY0),(W,DY0,DX+1,DY0),(DX,DY0+1,DX,DY1-1),(DX+1,DY1,W,DY1),(W,DY1,W,H),(W,H,0,H),(0,H,0,0)): line(p.Edge_Cuts,.1,*q)
for y,s in((DY0,1),(DY1,-1)):
    a=p.PCB_SHAPE(b,p.SHAPE_T_ARC); c=1-math.sqrt(.5); a.SetArcGeometry(V(DX+1,y),V(DX+c,y+s*c),V(DX,y+s)); a.SetLayer(p.Edge_Cuts); a.SetWidth(MM(.1)); b.Add(a)
def zone(l,net,pts,rule=False,name=''):
    z=p.ZONE(b); z.SetLayerSet(l) if rule else z.SetLayer(l); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(x),MM(y))
    z.SetZoneName(name)
    if rule: z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else: z.SetNet(nets[net]); z.SetLocalClearance(MM(.25)); z.SetMinThickness(MM(.25)); z.SetThermalReliefGap(MM(.3)); z.SetThermalReliefSpokeWidth(MM(.5)); z.SetPadConnection(p.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
rc=lambda a,c,d,e:[(a,c),(d,c),(d,e),(a,e)]
[q.SetLocalZoneConnection(p.ZONE_CONNECTION_FULL) for q in fps['U3'].Pads() if q.GetNumber()=='2']   # languette soudee en plein : chaleur
for l in(p.F_Cu,p.B_Cu): zone(l,'GND',rc(GX,.5,XK,H-.5),name='GND')
zone(p.F_Cu,'+3V3',CHAUD,name='3V3_U3'); b.Zones()[-1].SetAssignedPriority(1)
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
txt('CAME 433.92 MHz / Thread gateway - Rev D',66,25,1.2,0,p.B_SilkS); txt('NO COPPER UNDER ANTENNAS',18,25,1,90,p.B_SilkS)
for f in b.GetFootprints(): f.Reference().SetTextSize(V(.8,.8)); f.Reference().SetTextThickness(MM(.12))
import silk; silk.place(b,p,U1=(87.5,28.5),interdit=[(DX-.3,DY0-.3,W,DY1+.3)])
p.SaveBoard(N+'.kicad_pcb',b); b2=p.LoadBoard(N+'.kicad_pcb'); p.ZONE_FILLER(b2).Fill(b2.Zones()); p.SaveBoard(N+'.kicad_pcb',b2)
# ---------- projet : pcbnew vient d'effacer les classes de pistes, on remet le fichier d'origine ----------
PRO['board']['design_settings']['rules']['min_resolved_spokes']=1   # deux pastilles de masse de J1 n'ont qu'une branche thermique, comme sur la B.1
json.dump(PRO,open(N+'.kicad_pro','w'),indent=2,ensure_ascii=False)
