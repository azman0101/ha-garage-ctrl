#!/usr/bin/env python3
"""Genere la carte (placement, lignes RF, routage, plans, serigraphie) a partir de circuit.py.
Necessite le python de KiCad 9 (module pcbnew) + numpy numba scipy pillow."""
import sys,os,json,math,uuid
import pcbnew as p, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); HW=os.path.dirname(HERE); sys.path[:0]=[HERE,HW+'/antenna']
import circuit as K, geometry as G, router as R
FPD=os.environ.get('KICAD9_FOOTPRINT_DIR','/usr/share/kicad/footprints'); OUT=HW+'/garage-gateway.kicad_pcb'
MM=p.FromMM; V=lambda x,y:p.VECTOR2I(MM(float(x)),MM(float(y))); W,H=G.BOARD[2:]; GX=G.GX; XK=93.4
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,'ha-garage/'+s))
YL=G.FINAL['yf']+.5
def crt(n):
    lib,f=n.split(':'); bb=p.FootprintLoad(f'{FPD}/{lib}.pretty',f).GetCourtyard(p.F_CrtYd).BBox(); return p.ToMM(bb.GetWidth())/2,p.ToMM(bb.GetHeight())/2
# chaine RF alignee sur y=YL, elements jointifs (courtyards + 0,05 mm)
POS={}; x=GX+1.4; prev=0
for ref,series in(('C16',0),('L3',1),('C15',0),('R17',1),('C14',0),('L2',1),('C13',1)):
    hw,hh=crt(dict(C=K.C,L=K.L,R=K.R)[ref[0]]); h=hw if series else hh; x+=(prev+h+.05) if prev else h; prev=h; x=round(x,2)
    POS[ref]=(x,YL,180) if series else (x,YL-1.04,90)
XU=round(x+prev+2.5+.9,2); XC=POS['C14'][0]; print('XU',XU)
POS.update(AE1=(0,0,0),U1=(90,23.6,270),R18=(XC,YL+2.9,270),J3=(XC,YL+7.4,0),
 U5=(XU,YL+.95,0),L1=(XU-2.35,YL-3.7,270),R16=(XU-.2,3.4,180),C10=(XU-2.0,YL+5.4,270),C9=(XU-4.6,YL+5.4,270),Q3=(XU-4.2,21.6,180),R14=(XU-.2,21.6,90),
 Y1=(71.6,12.8,270),C11=(68.1,7.0,90),C12=(68.1,18.4,270),R15=(86.6,10.8,90),
 C6=(92.0,10.8,90),C5=(89.3,10.8,90),R11=(84.0,10.8,90),R12=(81.4,10.8,90),SW1=(87.5,4.4,0),SW2=(79.2,4.4,0),
 R13=(77.2,26.6,90),D2=(73.8,26.6,270),R19=(77.4,33.4,90),
 J1=(83.05,46.3,0),U4=(83.05,37.1,90),R1=(76.4,45.5,90),R2=(89.8,45.5,90),R9=(87.4,38.3,90),R10=(90.0,38.3,90),
 C1=(73.7,45.5,90),U2=(70.4,39.0,0),R3=(74.6,39.0,90),R4=(70.4,43.6,180),D1=(70.4,47.4,180),C2=(66.2,39.0,90),
 J2=(60.6,42.6,0),U3=(63.6,31.6,180),C3=(67.6,31.6,270),C4=(59.2,31.6,90),
 Q1=(47.0,30.0,0),Q2=(47.0,36.0,180),R5=(42.6,33.0,90),R6=(51.4,36.0,90),R7=(51.4,30.0,90),R8=(71.4,31.6,90),C7=(74.4,31.6,90),
 J4=(42.0,46.5,90))
b=p.CreateEmptyBoard(); ds=b.GetDesignSettings(); b.SetCopperLayerCount(2); ds.SetBoardThickness(MM(1.6))
nets={}
import subprocess,tempfile,xml.etree.ElementTree as ET
_t=tempfile.mktemp('.xml'); subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',_t,HW+'/garage-gateway.kicad_sch'],check=True,stdout=subprocess.DEVNULL)
NC={}
for z in ET.parse(_t).getroot().iter('net'):
    n=z.get('name'); ni=p.NETINFO_ITEM(b,n.replace('/','{slash}') if n.startswith('unconnected') else n); b.Add(ni); nets[n.lstrip('/')]=ni
    for q in z.iter('node'): NC[(q.get('ref'),q.get('pin'))]=n.lstrip('/')
for n,ps in K.nets().items():
    for q in ps: assert NC[q]==n,('netliste schema != circuit.py',q,n,NC.get(q))
