#!/usr/bin/env python3
"""Monte media/timelapse.mp4 : reconstitution, vrai historique git, puis animation d'assemblage.
Usage : timelapse.py geo.json dossier_rendus_kicad dossier_animation sortie.mp4   (demande Pillow et ffmpeg)
Si la voix off existe (voix/voiceover.wav et timings.json, voir voix.py), chaque partie du film prend la duree de sa scene.
dossier_rendus_kicad : <commit>.png et <commit>-b.png, produits par construire.sh."""
import json,os,subprocess as sp,sys
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw,ImageFont
GEO,REN,ANI,OUT=sys.argv[1:5]; ICI=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(GEO)); W,H,FPS=1280,720,24
FOND,ENCRE,VERT,CUIVRE,ROUGE,BLANC,DOUX=(238,242,236),(14,36,27),(11,86,58),(216,142,74),(205,42,32),(255,255,255),(88,108,98)
def F(t,g=400,_c={}):
    if (t,g) not in _c: f=ImageFont.truetype(ICI+'/../media/lexend.woff2',t); f.set_variation_by_axes([g]); _c[t,g]=f
    return _c[t,g]
JOURS=lambda iso:(d:=datetime.fromisoformat(iso).astimezone(ZoneInfo('Europe/Paris'))) and f"{d.day} décembre 2026, {d:%H:%M}"
log=[l.split('\t') for l in sp.run(['git','log','--reverse','--no-merges','--author-date-order','--format=%h\t%aI\t%s','a162014'],cwd=ICI,capture_output=True,text=True,check=True).stdout.splitlines()]
C={h[:7]:(JOURS(d),m) for h,d,m in log}
VX=os.environ.get('VOIX') or ICI+'/../voix'; TV=json.load(open(VX+'/timings.json')) if os.path.exists(VX+'/voiceover.wav') else []
SCENES=[('titre',3),('pieces',14.8),('pistes',9.3),('historique',17),('reste',8.55),('assemblage',9.42),('fin',3)]   # durees sans voix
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
repere('Titre'); plein('Une carte prend forme','Du premier fichier à la carte prête à commander.\n30 et 31 décembre 2026',VERT,3)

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
CUIVRE_F=(158,84,22); B='RECONSTITUTION'; ENTRE='30 décembre 2026, 15:39 à 16:14'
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
for i in range(0,120): pose(carte(int(NP*(i+1)/120),0,0,faits),B,ENTRE,'Les pistes relient les pièces',f'{int(NP*(i+1)/120)} segments sur {NP}. En orange : dessus. En bleu : dessous.')
for i in range(36): pose(carte(NP,int(NV*(i+1)/36),0,faits),B,ENTRE,'Les vias traversent la carte',f'{int(NV*(i+1)/36)} petits trous métallisés sur {NV}.')
for i in range(48): pose(carte(NP,NV,(i+1)/48,faits),B,ENTRE,'La masse remplit les vides','Sauf autour des deux antennes : le cuivre y bloquerait les ondes.')
pose(carte(NP,NV,1,faits),B,ENTRE,'La masse remplit les vides','Sauf autour des deux antennes : le cuivre y bloquerait les ondes.',.8)

# ---- 3. vrai historique
B='VRAI HISTORIQUE GIT'; repere('Vrai historique')
def rendu(f,cadres=()):
    a=Image.open(f'{REN}/{f}.png').convert('RGBA'); m=a.crop((118,88,1483,777)).resize((1040,525),Image.LANCZOS); im=Image.new('RGBA',(W,H),(0,0,0,0)); im.paste(m,(120,90),m); d=ImageDraw.Draw(im)
    for z in cadres: k=1040/1365; d.rounded_rectangle((120+(z[0]-118)*k,90+(z[1]-88)*k,120+(z[2]-118)*k,90+(z[3]-88)*k),8,outline=(255,214,92),width=5)
    return im
