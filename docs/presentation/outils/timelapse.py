#!/usr/bin/env python3
"""Monte media/timelapse.mp4 : reconstitution de la premiere carte, puis vrai historique git jusqu'au schema de la Rev D.
Usage : timelapse.py geo.json dossier_rendus_kicad sortie.mp4   (demande Pillow et ffmpeg)
Si la voix off existe (voix/voiceover.wav et timings.json, voir voix.py), chaque partie du film prend la duree de sa scene.
dossier_rendus_kicad : <commit>.png et <commit>-b.png, et rev-d.png (le schema), produits par construire.sh."""
import json,os,subprocess as sp,sys
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw,ImageFont
GEO,REN,OUT=sys.argv[1:4]; ICI=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(GEO)); W,H,FPS=1280,720,24
FOND,ENCRE,VERT,CUIVRE,ROUGE,BLANC,DOUX=(238,242,236),(14,36,27),(11,86,58),(216,142,74),(205,42,32),(255,255,255),(88,108,98)
def F(t,g=400,_c={}):
    if (t,g) not in _c: f=ImageFont.truetype(ICI+'/../media/lexend.woff2',t); f.set_variation_by_axes([g]); _c[t,g]=f
    return _c[t,g]
JOURS=lambda iso:(d:=datetime.fromisoformat(iso).astimezone(ZoneInfo('Europe/Paris'))) and f"{'1er' if d.day==1 else d.day} {('janvier','décembre')[d.month==12]} {d.year}, {d:%H:%M}"
log=[l.split('\t') for l in sp.run(['git','log','--reverse','--no-merges','--author-date-order','--format=%h\t%aI\t%s','325b8db'],cwd=ICI,capture_output=True,text=True,check=True).stdout.splitlines()]
C={h[:7]:(JOURS(d),m) for h,d,m in log}
for h in ('ed5f1cc','2f23d9a','5c8cfb1','14f9198','d517155'): C[h]=JOURS(sp.run(['git','show','-s','--format=%aI',h],cwd=ICI,capture_output=True,text=True,check=True).stdout.strip()),''   # apres la B.1 ; ed5f1cc : PR 26, fermee
VX=os.environ.get('VOIX') or ICI+'/../voix'; TV=json.load(open(VX+'/timings.json')) if os.path.exists(VX+'/voiceover.wav') else []
SCENES=[('titre',3),('pieces',14.8),('pistes',9.3),('historique',57.3),('reste',8.55),('fin',3)]   # durees sans voix
assert not TV or [s['scene'] for s in TV]==[s for s,_ in SCENES],'scenes de la voix et parties du film differentes'
MUET=OUT+'.muet.mp4' if TV else OUT
ff=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','slow','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart','-map_metadata','-1',MUET],stdin=sp.PIPE)
n=0; REPERES=[]; PH=[]; temps=0; facteur=1
def image(im,s=1/FPS):
    global n,temps
    temps+=s*facteur
    while n<round(temps*FPS): ff.stdin.write(im.tobytes()); n+=1
def repere(t):
    global temps,facteur
    i=len(REPERES)
    if TV:
        vrai=sum(s['duree'] for s in TV[:i]); assert abs(temps-vrai)<.15,(t,temps,vrai); temps=vrai
        if i<len(TV): facteur=TV[i]['duree']/SCENES[i][1]; PH.extend((round(vrai+d,2),p) for d,p in TV[i]['phrases'])
    else: attendu=sum(d for _,d in SCENES[:i]); assert abs(temps-attendu)<.15,(t,temps,attendu)
    if t: REPERES.append((round(temps,1),t))
def cadre(badge,coul,date,titre,sous=''):
    im=Image.new('RGB',(W,H),FOND); d=ImageDraw.Draw(im); w=d.textlength(badge,F(22,600))
    d.rounded_rectangle((36,26,36+w+32,68),8,fill=coul); d.text((52,47),badge,BLANC,F(22,600),'lm'); d.text((W-36,47),date,ENCRE,F(22,500),'rm')
    d.text((36,640),titre,ENCRE,F(30,600),'lm'); d.text((36,682),sous,DOUX,F(22,400),'lm'); return im,d
def plein(t,s,coul,duree):
    im=Image.new('RGB',(W,H),coul); d=ImageDraw.Draw(im); y=H/2-24*len(t.split('\n'))-20
    for l in t.split('\n'): d.text((90,y),l,BLANC,F(58,600),'lm'); y+=72
    for l in s.split('\n'): d.text((92,y+16),l,(214,228,219),F(27,400),'lm'); y+=40
    image(im,duree)