fps={}
for c in K.P:
    lib,n=c['fp'].split(':'); path=HW+'/lib/garage.pretty' if lib=='garage' else f'{FPD}/{lib}.pretty'
    f=p.FootprintLoad(path,n); f.SetFPID(p.LIB_ID(lib,n)); f.SetReference(c['ref']); f.SetValue(c['val'])
    x,y,r=POS[c['ref']]; f.SetPosition(V(x,y)); f.SetOrientationDegrees(r); f.SetPath(p.KIID_PATH('/'+U(c['ref'])))
    f.SetDNP(c['dnp'])
    for k,v in(('MPN',c['mpn']),('LCSC',c['lcsc']),('Role',c['role'])): f.SetField(k,v); f.GetFieldByName(k).SetVisible(False)
    for q in f.Pads():
        v=NC.get((c['ref'],q.GetNumber()))
        if v: q.SetNet(nets[v])
    f.Value().SetVisible(False); b.Add(f); fps[c['ref']]=f
def line(l,w,*q):
    s=p.PCB_SHAPE(b,p.SHAPE_T_SEGMENT); s.SetStart(V(*q[:2])); s.SetEnd(V(*q[2:])); s.SetLayer(l); s.SetWidth(MM(w)); b.Add(s)
for q in((0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0)): line(p.Edge_Cuts,.1,*q)
g=R.Grid(W,H)
def polys(sh,layer):
    s=p.SHAPE_POLY_SET(); sh(s,layer); o=[]
    for i in range(s.OutlineCount()):
        c=s.Outline(i); o.append([(p.ToMM(c.CPoint(k).x),p.ToMM(c.CPoint(k).y)) for k in range(c.PointCount())])
    return o
nm=lambda n:n.lstrip('/')
def addpads():
    for f in b.GetFootprints():
        for q in f.Pads():
            tht=q.HasHole() and q.IsOnLayer(p.F_Cu) and q.IsOnLayer(p.B_Cu)
            for li,l in(((-1,p.F_Cu),) if tht else ((0,p.F_Cu),(1,p.B_Cu))):
                if q.IsOnLayer(l) or q.GetAttribute()==p.PAD_ATTRIB_NPTH:
                    for o in polys(lambda s,L:q.TransformShapeToPolygon(s,L,0,MM(.01),p.ERROR_OUTSIDE),l): g.items.append((li,nm(q.GetNetname()) or '~'+f.GetReference()+q.GetNumber(),o,False))
circ=lambda x,y,r:[(x+r*math.cos(a*math.pi/12),y+r*math.sin(a*math.pi/12)) for a in range(24)]
holes=[(42,4.2),(55.4,36.4),(97,3.4),(97,46.6)]
for i,(x,y) in enumerate(holes):
    f=p.FootprintLoad(FPD+'/MountingHole.pretty','MountingHole_2.7mm_M2.5'); f.SetReference(f'H{i+1}'); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(V(x,y)); f.SetAttributes(f.GetAttributes()|p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES); b.Add(f)
addpads()
def seg(net,l,w,x1,y1,x2,y2):
    if (x1,y1)==(x2,y2): return
    t=p.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(MM(w)); t.SetLayer((p.F_Cu,p.B_Cu)[l]); t.SetNet(nets[net]); b.Add(t)
    a=math.atan2(y2-y1,x2-x1); h=w/2; c=[(x1+h*math.cos(a+math.pi/2+k*math.pi/6),y1+h*math.sin(a+math.pi/2+k*math.pi/6)) for k in range(7)]+[(x2+h*math.cos(a-math.pi/2+k*math.pi/6),y2+h*math.sin(a-math.pi/2+k*math.pi/6)) for k in range(7)]
    g.items.append((l,net,c,False))
def via(net,x,y,d=.6,dr=.3):
    v=p.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(d)); v.SetDrill(MM(dr)); v.SetNet(nets[net]); v.SetLayerPair(p.F_Cu,p.B_Cu); b.Add(v); g.items.append((-1,net,circ(x,y,d/2),False))
def pad(ref,num): 
    q=[z for z in fps[ref].Pads() if z.GetNumber()==num][0].GetPosition(); return p.ToMM(q.x),p.ToMM(q.y)
