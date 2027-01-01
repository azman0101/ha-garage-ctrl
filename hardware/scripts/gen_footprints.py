#!/usr/bin/env python3
"""Empreintes locales : module a demi-trous (pastilles allongees), antenne, pastille fil."""
import os,sys
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HW+'/antenna')
import geometry as G
D=HW+'/lib/garage.pretty/'
def head(n,d,attr,ry,vy): return f'''(footprint "{n}" (version 20240108) (generator "ha_garage_gen") (layer "F.Cu") (descr "{d}")
 (property "Reference" "REF**" (at 0 {ry} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "{n}" (at 0 {vy} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (attr {attr})\n'''
ln=lambda l,w,*p:f' (fp_line (start {p[0]} {p[1]}) (end {p[2]} {p[3]}) (stroke (width {w}) (type solid)) (layer "{l}"))\n'
def box(l,w,a,b,c,d): return ln(l,w,a,b,c,b)+ln(l,w,c,b,c,d)+ln(l,w,c,d,a,d)+ln(l,w,a,d,a,b)
# --- module : plan Espressif fig. 7 ; pastilles 1.5 -> 2.2 mm vers l'exterieur pour la panne
s=head('ESP32-H2-WROOM-02C_HandSolder','ESP32-H2-WROOM-02C, demi-trous 1.5 mm, pastilles allongees de 0.7 mm vers l exterieur','smd',0,8)
P=lambda n,x,y,w,h:f' (pad "{n}" smd rect (at {x:g} {y:g}) (size {w:g} {h:g}) (layers "F.Cu" "F.Paste" "F.Mask"))\n'
for i in range(9): s+=P(i+1,-9.1,-2.9+1.5*i,2.2,.9); s+=P(28-i,9.1,-2.9+1.5*i,2.2,.9)
for i in range(10): s+=P(10+i,-6.75+1.5*i,10.1,.9,2.2)
s+=P(29,-.47,3.73,2.8,1.6)+P(29,-.47,2.01,2.8,.55)
# entraxe 1 mm : 0.5 mm entre percages, 0.45 mm exiges par JLCPCB et Seeed (regle DRC dans garage-gateway.kicad_dru)
for x in(-1.47,-.47,.53): s+=f' (pad "29" thru_hole circle (at {x:g} 3.73) (size 0.9 0.9) (drill 0.5) (layers "*.Cu" "*.Mask"))\n'
s+=box('F.Fab',.1,-9,-10,9,10)+box('F.CrtYd',.05,-10.45,-10.25,10.45,11.45)+ln('F.SilkS',.12,-9,-9.6,-9,-3.7)+ln('F.SilkS',.12,9,-9.6,9,-3.7)
s+=ln('F.SilkS',.3,-10.6,-3.3,-10.6,-2.5)
s+=''' (zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (name "ANT_2G4_KEEPOUT") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25)
  (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
  (polygon (pts (xy -9 -10) (xy 9 -10) (xy 9 -3.7) (xy -9 -3.7))))\n)'''
open(D+'ESP32-H2-WROOM-02C_HandSolder.kicad_mod','w').write(s)
# --- antenne : origine = coin haut gauche de la carte
r,feed,L=G.geom(**G.FINAL)
s=head('ANT_IFA_Meander_433MHz',f'IFA meandre 433.92 MHz, piste 1 mm, developpe {L} mm, FDTD FR4 1.6 mm','exclude_from_pos_files',-1.5,51.5)
s=s.replace(' (property "Reference" "REF**" (at 0 -1.5 0) (layer "F.SilkS")',' (property "Reference" "REF**" (at 20 25 90) (layer "F.Fab")')
s=s.rstrip('\n')+'\n (net_tie_pad_groups "1, 2")\n'
y=G.FINAL['yf']; ys=G.FINAL['ys']
s+=f' (pad "1" smd rect (at {G.GX-.8:g} {y+.5:g}) (size 0.6 1) (layers "F.Cu" "F.Mask"))\n'
s+=f' (pad "2" smd rect (at {G.GX+.6:g} {ys+.5:g}) (size 1.6 1) (layers "F.Cu"))\n'
s+=' (fp_poly (pts '+' '.join(f'(xy {x:g} {y:g})' for x,y in G.outline(r))+') (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu"))\n'
s+=box('F.CrtYd',.05,.5,.5,G.GX,49.5)
open(D+'ANT_IFA_Meander_433MHz.kicad_mod','w').write(s+')')
# --- pastille fil + masse (coax de mesure)
s=head('WirePad_1x02_GND','Fil quart d onde 0.8-1 mm + masse pour coax','through_hole',-2.2,2.4)
s+=' (pad "1" thru_hole circle (at 0 0) (size 2.4 2.4) (drill 1.2) (layers "*.Cu" "*.Mask"))\n (pad "2" thru_hole circle (at 3.2 0) (size 2.4 2.4) (drill 1.2) (layers "*.Cu" "*.Mask"))\n'
s+=box('F.CrtYd',.05,-1.5,-1.5,4.7,1.5); open(D+'WirePad_1x02_GND.kicad_mod','w').write(s+')')
print('antenne : developpe',L,'mm')
# --- quartz compact 49SB-SMD (7,0 x 4,1 mm) : bornes de 1,2 a 3,8 mm du centre ; pastilles prolongees vers l'exterieur
s=head('Crystal_49SB-SMD_7.0x4.1mm_HandSolder','Quartz 49SB-SMD 7.0x4.1 mm (Huiyuan HY13560M49SBSMDOB1R30)','smd',-3.2,3.2)
s+=P(1,-3.2,0,4,1.4)+P(2,3.2,0,4,1.4)+box('F.Fab',.1,-3.5,-2.05,3.5,2.05)+box('F.CrtYd',.05,-5.45,-2.3,5.45,2.3)+ln('F.SilkS',.12,-3.5,-2.2,3.5,-2.2)+ln('F.SilkS',.12,-3.5,2.2,3.5,2.2)
open(D+'Crystal_49SB-SMD_7.0x4.1mm_HandSolder.kicad_mod','w').write(s+')')
