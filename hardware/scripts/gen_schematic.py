#!/usr/bin/env python3
"""Genere garage-gateway.kicad_sch (format KiCad 8, lisible par v8/v9), la librairie
garage.kicad_sym et la BOM CSV depuis circuit.py.  Python standard uniquement.
usage : python3 scripts/gen_schematic.py [--symbols /usr/share/kicad/symbols]"""
import argparse, csv, os, re
import circuit as K
U=K.uid
HERE=os.path.dirname(os.path.abspath(__file__)); HW=os.path.dirname(HERE); NAME='garage-gateway'
ap=argparse.ArgumentParser(); ap.add_argument('--symbols',default=os.environ.get('KICAD9_SYMBOL_DIR','/usr/share/kicad/symbols')); A=ap.parse_args()
ROOT=U('root'); q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
EFF='(effects (font (size 1.27 1.27)))'; HID='(effects (font (size 1.27 1.27)) (hide yes))'
# ---------- librairie locale ----------
def pin(t,n,num,x,y,a,l=2.54): return f'(pin {t} line (at {x} {y} {a}) (length {l}) (name {q(n)} {EFF}) (number {q(num)} {EFF}))'
def sym(name,ref,fp,ds,desc,body,pins,off=1.016):
    return f'''(symbol {q(name)} (pin_names (offset {off})) (exclude_from_sim no) (in_bom yes) (on_board yes)
 (property "Reference" {q(ref)} (at 0 2.54 0) {EFF}) (property "Value" {q(name)} (at 0 -2.54 0) {EFF})
 (property "Footprint" {q(fp)} (at 0 0 0) {HID}) (property "Datasheet" {q(ds)} (at 0 0 0) {HID}) (property "Description" {q(desc)} (at 0 0 0) {HID})
 (symbol {q(name+"_0_1")} {body}) (symbol {q(name+"_1_1")} {' '.join(pins)}))'''
rect=lambda x,y:f'(rectangle (start {-x} {y}) (end {x} {-y}) (stroke (width 0.254) (type default)) (fill (type background)))'
def esp():
    lft=[(1,'3V3','power_in'),(2,'EN','input'),(3,'IO4','bidirectional'),(4,'IO5','bidirectional'),(5,'IO10','bidirectional'),(6,'IO11','bidirectional'),(7,'IO8','bidirectional'),(8,'IO9','bidirectional'),(9,'GND','power_in'),(10,'IO12','bidirectional'),(11,'IO13/XTAL_32K_P','bidirectional'),(12,'IO14/XTAL_32K_N','bidirectional'),(13,'GND','passive'),(14,'VBAT','passive')]
    rgt=[(28,'IO0','bidirectional'),(27,'IO1/ADC1_CH0','bidirectional'),(26,'IO2/ADC1_CH1','bidirectional'),(25,'IO3/ADC1_CH2','bidirectional'),(24,'IO27/USB_D+','bidirectional'),(23,'IO26/USB_D-','bidirectional'),(22,'TXD0/IO24','bidirectional'),(21,'RXD0/IO23','bidirectional'),(20,'IO25','bidirectional'),(15,'IO22','bidirectional'),(16,'NC','no_connect'),(17,'NC','no_connect'),(18,'NC','no_connect'),(19,'NC','no_connect'),(29,'EPAD','passive')]
    y=lambda i:17.78-2.54*i
    return sym('ESP32-H2-WROOM-02C','U','garage:ESP32-H2-WROOM-02C_HandSolder','https://www.espressif.com/sites/default/files/documentation/esp32-h2-wroom-02c_datasheet_en.pdf','Module Thread/Zigbee/BLE, demi-trous, antenne PCB',rect(17.78,20.32),
      [pin(t,n,k,-20.32,y(i),0) for i,(k,n,t) in enumerate(lft)]+[pin(t,n,k,20.32,y(i),180) for i,(k,n,t) in enumerate(rgt)])
