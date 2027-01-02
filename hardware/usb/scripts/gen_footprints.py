#!/usr/bin/env python3
"""Empreinte du module ESP32-C6-WROOM-1 : plan de pastilles de la fiche Espressif v1.4, figure 11-1. Origine au centre du module.
Les trois autres empreintes de garage.pretty (antenne, quartz, pastille fil) viennent de la carte B.1."""
import os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/lib/garage.pretty/'; N='ESP32-C6-WROOM-1'
ln=lambda l,w,*p:f' (fp_line (start {p[0]:g} {p[1]:g}) (end {p[2]:g} {p[3]:g}) (stroke (width {w}) (type solid)) (layer "{l}"))\n'
box=lambda l,w,a,b,c,d: ln(l,w,a,b,c,b)+ln(l,w,c,b,c,d)+ln(l,w,c,d,a,d)+ln(l,w,a,d,a,b)
P=lambda n,x,y,w,h:f' (pad "{n}" smd rect (at {x:g} {y:g}) (size {w:g} {h:g}) (layers "F.Cu" "F.Paste" "F.Mask"))\n'
X,Y=9,12.75                         # module 18 x 25,5 mm, antenne en haut sur 6 mm
s=f'''(footprint "{N}" (version 20240108) (generator "ha_garage_gen") (layer "F.Cu") (descr "ESP32-C6-WROOM-1, fiche Espressif v1.4, figure 11-1")
 (property "Reference" "REF**" (at 0 6.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "{N}" (at 0 9 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (attr smd)\n'''
for i in range(14):
    y=round(-Y+7.49+1.27*i,3); s+=P(i+1,-8.75,y,1.5,.9)+P(28-i,8.75,y,1.5,.9)
ex,ey=-X+7.495,Y-12.29              # pastille de masse : 9 carres de 0,8 mm au pas de 1,25, trous entre les carres
for a in(-1.25,0,1.25):
    for b in(-1.25,0,1.25): s+=P(29,round(ex+a,3),round(ey+b,3),.8,.8)
s+=f' (pad "29" smd rect (at {ex:g} {ey:g}) (size 3.3 3.3) (layers "F.Cu"))\n'
for a in(-.625,.625):
    for b in(-.625,.625): s+=f' (pad "29" thru_hole circle (at {ex+a:g} {ey+b:g}) (size 0.6 0.6) (drill 0.3) (layers "*.Cu"))\n'
s+=box('F.Fab',.1,-X,-Y,X,Y)+box('F.CrtYd',.05,-9.75,-Y-.25,9.75,Y+.25)
for x in(-X-.1,X+.1): s+=ln('F.SilkS',.12,x,-Y-.1,x,-6)+ln('F.SilkS',.12,x,11.95,x,Y+.1)
s+=ln('F.SilkS',.12,-X-.1,-Y-.1,X+.1,-Y-.1)+ln('F.SilkS',.12,-X-.1,Y+.1,X+.1,Y+.1)+ln('F.SilkS',.3,-9.9,-5.7,-9.9,-4.8)
a=f'(xy -{X} -{Y}) (xy {X} -{Y}) (xy {X} {-Y+6:g}) (xy -{X} {-Y+6:g})'
s+=f''' (zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (name "ANT_2G4_KEEPOUT") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25)
  (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
  (polygon (pts {a})))\n)'''
open(D+N+'.kicad_mod','w').write(s)