# ---- 1. titre
repere('Titre'); plein('Une carte prend forme','De la révision A à la révision D.\nDu 30 décembre 2026 au 2 janvier 2027',VERT,3)

# ---- 2. reconstitution depuis le fichier final
K=10.4; OX,OY=120,96; q=lambda x,y:(OX+x*K,OY+y*K); SS=2
def carte(pistes=0,vias=0,zones=0,refs=(),actif=(),pads=None):
    im=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(im); k=lambda x,y:tuple(v*SS for v in q(x,y))
    d.rounded_rectangle((*k(0,0),*k(100,50)),6*SS,fill=VERT)
    if zones:
        co=Image.new('L',im.size,0); e=ImageDraw.Draw(co)
        for c,z in D['zones']:
            if c=='F' and len(z)>2: e.polygon([k(*a) for a in z],fill=255)
        lim=k(38+zones*56,0)[0]; e.rectangle((lim,0,W*SS,H*SS),fill=0); im.paste(Image.new('RGBA',im.size,(94,104,62,255)),(0,0),co)
    for l,x,y,x2,y2,w,net in D['pistes'][:pistes]:
        c=CUIVRE if l=='F' else (70,132,160); a,b=k(x,y),k(x2,y2); d.line((a,b),fill=c,width=max(2,int(w*K*SS))); r=w*K*SS/2
        for m in (a,b): d.ellipse((m[0]-r,m[1]-r,m[0]+r,m[1]+r),fill=c)
    for x,y in D['vias'][:vias]: a=k(x,y); d.ellipse((a[0]-5,a[1]-5,a[0]+5,a[1]+5),fill=(238,214,150)); d.ellipse((a[0]-2,a[1]-2,a[0]+2,a[1]+2),fill=ENCRE)
    for r in refs:
        for l,z in D['pads'][r]:
            if l=='F' or r in('J2','J3','J4'): d.polygon([k(*a) for a in z],fill=(226,226,216) if r!='AE1' else CUIVRE)
        if r in D['pieces'] and r!='AE1':
            x,y,x0,y0,x1,y1=D['pieces'][r]; c=(255,214,92) if r in actif else (176,204,188)
            d.rounded_rectangle((*k(x0,y0),*k(x1,y1)),4,outline=c,width=5 if r in actif else 2)
            if r in actif and r[0] in 'UJYSD' or r in('U1','J1','J2','U5'): d.text(k((x0+x1)/2,(y0+y1)/2),r,BLANC,F(26,600),'mm')
    return im.resize((W,H),Image.LANCZOS)
def pose(base,badge,date,t,s,duree=1/FPS):
    im,_=cadre(badge,CUIVRE_F,date,t,s); im.paste(base,(0,0),base); image(im,duree)
CUIVRE_F=(158,84,22); B='RECONSTITUTION DE LA B.1, ARCHIVÉE'; ENTRE='30 décembre 2026, 15:39 à 16:14'
repere('Reconstitution : pièces'); d0=C['d0af46e'][0]; assert d0.endswith('15:39') and C['c3dbd83'][0].endswith('16:14')
pose(carte(),B,ENTRE,'Le contour','100 × 50 mm. Étapes rejouées depuis la carte finale, dans un ordre choisi pour la vidéo.',2.2)
NOMS=[('EMETTEUR',"L'émetteur 433,92 MHz",'U5 fabrique le signal radio des portes.'),('SELECTION',"L'antenne et son filtre",'Le long ruban de cuivre, à gauche, rayonne le signal.'),('ESP32',"Le cerveau : U1, l'ESP32-H2",'Il parle Thread et commande l’émetteur.'),('LDO','Le régulateur 3,3 V','U3 donne une tension stable.'),('CHARGE','La charge de la batterie','U2 recharge la batterie branchée sur J2.'),('USB','La prise USB-C','J1 charge la batterie et le programme.'),('MESURE','La mesure de batterie','Coupée au repos pour ne rien consommer.')]
faits=[]; vus=set()
for cle,t,s in NOMS:
    refs=[r for b,l in D['blocs'] if b.upper().startswith(cle) for r in l if r in D['pads'] and r not in vus]; assert refs,cle; vus|=set(refs)
    pas=1.35/len(refs)
    for r in refs: faits.append(r); pose(carte(refs=faits,actif=refs),B,ENTRE,t,s,pas)
    pose(carte(refs=faits,actif=refs),B,ENTRE,t,s,.45)