def micrf():
    return sym('MICRF113','U','Package_TO_SOT_SMD:SOT-23-6_Handsoldering','https://ww1.microchip.com/downloads/en/DeviceDoc/micrf113.pdf','Emetteur ASK/OOK 300-450 MHz +10 dBm (SYN115, F115)',rect(7.62,6.35),
      [pin('output','PAOUT',1,10.16,2.54,180),pin('power_in','VSS',2,10.16,-2.54,180),pin('power_in','VDD',3,10.16,0,180),pin('output','XTLOUT',4,-10.16,-2.54,0),pin('input','XTLIN',5,-10.16,0,0),pin('input','ASK',6,-10.16,2.54,0)])
def ant():
    b='(polyline (pts (xy 0 0) (xy 0 5.08) (xy 2.54 5.08) (xy 2.54 2.54) (xy 5.08 2.54) (xy 5.08 5.08) (xy 7.62 5.08) (xy 7.62 2.54)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -2.54 0) (xy -2.54 5.08) (xy 0 5.08)) (stroke (width 0.254) (type default)) (fill (type none)))'
    return sym('ANT_IFA_433','AE','garage:ANT_IFA_Meander_433MHz','','Antenne IFA meandre 433,92 MHz imprimee',b,[pin('passive','FEED',1,0,-2.54,90),pin('passive','GND',2,-2.54,-2.54,90)],0)
LOCAL={'ESP32-H2-WROOM-02C':esp(),'MICRF113':micrf(),'ANT_IFA_433':ant()}
open(HW+'/lib/garage.kicad_sym','w').write('(kicad_symbol_lib (version 20231120) (generator "ha_garage_gen") (generator_version "8.0")\n'+'\n'.join(LOCAL.values())+'\n)\n')
# ---------- librairies KiCad standard ----------
_c={}
def block(t,i):
    d=0; s=False; j=i
    while True:
        ch=t[j]
        if ch=='"' and t[j-1]!='\\': s=not s
        elif not s:
            if ch=='(': d+=1
            elif ch==')':
                d-=1
                if d==0: return t[i:j+1]
        j+=1
def libsym(lib,n):
    if lib=='garage': return LOCAL[n].replace(f'(symbol "{n}"',f'(symbol "garage:{n}"',1)
    t=_c.setdefault(lib,open(f'{A.symbols}/{lib}.kicad_sym').read())
    b=block(t,re.search(r'\(symbol "%s"\s'%re.escape(n),t).start())
    e=re.search(r'\(extends "(.*?)"\)',b)
    if e:
        par=block(t,re.search(r'\(symbol "%s"\s'%re.escape(e[1]),t).start())
        par=par.replace('"'+e[1]+'_','"'+n+'_').replace('(symbol "%s"'%e[1],'(symbol "%s"'%n,1)
        for m in re.finditer(r'\(property "(.*?)"',b):
            new=block(b,m.start()); mm=re.search(r'\(property "%s"'%re.escape(m[1]),par)
            if mm: par=par.replace(block(par,mm.start()),new,1)
        b=par
    return b.replace(f'(symbol "{n}"',f'(symbol "{lib}:{n}"',1)
def pins_of(b):
    o=[]
    for m in re.finditer(r'\(pin \w+ \w+',b):
        s=block(b,m.start()); a=re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',s)
        o.append((re.search(r'\(number "(.*?)"',s)[1],float(a[1]),float(a[2]),int(float(a[3] or 0))))
    return o
libs={}; out=[]; np=0; flags=set()
def use(full):
    if full not in libs: libs[full]=libsym(*full.split(':'))
    return libs[full]