# ---------- lignes RF tracees a la main (CPWG W=1.4 G=0.25) ----------
RW=1.4
for net,a,z in(('ANT_FEED',GX-.8,pad('L3','2')[0]),('PI_IN',pad('L3','1')[0],pad('R17','2')[0]),('RF50',pad('R17','1')[0],pad('L2','2')[0])): seg(net,0,RW if net!='ANT_FEED' else 1.0,a,YL,z,YL)
for r in('C16','C15','C14'): x,y=pad(r,'1'); seg(K_net:=[c for c in K.P if c['ref']==r][0]['pins']['1'],0,1.2,x,YL,x,y)
x,y=pad('R18','1'); seg('RF50',0,1.2,x,YL,x,y)
seg('MATCH',0,1.0,pad('L2','1')[0],YL,pad('C13','2')[0],YL); seg('PA_OUT',0,.6,pad('C13','1')[0],YL,pad('U5','1')[0],YL)
x,y=pad('L1','2'); seg('PA_OUT',0,.6,x,YL,x,y); x,y=pad('R18','2'); x2,y2=pad('J3','1'); seg('ANT_WIRE',0,1.2,x,y,x2,y2)
KEEP=np.zeros((g.ny,g.nx),bool); s_=R.S; KEEP[:,:int((GX+.8)/s_)]=1; KEEP[:,int((XK-.3)/s_):]=1
# interdit de croiser la ligne RF sur B.Cu : couloir de masse continu sous RF
RFZ=KEEP.copy(); RFZ[:int(21/s_),:int(62/s_)]=1
def masks(net,sel):
    m=np.zeros((2,g.ny,g.nx),bool)
    for li in(0,1):
        P=[o for l,n,o,h in sel if l in(li,-1)]
        if P: m[li]=g.raster(P)
    return m
# ---------- vias de masse au pied de chaque pastille GND CMS ----------
def gnd_vias():
    miss=[]
    for f in b.GetFootprints():
        for q in f.Pads():
            if nm(q.GetNetname())!='GND' or (f.GetReference()=='J1' and q.GetNumber()[0]=='B') or q.HasHole() or f.GetReference() in('AE1','U4') or (f.GetReference()=='U1' and q.GetNumber()=='29'): continue
            px,py=p.ToMM(q.GetPosition().x),p.ToMM(q.GetPosition().y); d0,d1=g.dist(0,'GND'),g.dist(1,'GND')
            own=g.raster(polys(lambda s,L:q.TransformShapeToPolygon(s,L,0,MM(.01),p.ERROR_OUTSIDE),p.F_Cu)); do=R.edt(~own)*s_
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
_x,_y=pad('U4','2'); seg('GND',0,.4,_x,_y,83.05,37.1); via('GND',83.05,37.1)
print('sans via propre (relies par le plan):',gnd_vias())
# ---------- autoroutage ----------
WID={'VBUS':.5,'VBAT':.5,'+3V3':.5,'VDD_RF':.5,'VPA':.5}
SKIP={'GND','ANT_FEED','PI_IN','RF50','MATCH','PA_OUT','ANT_WIRE'}
PRI=['XIN','XOUT','USB_DP','USB_DM','VPA','VDD_RF','CC1','CC2','VBUS','VBAT','CHG_PROG','CHG_LED','CHG_STAT','+3V3']
order=PRI+[n for n in K.nets() if n not in PRI and n not in SKIP]
base=list(g.items); btracks=None
# aucun via dans (ou au ras d') une pastille CMS : l'etain y serait aspire
NOV=R.edt(~g.raster([o for f in b.GetFootprints() for q in f.Pads() if not q.HasHole() and q.IsOnLayer(p.F_Cu) for o in polys(lambda s,L:q.TransformShapeToPolygon(s,L,0,MM(.01),p.ERROR_OUTSIDE),p.F_Cu)]))*s_<.36
def try_all(order):
    g.items=list(base); res=[]
    for net in order:
        own=[i for i in g.items if i[1]==net]; comps=[[i] for i in own]
        # fusion des pastilles multiples superposees non necessaire ; on relie tout au composant courant
        cur=[comps[0][0]]; rest=[c[0] for c in comps[1:]]
        while rest:
            w=.2 if net[:3] in('USB','CC1','CC2') else WID.get(net,.25); ok=None
            for ww in dict.fromkeys((w,.4 if w>.4 else w,.3 if w>.3 else w,.25)):
                r=R.route(g,net,masks(net,cur),masks(net,rest),ww,.2,keep=RFZ if net not in('XIN','XOUT','VPA','VDD_RF') else KEEP,cb=1.3 if net in('XIN','XOUT') else 1.6,fine_y=40.8 if w==.2 else None,nov=NOV)
                if r: ok=(r,ww); break
            if not ok: print('  reste',[(i[0],[round(v,1) for v in i[2][0]]) for i in rest]); return net,res
            pts,ww=ok; T=[]
            for (l,i,j),(m,a,c) in zip(pts,pts[1:]):
                if l!=m: T.append(('v',net,i*s_,j*s_)); g.items.append((-1,net,circ(i*s_,j*s_,.3),False)); cur.append(g.items[-1])
                else:
                    x1,y1,x2,y2=i*s_,j*s_,a*s_,c*s_; T.append(('s',net,l,ww,x1,y1,x2,y2)); h=ww/2; an=math.atan2(y2-y1,x2-x1)
                    q=[(x1+h*math.cos(an+math.pi/2+k*math.pi/6),y1+h*math.sin(an+math.pi/2+k*math.pi/6)) for k in range(7)]+[(x2+h*math.cos(an-math.pi/2+k*math.pi/6),y2+h*math.sin(an-math.pi/2+k*math.pi/6)) for k in range(7)]
                    g.items.append((l,net,q,False)); cur.append(g.items[-1])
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
print('routage', 'complet' if bad is None else 'INCOMPLET '+bad)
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
for x,y in cand: DH,DP=gm() if n%1==0 else (DH,DP); n+=stitch(float(x),float(y),.25)
print('vias de couture',n)
# ---------- plans + zones d'exclusion ----------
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
def txt(s,x,y,sz=1,a=0,l=p.F_SilkS,j=None):
    t=p.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetTextSize(V(sz,sz)); t.SetTextThickness(MM(max(.12,sz*.15))); t.SetTextAngleDegrees(a); t.SetLayer(l)
    if l==p.B_SilkS: t.SetMirrored(True)
    b.Add(t)