ETATS=[('c3dbd83','c3dbd83','Première carte : révision A','Tout est placé et relié.',(),3),
 ('ebeda90','ebeda90','Révision B : le quartz Y1 était trop grand','Son empreinte est corrigée avant toute commande.',((965,128,1243,412),),4),
 ('5f8bc0f','5f8bc0f','Scripts simplifiés','La carte ne change pas : même dessin, code plus court.',(),2.4),
 ('aa0a1aa','aa0a1aa','Les textes passent en anglais','« FIL » devient « WIRE ». Le cuivre ne bouge pas.',((170,496,202,716),(740,90,944,118),(768,338,984,370)),2.4),
 ('aa0a1aa','aa0a1aa-b','Les textes passent en anglais','Même chose au dos de la carte.',((278,414,914,506),(1220,268,1254,596)),2.4),
 ('c30471a','c30471a','Fausse alerte de court-circuit supprimée','Dessin identique, contrôle automatique enfin propre.',(),2.8)]
for h,f,t,s,z,du in ETATS:
    im,_=cadre(B,VERT,C[h][0],t,s); r=rendu(f,z); im.paste(r,(0,0),r); image(im,du)

# ---- 4. le reste du projet
repere('Le reste du projet'); suite=[('4c56c1f','Programme de test radio CAME'),('0f8fd2f','Fichiers pour Seeed Fusion'),('91cf81a','Archive de fabrication en une commande'),('0583244','Firmware ESPHome pour l’ESP32-H2'),('71b7124','Gerbers pour l’assemblage partiel'),('20ce3f4','Contrôles automatiques'),('16aba61','Banc d’essai Thread et bladeRF'),('397e74a','Liste d’achats et cahier des charges du boîtier'),('17691ee','Vidéos pour apprendre à souder'),('a162014','Contrôles limités aux fichiers modifiés')]
for i in range(len(suite)):
    im,d=cadre(B,VERT,C[suite[i][0]][0],'Autour de la carte','Le programme, les contrôles et la documentation.')
    for j,(h,t) in enumerate(suite[:i+1]): y=112+j*50; d.ellipse((60,y-8,76,y+8),fill=CUIVRE if j==i else VERT); d.text((100,y),C[h][0].replace(' décembre 2026',' déc.'),DOUX,F(22,400),'lm'); d.text((290,y),t,ENCRE,F(26,600 if j==i else 400),'lm')
    image(im,.75 if i<len(suite)-1 else 1.8)

# ---- 5. assemblage a venir
repere('Assemblage à venir'); fs=sorted(f for f in os.listdir(ANI) if f.endswith('.png')); assert len(fs)==84,len(fs)
for i,f in enumerate(fs):
    a=Image.new('RGB',(W,H),FOND); a.paste(Image.open(f'{ANI}/{f}').convert('RGB').resize((920,518),Image.LANCZOS),(180,86)); d=ImageDraw.Draw(a); t='IMAGE DE SYNTHÈSE'; w=d.textlength(t,F(22,600)); d.rounded_rectangle((36,26,68+w,68),8,fill=ENCRE); d.text((52,47),t,BLANC,F(22,600),'lm'); d.text((W-36,47),'Date à venir',ENCRE,F(22,500),'rm')
    d.text((36,640),'Et ensuite : la vraie carte',ENCRE,F(30,600),'lm'); d.text((36,682),'Aucune carte n’est encore fabriquée. U1 et J2 seront soudés à la main.',DOUX,F(22,400),'lm'); image(a,2/FPS if i<83 else 2.5)
repere('Fin'); plein('À toi de jouer','Rien n’est encore fabriqué ni mesuré.\nPremière étape : tester sur un montage d’essai.',VERT,3)
repere(None); ff.stdin.close(); assert ff.wait()==0
if TV: sp.run(['ffmpeg','-y','-loglevel','error','-i',MUET,'-i',VX+'/voiceover.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-c:a','aac','-b:a','96k','-movflags','+faststart','-map_metadata','-1',OUT],check=True); os.remove(MUET)
json.dump({'duree':round(n/FPS,1),'reperes':REPERES,'phrases':PH},open(os.path.splitext(OUT)[0]+'.json','w'),ensure_ascii=False); print(n/FPS,REPERES)