reste=[r for r in D['pads'] if r not in vus]; faits+=reste; NP=len(D['pistes']); NV=len(D['vias'])
repere('Reconstitution : pistes')
D['pistes'].sort(key=lambda p:(p[6]=='GND',p[6]))
for i in range(48): pose(carte(int(NP*(i+1)/48),0,0,faits),B,ENTRE,'Les pistes relient les pièces',f'{int(NP*(i+1)/48)} segments sur {NP}. En orange : dessus. En bleu : dessous.')
for i in range(78): pose(carte(NP,int(NV*(i+1)/78),0,faits),B,ENTRE,'Les vias traversent la carte',f'{int(NV*(i+1)/78)} petits trous métallisés sur {NV}.')
for i in range(78): pose(carte(NP,NV,(i+1)/78,faits),B,ENTRE,'La masse remplit les vides','Sauf autour des deux antennes : le cuivre y bloquerait les ondes.')
pose(carte(NP,NV,1,faits),B,ENTRE,'La masse remplit les vides','Sauf autour des deux antennes : le cuivre y bloquerait les ondes.',.8)

# ---- 3. vrai historique
B='VRAI HISTORIQUE GIT'; repere('Vrai historique')
JAUNE=(255,214,92); CADRE=(120,90,1040,525); _R={}   # cadre des rendus dans l'image
def rendu(f,cam=(50,24.9,102),cadres=(),boite=CADRE):
    """Rendu KiCad vu par une camera (centre x, y et largeur, en mm sur la carte) ; cadres en mm. Le dos (-b) est en miroir. Rend l'image et la projection mm -> pixels."""
    if f not in _R: a=Image.open(f'{REN}/{f}.png').convert('RGBA'); _R.clear(); _R[f]=a,a.getbbox()
    a,b=_R[f]; k=(b[2]-b[0])/100; dos=f.endswith('-b'); X,Y,LA,HA=boite; cx,cy,l=cam; e=LA/l
    u=lambda x:100-x if dos else x; x0=u(cx)-l/2; y0=cy-HA/e/2
    m=a.resize((LA,HA),Image.LANCZOS if l>30 else Image.BICUBIC,box=(max(0,b[0]+x0*k),max(0,b[1]+y0*k),min(a.width,b[0]+(x0+l)*k),min(a.height,b[1]+(y0+HA/e)*k)))
    im=Image.new('RGBA',(W,H),(0,0,0,0)); im.paste(m,(X,Y),m); d=ImageDraw.Draw(im); pt=lambda x,y:(X+(u(x)-x0)*e,Y+(y-y0)*e)
    for z in cadres: (xa,ya),(xb,yb)=pt(*z[:2]),pt(*z[2:]); d.rounded_rectangle((min(xa,xb),ya,max(xa,xb),yb),8,outline=JAUNE,width=5)
    return im,pt
def etiquette(d,x,y,t,taille=30,coul=ENCRE,fond=JAUNE,ancre='mm'):
    w=d.textlength(t,F(taille,600)); x-={'m':w/2,'l':0,'r':w}[ancre[0]]; d.rounded_rectangle((x-14,y-taille*.8,x+w+14,y+taille*.8),8,fill=fond); d.text((x,y),t,coul,F(taille,600),'lm')
def cote(im,pt,y,pas,t,coul=JAUNE,taille=34):
    """Cote l'ecart entre les bords des deux premiers trous (diametre 0,50 mm) sous U1, centres a x=86,27."""
    d=ImageDraw.Draw(im); a,b=pt(86.27,y+.25),pt(86.27,y+pas-.25); x=a[0]-pt(86.27+.75,0)[0]; x=a[0]+abs(x)
    for p in (a,b): d.line((a[0],p[1],x+14,p[1]),fill=coul,width=4)
    d.line((x,a[1],x,b[1]),fill=coul,width=6); d.line((x,(a[1]+b[1])/2,x+44,(a[1]+b[1])/2),fill=coul,width=4); etiquette(d,x+58,(a[1]+b[1])/2,t,taille,ENCRE,coul,'lm')
