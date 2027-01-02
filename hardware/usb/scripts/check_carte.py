#!/usr/bin/env python3
"""Controle la carte du depot : DRC, accord avec le schema, pistes sensibles, et memes positions que gen_pcb.py."""
import json,math,os,subprocess,sys,tempfile
import pcbnew as p
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PCB=sys.argv[1] if len(sys.argv)>1 else HW+'/garage-gateway-usb.kicad_pcb'; ko=[]
def regle(ok,t): print('ok   ' if ok else 'ECHEC',t); ok or ko.append(t)
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['kicad-cli','pcb','drc',PCB,'--severity-all','--schematic-parity','--format','json','-o',d+'/r'],check=True,stdout=subprocess.DEVNULL); r=json.load(open(d+'/r'))
    subprocess.run([sys.executable,HW+'/scripts/gen_pcb.py','--placement',d+'/p.kicad_pcb'],check=True,stdout=subprocess.DEVNULL); ref=p.LoadBoard(d+'/p.kicad_pcb')
b=p.LoadBoard(PCB); m=p.ToMM
# le dessin de J1 depasse le bord, et celui de U1 passe au-dessus de la decoupe : voulu
v=[x['type']+' : '+' / '.join(i['description'] for i in x['items']) for x in r['violations']+r['unconnected_items']+r['schematic_parity']]
v=[x for x in v if not (x.startswith('silk_edge_clearance') and ('of J1 ' in x or 'of U1 ' in x))]
regle(not v,'DRC et accord avec le schema'+''.join('\n      '+x for x in v))
pos=lambda c:{q.GetReference():(q.GetPosition().x,q.GetPosition().y,q.GetOrientationDegrees()) for q in c.GetFootprints()}
A,B=pos(b),pos(ref); e=[k for k in sorted(A.keys()|B.keys()) if A.get(k)!=B.get(k)]; regle(not e,'positions de gen_pcb.py '+' '.join(e))
o=p.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o); u=b.FindFootprintByReference('U1').GetPosition(); u=(m(u.x),m(u.y))
e=[(x,y) for x in (u[0]+7,u[0]+10,u[0]+12.6) for y in (u[1]-15,u[1]-9,u[1],u[1]+9,u[1]+15) if o.Contains(p.VECTOR2I_MM(x,y))]; regle(not e,'antenne Thread : carte decoupee dessous et sur 6 mm de chaque cote '+str(e or ''))
X=[t for t in b.GetDrawings() if t.Type()==p.PCB_TEXT_T]+[f.Reference() for f in b.GetFootprints() if f.Reference().IsVisible()]
e=[t.GetShownText(False) for t in X if t.GetLayer() in (p.F_SilkS,p.B_SilkS) for q in [t.GetBoundingBox()] if not all(o.Contains(p.VECTOR2I(x,y)) for x in (q.GetLeft(),q.GetRight()) for y in (q.GetTop(),q.GetBottom()))]; regle(not e,'aucun texte coupe par le bord '+' '.join(e))
T=[]   # (net, face, largeur, points tous les 0,1 mm)
for t in b.GetTracks():
    q,z=t.GetStart(),t.GetEnd(); n=int(m(t.GetLength())/.1)+1; via=t.Type()==p.PCB_VIA_T
    T.append((t.GetNetname().lstrip('/'),None if via else t.GetLayer(),0 if via else m(t.GetWidth()),[(m(q.x+(z.x-q.x)*i/n),m(q.y+(z.y-q.y)*i/n)) for i in range(n+1)]))
def dans(z,faces,sauf):
    return sorted({n for n,f,_,P in T if n not in sauf and (f is None or f in faces) and any(z[0]<x<z[2] and z[1]<y<z[3] for x,y in P)})
F,D=p.F_Cu,p.B_Cu; RF={'GND','ANT_FEED','PI_IN','RF50','MATCH','PA_OUT','ANT_WIRE'}
for t,z,f,s in (('quartz : aucune piste au dos',(67.3,7.1,74.9,18.9),(D,),{'GND'}),
                ('ligne 433 MHz : masse continue au dos',(38,0,61.9,20.9),(D,),{'GND'}),
                ('antenne 433 MHz : aucune autre piste',(0,0,37.9,50),(F,D),{'ANT_FEED','GND'}),
                ('antenne Thread : aucune piste devant le module',(91.4,19.6,100,41.4),(F,D),{'GND'}),
                ('antenne Thread : aucun cuivre au bord',(93.5,0,100,50),(F,D),set())):
    e=dans(z,f,s); regle(not e,t+' '+' '.join(e))
L=lambda n,g=0: sum(math.dist(P[0],P[-1]) for a,f,w,P in T if a==n and f is not None and w>=g)
regle(max(L('USB_DP'),L('USB_DM'))<25,f"USB : {L('USB_DP'):.0f} et {L('USB_DM'):.0f} mm")
regle(max(L('XIN'),L('XOUT'))<8,f"quartz : {L('XIN'):.0f} et {L('XOUT'):.0f} mm")
for n,g in (('VBUS',.5),('V5',.5),('+3V3',.6)): fin=L(n)-L(n,g); regle(fin<=4,f'{n} : {L(n):.0f} mm, dont {fin:.0f} mm sous {g} mm de large')
sys.exit(bool(ko))