g=lambda v:round(round(v/1.27)*1.27,2)
def inst(full,ref,val,x,y,rot,uid,fp='',extra=(),dnp=False,show=True,rp=None,power=False):
    b=use(full); pw=power
    rx,ry,vx,vy=rp or (x,y-3.81,x,y+3.81)
    p=''.join(f'(property {q(k)} {q(v)} (at {x} {y} 0) {HID})' for k,v in extra)
    pp=' '.join(f'(pin {q(n)} (uuid {q(U(uid+n))}))' for n in dict.fromkeys(z[0] for z in pins_of(b)))
    out.append(f'''(symbol (lib_id {q(full)}) (at {x} {y} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if pw or ref.startswith(("TP","JP")) else "yes"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {q(U(uid))})
 (property "Reference" {q(ref)} (at {rx} {ry} 0) {HID if pw else EFF}) (property "Value" {q(val)} (at {vx} {vy} 0) {EFF if show else HID})
 (property "Footprint" {q(fp)} (at {x} {y} 0) {HID}) (property "Datasheet" "" (at {x} {y} 0) {HID}) (property "Description" "" (at {x} {y} 0) {HID}) {p} {pp}
 (instances (project {q(NAME)} (path "/{ROOT}" (reference {q(ref)}) (unit 1)))))''')
def power(net,x,y,uid,rot=0):
    global np; np+=1; dy=3.81 if net=='GND' else -3.81
    inst('power:'+net,f'#PWR{np:03d}',net,x,y,rot,uid,rp=(x,y,x,round(y+dy,2)) if not rot else (x,y,round(x+(5 if rot==90 else -5),2),y),power=True)