TROUS=(86.27,23.13); PRES=(*TROUS,11); LOIN=(50,24.9,102); doux=lambda u:(u:=min(1,max(0,u)))*u*(3-2*u); glisse=lambda a,b,u:tuple(x+(y-x)*doux(u) for x,y in zip(a,b))
CT=(85.2,21.1,87.34,25.16); VERIF=(28,126,80)
# Une vue par phrase de la scene : vue(u, t) dessine l'avancement u de 0 a 1, t en secondes.
def fixe(f,cadres=()): return lambda u,t:rendu(f,LOIN,cadres)[0]
def relecture(u,t): return rendu('c30471a-b',glisse(LOIN,PRES,(t-.9)/2.3),(CT,) if t>1.2 else ())[0]
def serres(u,t):
    im,pt=rendu('c30471a-b',PRES); cote(im,pt,22.23,.9,'0,40 mm')
    if u>.5: etiquette(ImageDraw.Draw(im),160,576,'Minimum du fabricant : 0,45 mm',28,BLANC,ENCRE,'lm')
    return im
def ecartes(u,t):
    a=rendu('c30471a-b',PRES)[0]; im,pt=rendu('325b8db-b',PRES); im=Image.blend(a,im,doux((t-.3)/.9))
    if t>1.3: cote(im,pt,22.13,1,'0,50 mm',(149,227,201)); etiquette(ImageDraw.Draw(im),160,576,'Minimum du fabricant : 0,45 mm',28,BLANC,ENCRE,'lm')
    return im
def paire(g,d_,lg,ld,cg=ENCRE,cd=ENCRE):
    """Deux vues cote a cote dans le cadre habituel : (rendu, camera, cadres)."""
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for x,v,l,c in ((120,g,lg,cg),(650,d_,ld,cd)):
        if v: r=rendu(*v,(x,90,510,455))[0]; im.alpha_composite(r); d.rounded_rectangle((x,553,x+510,607),8,fill=c); d.text((x+255,580),l,BLANC,F(25,600),'mm')
    return im
def reperes_b1(u,t):
    if u<.53: return paire(('325b8db',(71.4,44,13),((70.6,48.2,72.2,49.8),)),('325b8db',(72,27.5,13),((71.2,24.8,72.8,26.4),)),'D1 : LED de charge','D2 : LED d’état')
    return rendu('325b8db-b',glisse(LOIN,(63,25,46),(u-.53)*5),(REV,) if u>.68 else ())[0]
REV=(40.8,23.6,48.3,26.4)
def archives(u,t):
    Z=[D['pieces'][r][2:6] for r in ('J2','U1')]; im,pt=rendu('325b8db',LOIN,Z if u>.55 else ()); d=ImageDraw.Draw(im)
    if u>.55:
        for z,l in zip(Z,('J2 : batterie','U1')): x,y=pt((z[0]+z[2])/2,z[1]); etiquette(d,x,y-30,l,24)
    return im
# Schema de la Rev D : camera (centre x, y et largeur), en pixels d'une page de 1819 de large
PAGE,S_USB,S_U1,S_RF,S_REV=(910,643,2548),(480,300,900),(412,800,620),(1290,760,900),(1535,1165,520); _D=[]
def schema(a,b=None):
    def vue(u,t):
        if not _D: _D.append(Image.open(f'{REN}/rev-d.png').convert('RGB'))
        g=_D[0]; k=g.width/1819; cx,cy,l=glisse(a,b or a,t/1.1); X,Y,LA,HA=CADRE; h=l*HA/LA
        im=Image.new('RGBA',(W,H),(0,0,0,0)); z=Image.new('RGB',(LA,HA),g.getpixel((4,4))); e=LA/l
        x0,y0=max(0,cx-l/2),max(0,cy-h/2); x1,y1=min(g.width/k,cx+l/2),min(g.height/k,cy+h/2)
        z.paste(g.resize((round((x1-x0)*e),round((y1-y0)*e)),Image.LANCZOS,box=(x0*k,y0*k,x1*k,y1*k)),(round((x0-cx+l/2)*e),round((y0-cy+h/2)*e)))
        im.paste(z,(X,Y)); ImageDraw.Draw(im).rectangle((X,Y,X+LA-1,Y+HA-1),outline=VERT,width=3); return im
    return vue
