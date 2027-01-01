#!/usr/bin/env python3
"""Images de synthese de l'assemblage, avec le module bpy (Blender).
Usage : rendus_blender.py carte.glb dossier_sortie [vue ...] [--anim] [--brouillon]
La carte et les pieces viennent de KiCad. U1, J1, SW1, SW2, Y1, la batterie et les outils sont des formes simplifiees."""
import math,os,sys
import bpy
from mathutils import Vector as V

GLB,OUT=sys.argv[1:3]; ANIM='--anim' in sys.argv; BR='--brouillon' in sys.argv
VUES=[a for a in sys.argv[3:] if not a.startswith('--')]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---------- materiaux
def mat(nom,c,metal=0.,rug=.5,alpha=1.,emi=0.):
    m=bpy.data.materials.new(nom); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    c=tuple(int(c[i:i+2],16)/255 for i in (1,3,5)); c=tuple(((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c)
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rug; b.inputs['Alpha'].default_value=alpha
    if emi: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emi
    return m
M=dict(cuivre=mat('cuivre','#c98a4b',1,.35),pastille=mat('pastille','#e8c46a',1,.28),soie=mat('soie','#f7f7f2',0,.6),
 masque=mat('masque','#0b6b45',0,.42,.80),fr4=mat('fr4','#b9a76a',0,.7),etain=mat('etain','#d3d6da',1,.2),acier=mat('acier','#c3c7cc',1,.3),
 capot=mat('capot','#c9ccd0',1,.36),noir=mat('noir','#1b1d20',0,.45),blanc=mat('blanc','#f1efe6',0,.5),rouge=mat('rouge','#d3281f',0,.4),
 module=mat('module','#15181c',0,.4),orange=mat('orange','#ef7d1a',0,.45),sol=mat('sol','#dfe6e1',0,.9),argent=mat('argent','#c8ccd2',.75,.38),
 ambre=mat('ambre','#e2a93b',0,.4),ecran=mat('ecran','#0d1512',0,.3),chiffres=mat('chiffres','#7dffb2',0,.4,1,3.),gris=mat('gris','#5b636b',0,.5),cond=mat('cond','#b58a5c',0,.5),self=mat('self','#3c4650',0,.45),led=mat('led','#e9b7a8',0,.25),laiton=mat('laiton','#d9a441',1,.3),tresse=mat('tresse','#b8703a',1,.5))

P=lambda x,y,z=0.: V((x-.05,.05-y,z))   # coordonnees de la carte (mm, y vers le bas)
H=1.6                                    # face composants
def lier(o,m,nom=None,groupe=None):
    o.data.materials.clear(); o.data.materials.append(M[m])
    if nom: o.name=nom
    if groupe is not None: groupe.append(o)
    return o
def boite(c,d,m,g=None,arr=.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if arr: b=o.modifiers.new('b','BEVEL'); b.width=arr; b.segments=3
    return lier(o,m,None,g)
def cyl(a,b,r1,r2,m,g=None,n=48):
    a,b=V(a),V(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2); o=bpy.context.object
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); bpy.ops.object.shade_auto_smooth(); return lier(o,m,None,g)
def tube(pts,r,m,g=None):
    c=bpy.data.curves.new('fil','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for q,p in zip(s.bezier_points,pts): q.co=p; q.handle_left_type=q.handle_right_type='AUTO'
    o=bpy.data.objects.new('fil',c); sc.collection.objects.link(o); return lier(o,m,None,g)
def maille(v,f,m,g=None,lisse=True):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
    if lisse:
        for p in me.polygons: p.use_smooth=True
    return lier(o,m,None,g)
def texte(t,loc,taille,m,g=None,rot=(0,0,0)):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=taille; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.02; o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot
    sc.collection.objects.link(o); return lier(o,m,None,g)

# ---------- carte et pieces exportees par KiCad
bpy.ops.import_scene.gltf(filepath=GLB)
racine=bpy.data.objects['Node_0']; racine.scale=(1000,)*3
CARTE=[]; PIECES={}
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    n=o.data.name
    if n.startswith('garage-gateway'):
        CARTE.append(o); k=n.split('_')[1].split('.')[0]
        m={'copper':'cuivre','pad':'pastille','via':'cuivre','silkscreen':'soie','soldermask':'masque','PCB':'fr4'}[k]; lier(o,m)
    else: PIECES[o.name]=[o]
bpy.context.view_layer.update()
def peindre(o):
    """Couleurs par face : l'export GLB des pieces KiCad n'en porte pas."""
    r=o.name; k=r.rstrip('0123456789'); me=o.data; co=[v.co*1000 for v in me.vertices]; ax=[max(c[i] for c in co)-min(c[i] for c in co) for i in range(3)]; mi=[min(c[i] for c in co) for i in range(3)]; hz=min(range(3),key=lambda i:ax[i])
    corps={'R':'noir','C':'cond','L':'self','D':'led','Q':'noir','U':'noir','J':'blanc'}[k]
    me.materials.clear(); me.materials.append(M[corps]); me.materials.append(M['etain'])
    for f in me.polygons:
        c=f.center*1000
        if k in 'RCLD': m=abs(c.x)>.62
        elif k=='J': m=r=='J2' and (c.y<-.02 if ax[1]>ax[2] else c.z<-.02)
        else: m=abs(c.x)>.84 or (c.z if ax[2]<ax[1] else c.y)<.09
        f.material_index=int(m)
for o in PIECES.values(): peindre(o[0])

# ---------- pieces simplifiees
def u1():
    g=[]; x0,x1,y0,y1=80.05,100.05,14.65,32.65; e=.8
    boite(P((x0+x1)/2,(y0+y1)/2,H+.06+e/2),(x1-x0,y1-y0,e),'module',g)
    boite(P(87,23.65,H+e+1.2),(11.6,15.6,2.3),'capot',g,.25)
    texte('ESP32-H2',P(87,22.6,H+e+2.36),1.9,'gris',g); texte('WROOM-02C',P(87,25.2,H+e+2.36),1.3,'gris',g)
    x,z=94.6,H+e+.09                        # antenne du module, dessin indicatif
    for i in range(6): boite(P(95+.0,17+i*2.4,z),(4.2,.5,.05),'pastille',g); (i<5) and boite(P(97.1 if i%2 else 92.9,18.2+i*2.4,z),(.5,2.9,.05),'pastille',g)
    for i in range(9):
        for y,s in ((y0,1),(y1,-1)): boite(P(80.95+i*1.5,y+s*.42,H+.06+e/2),(.8,.9,e+.06),'pastille',g); cyl(P(80.95+i*1.5,y-s*.02,H+.02),P(80.95+i*1.5,y-s*.02,H+.093+e),.24,.24,'module',g)
    for i in range(10): boite(P(x0+.42,16.9+i*1.5,H+.06+e/2),(.9,.8,e+.06),'pastille',g); cyl(P(x0-.02,16.9+i*1.5,H+.02),P(x0-.02,16.9+i*1.5,H+.093+e),.24,.24,'module',g)
    boite(P(86.32,23.18,H+.04),(1.6,2.8,.04),'pastille',g)
    return g
def j1():
    g=[]; boite(P(83.1,46.2,H+1.65),(8.94,7.3,3.2),'acier',g,1.2); boite(P(83.1,49.75,H+1.65),(7.9,.3,2.3),'noir',g,.9)
    for x in (78.78,87.42):
        for y in (43.22,47.4): boite(P(x,y,H-.2),(.35,1.1,1.8),'acier',g)
    return g
def sw(x,y):
    g=[]; boite(P(x,y,H+.8),(5.1,5.1,1.5),'argent',g,.15); cyl(P(x,y,H+1.5),P(x,y,H+2.1),1.2,1.15,'noir',g)
    for a in (-3,3):
        for b in (-1.88,1.88): boite(P(x+a*.93,y+b,H+.12),(1,.7,.16),'acier',g)
    return g
def y1():
    g=[]; boite(P(71.65,12.85,H+1.75),(4.2,10.5,3.3),'acier',g,1.6); boite(P(71.65,12.85,H+.2),(4.3,11.4,.35),'noir',g); boite(P(71.65,12.85,H+.12),(.8,13,.12),'acier',g); return g
PIECES.update(U1=u1(),J1=j1(),SW1=sw(87.55,4.45),SW2=sw(79.25,4.45),Y1=y1())
for r in ('R18','J3','J4'):
    for o in PIECES.pop(r,()): bpy.data.objects.remove(o)   # R18, J3, J4 : non montes

# ---------- soudures
def conge(x,y,dx,dy,w=.86,h=.82,L=1.15):
    """Soudure de demi-trou : (x,y) bord du module, (dx,dy) direction vers l'exterieur."""
    v=[];f=[];n=9;px,py=-dy,dx
    for i in range(n+1):
        t=i/n; a=t*L; z=h*(1-t)**2.1+.05
        for j in range(7):
            s=(j/6-.5); k=1-abs(2*s)**4*.35; v.append(P(x+dx*a+px*s*w,y+dy*a+py*s*w,H+z*k))
    for i in range(n):
        for j in range(6): a=i*7+j; f.append((a,a+1,a+8,a+7))
    return maille(v,f,'etain')
def cone_soudure(x,y,z=0,s=-1,r=.95,h=1.15):
    v=[];f=[];n=10;k=32
    for i in range(n+1):
        t=i/n; q=r*(1-t)**1.9+.3*(t>0 or 1)*(1-(1-t)**6)*1.0; q=max(q,.28)
        for j in range(k): a=2*math.pi*j/k; v.append(P(x+q*math.cos(a),y+q*1.25*math.sin(a),z+s*h*t))
    for i in range(n):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    f.append(tuple(n*k+j for j in range(k))); return maille(v,f,'etain')
HAUT=[(80.95+i*1.5,14.65,0,-1) for i in range(9)]; BAS=[(80.95+i*1.5,32.65,0,1) for i in range(9)]; COTE=[(80.05,16.9+i*1.5,-1,0) for i in range(10)]
S={'haut':[conge(*a) for a in HAUT],'bas':[conge(*a) for a in BAS],'cote':[conge(*a) for a in COTE]}
S['cote_haut']=S['cote'][:6]; S['coins']=[conge(*HAUT[8]),conge(*BAS[0])]
S['pont']=[]
b=boite(P(80.05-.45,16.9+4*1.5+.75,H+.34),(1.0,1.0,.55),'etain',S['pont'],.24)
S['j2']=[cone_soudure(60.65,42.65),cone_soudure(62.65,42.65)]

# ---------- outils
def fer(pt,dirv,ech=1.):
    g=[]; d=V(dirv).normalized(); p=V(pt); cyl(p,p+d*5*ech,.28*ech,1.6*ech,'acier',g); cyl(p+d*5*ech,p+d*13*ech,1.6*ech,1.9*ech,'acier',g); cyl(p+d*13*ech,p+d*17*ech,2.6*ech,2.6*ech,'laiton',g); cyl(p+d*17*ech,p+d*60*ech,3.6*ech,4.2*ech,'orange',g); return g
def fil_etain(pt,dirv):
    d=V(dirv).normalized(); p=V(pt); return [tube([p,p+d*8+V((0,0,.6)),p+d*22+V((0,0,5))],.32,'etain')]
def pointe(pt,dirv,m):
    g=[]; d=V(dirv).normalized(); p=V(pt); cyl(p,p+d*2.5,.08,.55,'acier',g); cyl(p+d*2.5,p+d*11,.55,.55,'acier',g); cyl(p+d*11,p+d*14,1.9,2.3,m,g); cyl(p+d*14,p+d*48,1.7,2.0,m,g); return g
def fiche(dy):
    """Fiche JST-PH et ses fils ; rouge = broche 1 (+)."""
    g=[]; y=50.9+dy; boite(P(61.65,y+1.2,H+2.5),(5.6,6.6,3.6),'blanc',g,.25)
    return g
def fils(dy,fin_r,fin_n):
    y=54.9+dy; return [tube([P(60.65,y,H+2.5),P(60.4,y+6,H+2.6),*fin_r],.62,'rouge'),tube([P(62.65,y,H+2.5),P(62.9,y+6,H+2.6),*fin_n],.62,'noir')]
G={}
G['fer_coin']=fer(P(92.95,13.6,H+.35),(.35,.75,.8)); G['etain_coin']=fil_etain(P(92.6,13.7,H+.35),(-.9,.55,.12))
G['fer_bord']=fer(P(79.0,24.4,H+.35),(-.55,.8,.8)); G['etain_bord']=fil_etain(P(79.0,24.5,H+.35),(-.9,-.35,.1))
G['tresse']=[boite(P(76.6,23.65,H+.35),(6.0,2.4,.28),'tresse'),]; G['fer_pont']=fer(P(79.0,23.65,H+.55),(-.7,-.35,.85))
G['fer_dos']=fer(P(86.32,24.2,-.12),(.35,.3,-1.)); G['fer_j2']=fer(P(60.2,42.9,-.55),(-.75,-.1,-.8)); G['etain_j2']=fil_etain(P(61.2,42.9,-.6),(.8,.5,-.15))
G['p_rouge']=pointe(P(59.25,30.6,H+1.0),(-.55,.5,1.),'rouge'); G['p_noire']=pointe(P(59.25,32.75,H+1.0),(.85,.1,1.),'noir')
def labo():
    g=fiche(-1.4)+fils(-1.4,[P(56,66,H+2),P(47.5,72,6)],[P(64,68,H+2),P(55.5,73.5,6)])
    c=P(51.5,83,9); boite(c,(46,18,24),'gris',g,1.2); f=c+V((0,9.05,0))
    return g,c
G['labo'],CL=labo()
# facade de l'alimentation, tournee vers la carte et la camera du dessus ; une limite de courant par essai
G['labo']+= [boite(CL+V((0,0,12.1)),(40,13,.4),'ecran',None,.1)]
for n,a in (('50ma','0.05'),('200ma','0.20')): G[n]=[texte(f'3.70 V   {a} A MAX',CL+V((0,0,12.4)),3.5,'chiffres')]
# multimetre pose sous la carte, pour la decharge de C4
def multimetre(x,y,t): return [boite(P(x,y,5),(44,24,10),'orange',None,1.6),boite(P(x,y,10.1),(38,17,.4),'ecran',None,.1),texte(t,P(x,y,10.4),9,'chiffres')]
G['multimetre']=multimetre(44,68,'< 0.1 V'); G['multi33']=multimetre(101,70,'3.3 V')   # valeurs attendues, pas des mesures
G['batterie']=[boite(P(64,90,3.),(34,26,6),'argent',None,1.6),boite(P(64,76.2,3.),(33,3,3.6),'ambre',None,.3),texte('LiPo 1S  3.7 V',P(64,90,6.05),3.4,'noir')]+fiche(8)+fils(8,[P(57,72,5),P(59,77,4)],[P(66,71,5),P(65,77,4)])
G['bat_branchee']=[boite(P(64,72,3.),(34,26,6),'argent',None,1.6),boite(P(64,58.6,3.),(33,3,3.6),'ambre',None,.3),texte('LiPo 1S  3.7 V',P(64,72,6.05),3.4,'noir')]+fiche(-1.4)

# ---------- lumiere, sol, camera
bpy.ops.mesh.primitive_plane_add(size=1200,location=(50,-25,-3.2)); SOL=lier(bpy.context.object,'sol')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.9,.93,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def lampe(loc,cible,e,t):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=t; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(V(cible)-V(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
L=[lampe((-40,60,130),(50,-25,0),260000,70),lampe((170,-90,90),(50,-25,0),110000,60)]
LB=[lampe((-30,40,-120),(55,-30,0),240000,70),lampe((160,-100,-90),(55,-30,0),110000,60)]
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=2000
cam.data.dof.use_dof=True
def viser(cible,d,az,el,f=50,ouv=11,haut=None):
    c=V(cible); a,e=math.radians(az),math.radians(el); cam.location=c+d*V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=f; cam.data.dof.focus_distance=d; cam.data.dof.aperture_fstop=ouv*.02 if d<90 else 2.
tous=[o for o in bpy.data.objects if o.type in('MESH','CURVE','FONT') and o is not SOL]
def montrer(pieces,extra=(),dessous=False):
    vis=set(CARTE); [vis.update(PIECES[r]) for r in pieces]
    for e in extra: vis.update(G[e] if e in G else S[e])
    for o in tous: o.hide_render=o not in vis
    SOL.hide_render=dessous
    for o in L: o.hide_render=dessous
    for o in LB: o.hide_render=not dessous
def lever(r,dz,dxy=(0,0)):
    for o in PIECES[r]:
        if '_o' not in o: o['_o']=tuple(o.location)
        k=.001 if o.parent else 1; o.location=V(o['_o'])+V((dxy[0]*k,dxy[1]*k,dz*k))
def poser():
    cam.data.type='PERSP'; sc.render.resolution_x,sc.render.resolution_y=TAILLE
    for r in PIECES: lever(r,0)

T=set(PIECES); RECU=T-{'U1','J2'}; SANS=T-{'U1'}; U1S=('haut','bas','cote')   # J2 est soude et controle avant U1
def v_dessus():   # vue droite de 108 x 54 mm, pour la carte cliquable
    montrer(T,(*U1S,'j2')); viser(P(50,25),150,-90,90); cam.rotation_euler=(0,0,0); cam.data.type='ORTHO'; cam.data.ortho_scale=108; cam.data.dof.aperture_fstop=99; sc.render.resolution_x,sc.render.resolution_y=1600,800
def v_recue():   montrer(RECU); viser(P(50,27),182,-70,50)
def v_eclatee():
    montrer(T); lever('U1',26); lever('J2',18); viser(P(56,24,9),178,-66,32)
def v_finale():  montrer(T,('bat_branchee','j2',*U1S)); viser(P(54,40),205,-66,46)
def v_u1_aligner(): montrer(T,('j2',)); lever('U1',5.5); viser(P(88,24,4),58,-152,34)
def v_u1_coins(): montrer(T,('j2','coins','fer_coin','etain_coin')); viser(P(88.5,17,2),44,118,44)
def v_u1_bords(): montrer(T,('j2','haut','bas','fer_bord','etain_bord','cote_haut')); viser(P(81,24,2),34,-122,42)
def v_u1_pont():  montrer(T,('j2',*U1S,'pont')); viser(P(80,23.4,2),17,-168,42)
def v_u1_dos():   montrer(T,('j2',*U1S,'fer_dos'),True); viser(P(86,23.2,0),32,-150,-50)
def v_j2_poser(): montrer(SANS); lever('J2',8); viser(P(62,43,5),46,-120,22)
def v_j2_dos():   montrer(SANS,('j2','fer_j2'),True); viser(P(61.5,42.5,-.5),24,-70,-36)
def v_courts():   montrer(SANS,('j2','p_rouge','p_noire')); viser(P(60,31,3),52,-85,44)
def v_labo():     montrer(SANS,('j2','labo','50ma')); viser(P(58,56,3),165,-84,58)
def v_labo_mesure(): montrer(SANS,('j2','labo','50ma','p_rouge','p_noire','multi33')); viser(P(72,52,3),185,-85,58)
def v_decharge(): montrer(SANS,('j2','p_rouge','p_noire','multimetre')); viser(P(58,46,3),120,-85,56)
def v_essai_u1(): montrer(T,(*U1S,'j2','labo','200ma')); viser(P(58,56,3),165,-84,58)
def v_courts_u1(): montrer(T,(*U1S,'j2','p_rouge','p_noire')); viser(P(68,33,3),92,-85,52)
def v_batterie(): montrer(T,(*U1S,'j2','batterie')); viser(P(61,62,2),150,-80,56)
VV={k[2:]:v for k,v in list(globals().items()) if k.startswith('v_')}

sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=16 if BR else 36; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.transparent_max_bounces=6
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.15
TAILLE=(1024,576) if ANIM else (640,420) if BR else (1440,945)
sc.render.image_settings.file_format='PNG'; sc.render.use_persistent_data=True
os.makedirs(OUT,exist_ok=True)
if not ANIM:
    for n in VUES or VV:
        if os.path.exists(os.path.join(OUT,n+'.png')): continue   # reprise
        poser(); VV[n](); sc.render.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
else:   # assemblage image par image, pour le time lapse
    c.samples=10 if BR else 16; sc.render.resolution_percentage=50 if BR else 100
    N=84; ordre=sorted(RECU,key=lambda r:(PIECES[r][0].matrix_world.translation.x)); chute=10
    depart={r:4+i*40/len(ordre) for i,r in enumerate(ordre)}|{'J2':48,'U1':58}
    for f in range(0,N,8 if BR else 1):
        if os.path.exists(os.path.join(OUT,f'a{f:03d}.png')): continue   # reprise
        poser(); montrer({r for r in T if f>=depart[r]},U1S if f>=70 else ())
        for r,d in depart.items():
            t=min(1,max(0,(f-d)/chute)); lever(r,(1-t)**3*(34 if r in('U1','J2') else 22))
        viser(P(51,25),158,-84+28*f/N,48+6*math.sin(f/N*3.14)); sc.render.filepath=os.path.join(OUT,f'a{f:03d}.png'); bpy.ops.render.render(write_still=True)
