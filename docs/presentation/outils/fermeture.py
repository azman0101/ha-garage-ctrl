#!/usr/bin/env python3
"""Images du boitier de la Rev D pour le film : la carte se pose, puis le couvercle se ferme. Lumiere, couleurs et pieces de hardware/usb/boitier/rendus.py.
Demande Python 3.13 et : pip install bpy==5.3.1
Usage : verifier.py <volumes>, puis fermeture.py <volumes> <sortie> [debut fin]   (debut et fin : pour partager le travail)"""
import math,os,runpy,sys
SRC,OUT=map(os.path.abspath,sys.argv[1:3]); A,B=map(int,sys.argv[3:5]) if len(sys.argv)>4 else (0,37); N=36
ICI=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True)
sys.argv=['rendus.py',SRC,OUT,'ferme']; g=runpy.run_path(ICI+'/../../../hardware/usb/boitier/rendus.py'); bpy,V,O,sc,cam,CARTE=(g[k] for k in('bpy','V','O','sc','cam','CARTE'))
sc.render.resolution_x,sc.render.resolution_y=1040,525; sc.cycles.samples=16
c=V((50,-25,18)); a,e=math.radians(-62),math.radians(32); cam.location=c+345*V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
g['SOL'].location.z=-7.05; doux=lambda u:(u:=min(1,max(0,u)))*u*(3-2*u)
for i in range(A,B):
    u=i/N; carte=28*(1-doux(u/.45)); toit=max(carte,0)+32*(1-doux((u-.5)/.5)) if u<1 else 0
    for n,o in O.items(): o.hide_render=n in('cable','gabarit'); o.rotation_euler.x=0; o.location.z=carte if n in CARTE else toit if n=='couvercle' else 0
    sc.render.filepath=f'{OUT}/f{i:02}.jpg'; bpy.ops.render.render(write_still=True)