ETATS=[('c3dbd83','Première carte : révision A','Tout est placé et relié.',fixe('c3dbd83'),2.6),
 ('c3dbd83','Première carte : révision A','Tout est placé et relié.',fixe('c3dbd83'),2.7),
 ('ebeda90','Révision B : le quartz Y1 était trop grand','Son empreinte est corrigée avant toute commande.',fixe('ebeda90',((62.5,2.35,83.2,23.6),)),3.3),
 ('aa0a1aa','Les textes passent en anglais','« FIL » devient « WIRE ». Même travail au dos. Le cuivre ne bouge pas.',lambda u,t:(fixe('aa0a1aa',((3.9,30,6.4,46.6),(46,.3,61.5,2.6),(48,19,64.4,21.5))) if u<.5 else fixe('aa0a1aa-b',((41.2,23.5,89.3,30.9),(16.9,13,19.4,38))))(u,t),2.6),
 ('ed5f1cc','Révision C : rejetée','Quatre couches de cuivre au lieu de deux. Étudiée, jamais retenue.',fixe('ed5f1cc'),4),
 ('c30471a','Révision B : un défaut trouvé à la relecture','Au dos, sous le module U1 : trois trous métallisés.',relecture,4.6),
 ('c30471a','Révision B : des trous trop serrés','L’écart se mesure entre les bords des perçages.',serres,5.9),
 ('325b8db','Révision B.1 : les trous s’écartent','Chaque trou extérieur recule de 0,10 mm. Celui du centre reste en place.',ecartes,3.9),
 ('325b8db','Révision B.1 : la carte se lit mieux','« K » marque la cathode de D1 et D2. Au dos, « rev B.1 ».',reperes_b1,5),
 ('325b8db','Révision B.1 : archivée, à ne pas commander','Une batterie à recharger, et deux pièces à souder à la main : J2 et U1.',archives,5.7),
 ('2f23d9a','Révision D : la carte suivie','Le vrai schéma KiCad.',schema(PAGE),1.6),
 ('2f23d9a','Révision D : alimentée par USB','Ni batterie, ni chargeur. Un fusible et une protection à l’entrée.',schema(PAGE,S_USB),2.7),
 ('2f23d9a','Révision D : un ESP32-C6','Il écoute le réseau Thread en permanence.',schema(S_USB,S_U1),4.1),
 ('2f23d9a','Révision D : la radio de la B.1','Mêmes pièces, mêmes valeurs.',schema(S_U1,S_RF),3),
 ('2f23d9a','Révision D : rien à souder','Toutes les pièces sont posées par le fabricant.',schema(S_RF,PAGE),2),
 ('2f23d9a','Révision D : un schéma, pas encore une carte','Rien à commander avant les essais sur le kit ESP32-C6.',schema(PAGE,S_REV),3.5)]
if TV: V=TV[3]; assert len(V['phrases'])==len(ETATS),'une vue par phrase de la scene historique'; DB=[a for a,_ in V['phrases']]; facteur=1; DU=[b-a for a,b in zip(DB,DB[1:]+[V['duree']])]
else: DU=[e[4] for e in ETATS]
for (h,t,s,vue,_),du in zip(ETATS,DU):
    fond,_=cadre(B,VERT,C[h][0],t,s); N=max(1,round(du*12))
    for i in range(N):   # 12 images par seconde, comme l'atelier
        im=fond.copy(); r=vue(i/N,du*i/N); im.paste(r,(0,0),r); image(im,du/N)

# ---- 4. le reste du projet
repere('Le reste du projet'); suite=[('4c56c1f','Programme de test radio CAME'),('20ce3f4','Contrôles automatiques'),('16aba61','Banc d’essai Thread et bladeRF'),('5c8cfb1','Liste d’achats et mesures guidées'),('14f9198','Carnet d’essais pour le kit ESP32-C6'),('d517155','Firmware de la Rev D')]
for i in range(len(suite)):
    im,d=cadre(B,VERT,C[suite[i][0]][0],'Autour de la carte','Le programme, les contrôles et la documentation.')
    for j,(h,t) in enumerate(suite[:i+1]): y=112+j*50; d.ellipse((60,y-8,76,y+8),fill=CUIVRE if j==i else VERT); d.text((100,y),C[h][0].replace(' décembre 2026',' déc.').replace(' janvier 2027',' janv.'),DOUX,F(22,400),'lm'); d.text((290,y),t,ENCRE,F(26,600 if j==i else 400),'lm')
    image(im,1.25 if i<len(suite)-1 else 2.3)

repere('Fin'); plein('À toi de jouer','Rien n’est encore fabriqué ni mesuré.\nPremière étape : tester sur un montage d’essai.',VERT,3)
repere(None); ff.stdin.close(); assert ff.wait()==0
if TV: sp.run(['ffmpeg','-y','-loglevel','error','-i',MUET,'-i',VX+'/voiceover.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-c:a','aac','-b:a','96k','-movflags','+faststart','-map_metadata','-1',OUT],check=True); os.remove(MUET)
json.dump({'duree':round(n/FPS,1),'reperes':REPERES,'phrases':PH},open(os.path.splitext(OUT)[0]+'.json','w'),ensure_ascii=False); print(n/FPS,REPERES)