for a in(('RESET',92.1,4.4,.8,90),('BOOT',74.8+.1,1.6,.8),('+',57.3,42.6,1.4),('-',65.9,42.6,1.4),('LiPo 1S',61.6,39.9),('USB-C',83,46.5,1),('R17: PCB   R18: FIL',53,1.6,.8),('FIL 17.3cm / GND',XC+1.4,YL+9.8,.8),('3V3 GND TX RX 13 14',48.5,43.9,.8)): txt(*a)
_xt=G.GX-G.FINAL['u1']-(G.FINAL['rows']-1)*G.FINAL['pitch']
for k in range(1,7): line(p.F_SilkS,.15,_xt+.3,49-2*k,_xt+1.3,49-2*k)
txt('COUPER ICI : +1 MHz/mm',_xt+2.3,37.5,.8,90)
txt('Passerelle CAME 433.92 MHz / Thread - rev B',66,25,1.2,0,p.B_SilkS); txt('LiPo AVEC PCM UNIQUEMENT - VERIFIER POLARITE + / -',66,29,1,0,p.B_SilkS); txt('AUCUN CUIVRE SOUS LES ANTENNES',18,25,1,90,p.B_SilkS)
for f in b.GetFootprints(): f.Reference().SetTextSize(V(.8,.8)); f.Reference().SetTextThickness(MM(.12))
import silk; silk.place(b,p)
p.SaveBoard(OUT,b); b2=p.LoadBoard(OUT); p.ZONE_FILLER(b2).Fill(b2.Zones()); p.SaveBoard(OUT,b2)
# ---------- projet : classes de nets et contraintes ----------
pj=HW+'/garage-gateway.kicad_pro'; J=json.load(open(pj)) if os.path.exists(pj) else {}
cl=lambda n,w,c,pr:dict(name=n,track_width=w,clearance=c,via_diameter=.6,via_drill=.3,microvia_diameter=.3,microvia_drill=.1,diff_pair_width=.25,diff_pair_gap=.2,diff_pair_via_gap=.25,wire_width=6,bus_width=12,line_style=0,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',priority=pr)
J['net_settings']=dict(meta=dict(version=4),classes=[cl('Default',.25,.2,2147483647),cl('Power',.5,.2,1),cl('RF50',1.4,.2,0)],net_colors=None,netclass_assignments=None,
 netclass_patterns=[dict(netclass=c,pattern=n) for c,L in(('Power',['GND','+3V3','/VBUS','/VBAT','/VDD_RF','/VPA']),('RF50',['/ANT_FEED','/PI_IN','/RF50','/ANT_WIRE'])) for n in L])
D=J.setdefault('board',{}).setdefault('design_settings',{}); D['rules']=dict(D.get('rules',{}),min_clearance=.15,min_track_width=.15,min_via_diameter=.5,min_through_hole_diameter=.3,min_via_annular_width=.13,min_copper_edge_clearance=.3,min_hole_to_hole=.25,min_hole_clearance=.25,min_text_height=.8,min_text_thickness=.12,min_silk_clearance=0.0,solder_mask_to_copper_clearance=0.0,min_resolved_spokes=1)
J.setdefault('meta',dict(filename='garage-gateway.kicad_pro',version=3)); json.dump(J,open(pj,'w'),indent=2)