def text(s,x,y,sz=2): out.append(f'(text {q(s)} (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {sz} {sz}) (bold yes)) (justify left)) (uuid {q(U("t"+s))}))')
def wire(x1,y1,x2,y2): out.append(f'(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid {q(U(f"w{x1},{y1},{x2},{y2}"))}))')
def place(c,x,y):
    x,y=g(x),g(y); b=use(c['sym']); ps=pins_of(b)
    rot=90 if c['sym'] in('Device:R','Device:C','Device:L') else 0
    xs=[p[1] for p in ps]; ys=[p[2] for p in ps]
    if rot: rp=(x,round(y-5.08 if c['sym']!='Device:R' else y-3.81,2),x,round(y+(5.08 if c['sym']!='Device:R' else 3.81),2))
    elif c['ref'] in('U1','J1','J4'): rp=(x,round(y-max(ys)-6.35,2),x,round(y-max(ys)-3.81,2))
    elif c['ref'][0] in 'QU' and c['ref'] not in('U3','U5'): rp=(round(x+12.7,2),round(y+5.08,2),round(x+12.7,2),round(y+7.62,2))
    else: rp=(x,round(y-max(max(ys),2.54)-6.35,2),x,round(y-max(max(ys),2.54)-3.81,2))
    ex=[('MPN',c['mpn']),('LCSC',c['lcsc']),('Role',c['role'])]
    inst(c['sym'],c['ref'],c['val'],x,y,rot,c['ref'],c['fp'],ex,c['dnp'],True,rp)
    done=set()
    for n,px,py,a in ps:
        if rot: px,py,a=-py,px,(a+90)%360
        X,Y=round(x+px,2),round(y-py,2)
        if (X,Y) in done: continue
        done.add((X,Y)); net=c['pins'].get(n,'?'); assert net!='?',(c['ref'],n)
        if net is None: out.append(f'(no_connect (at {X} {Y}) (uuid {q(U(c["ref"]+n+"nc"))}))'); continue
        dx,dy={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[a]
        ln=2.54; X2,Y2=round(X+dx*ln,2),round(Y+dy*ln,2); wire(X,Y,X2,Y2)
        if c['ref']=='TP5':
            # Écarter le symbole d’alimentation du disque de mesure.
            wire(X2,Y2,round(X2+6.35,2),Y2)
            X2=round(X2+6.35,2)
        if net in('GND','+3V3'):
            side=net=='GND' and dx and c['ref'] in('U1','U5','J2','J3','J4')
            power(net,X2,Y2,c['ref']+n+'p',{-1:270,1:90}[dx] if side else 0)
        else:
            la={(-1,0):180,(1,0):0,(0,1):270,(0,-1):90}[(dx,dy)]
            j='right' if la in(180,270) else 'left'
            out.append(f'(label {q(net)} (at {X2} {Y2} {la}) (effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid {q(U(c["ref"]+n+"l"))}))')
        if net not in flags and net in('VBUS','GND','VDD_RF','+3V3') and dx:
            flags.add(net); X3,Y3=round(X2,2),Y2
            inst('power:PWR_FLAG',f'#FLG{len(flags):02d}','PWR_FLAG',X3,Y3,0,'flag'+net,rp=(X3,Y3,X3,round(Y3-3.81,2)),power=True,show=False)
# ---------- implantation des blocs (A2) ----------
POS=dict(J1=(45,60),R1=(80,45),R2=(80,60),R9=(80,75),R10=(80,90),U4=(45,112),
 U2=(150,55),C1=(126,85),R3=(157,85),C2=(188,85),R4=(126,102),D1=(157,102),J2=(188,102),
 JP1=(242,91),TP1=(216,109),TP2=(228,109),TP3=(241,109),TP4=(254,109),TP5=(266,109),R20=(252,187),C8=(252,207),U3=(235,55),C3=(224,75),C4=(254,75),
 Q1=(310,55),Q2=(350,55),R5=(310,80),R6=(350,80),R7=(310,95),R8=(350,95),C7=(310,110),
 U1=(95,185),C5=(35,222),C6=(65,222),R11=(95,222),R12=(125,222),R19=(155,222),R13=(35,240),D2=(65,240),SW1=(95,240),SW2=(130,240),J4=(155,245),
 Q3=(225,147),R14=(225,167),C9=(225,187),C10=(225,207),U5=(275,152),R15=(275,172),Y1=(275,187),C11=(275,202),C12=(275,215),
 R16=(325,147),L1=(365,147),C13=(325,167),L2=(365,167),C14=(325,187),
 R17=(215,242),C15=(245,242),L3=(275,242),R18=(215,260),C16=(245,260),AE1=(277,266),J3=(215,275))
FR={'USB':(15,20,100,135),'CHG':(108,20,206,118),'LDO':(210,20,276,122),'VSENSE':(280,20,390,122),'MCU':(15,142,190,268),'RF':(195,127,400,224),'ANT':(195,228,297,286)}
for k,(a,b,c_,d) in FR.items():
    out.append(f'(rectangle (start {a} {b}) (end {c_} {d}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid {q(U("fr"+k))}))'); text(K.BLOCKS[k],a+3,b+5)
for c in K.P: place(c,*POS[c['ref']])
sch=f'''(kicad_sch (version 20231120) (generator "ha_garage_gen") (generator_version "8.0") (uuid {q(ROOT)}) (paper "A3")
(title_block (title "Passerelle ESPHome/Thread - CAME 433,92 MHz") (rev "C") (comment 1 "Genere par scripts/gen_schematic.py"))
(lib_symbols {chr(10).join(libs.values())})
{chr(10).join(out)}
(sheet_instances (path "/" (page "1"))))'''
open(f'{HW}/{NAME}.kicad_sch','w').write(sch)
# ---------- tables + BOM ----------
open(HW+'/sym-lib-table','w').write('(sym_lib_table (version 7)\n  (lib (name "garage")(type "KiCad")(uri "${KIPRJMOD}/lib/garage.kicad_sym")(options "")(descr ""))\n)\n')
open(HW+'/fp-lib-table','w').write('(fp_lib_table (version 7)\n  (lib (name "garage")(type "KiCad")(uri "${KIPRJMOD}/lib/garage.pretty")(options "")(descr ""))\n)\n')
grp={}
for c in K.P: grp.setdefault((c['val'],c['fp'],c['mpn'],c['lcsc'],c['dnp']),[]).append(c)
with open(HW+'/fab/BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Reference','Qte','Valeur','MPN','LCSC','Empreinte KiCad','Role','Monter'])
    for (v,fp,m,l,d),cs in grp.items(): w.writerow([' '.join(c['ref'] for c in cs),len(cs),v,m,l,fp,' ; '.join(dict.fromkeys(c['role'] for c in cs)),'NON' if d else 'oui'])
print(len(K.P),'composants,',len(K.nets()),'nets')
