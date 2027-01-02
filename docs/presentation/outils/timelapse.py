#!/usr/bin/env python3
"""Monte media/timelapse.mp4 : l'histoire de la carte, de la batterie a l'USB. Une vue par phrase de voix/script.md.
Usage : timelapse.py dossier_de_travail sortie.mp4   (demande Pillow et ffmpeg)
Le dossier, rempli par construire.sh, contient geo.json (reconstitution), courbes.json (ngspice) et h/ : <commit>.png, <commit>-b.png et rev-d.png (le schema).
Avec la voix (voix/voiceover.wav et timings.json, voir voix.py), chaque vue dure autant que sa phrase. Sans elle, la duree est estimee."""
import ast,json,os,re,subprocess as sp,sys
from datetime import datetime
from multiprocessing import Pool
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw,ImageFont
import voix
T,OUT=sys.argv[1:3]; REN=T+'/h'; ICI=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(T+'/geo.json')); COURBES=json.load(open(T+'/courbes.json')); W,H,FPS=1280,720,24
FOND,ENCRE,VERT,CUIVRE,ROUGE,BLANC,DOUX=(238,242,236),(14,36,27),(11,86,58),(216,142,74),(178,32,24),(255,255,255),(88,108,98)
JAUNE,OK,GRIS,BRUN,CADRE=(255,214,92),(28,126,80),(196,206,199),(158,84,22),(120,90,1040,525)
def F(t,g=400,_c={}):
    if (t,g) not in _c: f=ImageFont.truetype(ICI+'/../media/lexend.woff2',t); f.set_variation_by_axes([g]); _c[t,g]=f
    return _c[t,g]
def date(h,_c={}):
    if h not in _c: d=datetime.fromisoformat(sp.run(['git','show','-s','--format=%aI',h],cwd=ICI,capture_output=True,text=True,check=True).stdout.strip()).astimezone(ZoneInfo('Europe/Paris')); _c[h]=f"{'1er' if d.day==1 else d.day} {('janvier','décembre')[d.month==12]} {d.year}, {d:%H:%M}"
    return _c[h]
def cadre(badge,coul,quand,titre,sous=''):
    im=Image.new('RGB',(W,H),FOND); d=ImageDraw.Draw(im); w=d.textlength(badge,F(22,600))
    d.rounded_rectangle((36,26,36+w+32,68),8,fill=coul); d.text((52,47),badge,BLANC,F(22,600),'lm'); d.text((W-36,47),quand,ENCRE,F(22,500),'rm')
    for y,x,f in ((640,titre,F(30,600)),(682,sous,F(22,400))): assert d.textlength(x,f)<W-72,('texte trop long',x)
    d.text((36,640),titre,ENCRE,F(30,600),'lm'); d.text((36,682),sous,DOUX,F(22,400),'lm'); return im
vide=lambda: Image.new('RGBA',(W,H),(0,0,0,0))

# ---- reconstitution de la B.1, depuis son fichier final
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
NP,NV=len(D['pistes']),len(D['vias']); D['pistes'].sort(key=lambda p:(p[6]=='GND',p[6]))
def groupe(*cles): return [r for b,l in D['blocs'] if b.upper().startswith(cles) for r in l if r in D['pads']]
G1,G2,G3=groupe('EMETTEUR','SELECTION'),groupe('ESP32'),groupe('LDO','CHARGE','USB','MESURE'); assert G1 and G2 and G3; TOUT=[*D['pads']]
def pose(avant,neufs):
    def vue(u,t): k=neufs[:int(len(neufs)*min(1,u/.6))+1]; return carte(refs=avant+k,actif=k)
    return vue
def tracer(u,t): u=min(1,u/.85); return carte(int(NP*min(1,u/.5)),int(NV*min(1,max(0,u-.35)/.3)),max(0,u-.6)/.4,TOUT)
def efface(u,t): return Image.blend(finie(),carte(),doux(t/.9))
def finie(_c=[]):
    if not _c: _c.append(carte(NP,NV,1,TOUT))
    return _c[0]

# ---- rendus KiCad des vrais etats
_R={}
def rendu(f,cam=(50,24.9,102),cadres=(),boite=CADRE):
    """Rendu KiCad vu par une camera (centre x, y et largeur, en mm sur la carte) ; cadres en mm. Le dos (-b) est en miroir. Rend l'image et la projection mm -> pixels."""
    if f not in _R:
        if len(_R)>1: del _R[next(iter(_R))]   # deux rendus en memoire au plus
        a=Image.open(f'{REN}/{f}.png').convert('RGBA'); _R[f]=a,a.getbbox()
    a,b=_R[f]; k=(b[2]-b[0])/100; dos=f.endswith('-b'); X,Y,LA,HA=boite; cx,cy,l=cam; e=LA/l
    u=lambda x:100-x if dos else x; x0=u(cx)-l/2; y0=cy-HA/e/2; assert min(b[0]+x0*k,b[1]+y0*k,a.width-b[0]-(x0+l)*k,a.height-b[1]-(y0+HA/e)*k)>-2,('camera hors du rendu : image etiree',f,cam)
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
def fixe(f,cadres=()): return lambda u,t:rendu(f,LOIN,cadres)[0]
CT=(85.2,21.1,87.34,25.16)
def trous(u,t):
    """B puis B.1, au dos, meme cadrage : les trous sous le module s'ecartent."""
    a,pt=rendu('c30471a-b',glisse(LOIN,PRES,t/1.3),(CT,) if t<1.6 else ()); x=(t-2.3)/.7
    if t<1.5: return a
    if x<0: cote(a,pt,22.23,.9,'0,40 mm')
    else:
        b,pt=rendu('325b8db-b',PRES); a=Image.blend(a,b,doux(x))
        if x>1: cote(a,pt,22.13,1,'0,50 mm',(149,227,201))
    etiquette(ImageDraw.Draw(a),160,576,'Minimum du fabricant : 0,45 mm',28,BLANC,ENCRE,'lm'); return a
zone=lambda r: D['pieces'][r][2:6]
def reperes(f,L,des=0):
    """Rendu entier avec des cadres etiquetes : (zone en mm, texte, haut ou bas)."""
    def vue(u,t):
        vus=L[:1+int(max(0,t-des)/.5)] if t>=des else []; im,pt=rendu(f,LOIN,[z for z,_,_ in vus]); d=ImageDraw.Draw(im)
        for z,l,haut in vus: a,b=pt(z[0],z[1]),pt(z[2],z[3]); w=d.textlength(l,F(24,600))/2+20; etiquette(d,min(max((a[0]+b[0])/2,120+w),1160-w),a[1]-28 if haut else b[1]+28,l,24)
        return im
    return vue
BAT=[(zone('J2'),'prise',1),(zone('U2'),'charge',1),((44.3,28,56,40),'mesure',1)]
MAIN=[(zone('J2'),'J2 : batterie',1),(zone('U1'),'U1 : module',0)]
P,R,N_='4492132','754f174','e709b11'   # Rev D : pieces placees, pistes tracees, carte decoupee
MX,MY=74.15,16.5   # coin du module U1 sur la carte ; son antenne est a droite
TRACE=ast.literal_eval(re.search(r'^ANTENNE = (\[.*?\])$',open(ICI+'/../../../hardware/usb/antenne/fdtd24.py').read(),re.M|re.S)[1])   # vrai trace, modele 3D d'Espressif
def module(im,pt,a=1.):
    """Pose le module ESP32-C6 sur un rendu, a l'echelle : KiCad n'en a pas le modele 3D. a : opacite."""
    c=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(c); r=lambda x0,y0,x1,y1:(*pt(MX+x0,MY+y0),*pt(MX+x1,MY+y1))
    d.rounded_rectangle(r(0,0,25.5,18),4,fill=(24,27,31),outline=(120,126,132),width=2); d.polygon([pt(MX+y,MY+x) for x,y in TRACE],fill=(240,178,96))
    d.rounded_rectangle(r(1.05,1.22,18.65,17.02),5,fill=(196,201,206),outline=(150,156,162),width=2); g=r(1.05,1.22,18.65,17.02); d.text(((g[0]+g[2])/2,(g[1]+g[3])/2),'ESP32-C6',ENCRE,F(max(16,round((g[2]-g[0])/7)),600),'mm')
    if a<1: c.putalpha(c.getchannel('A').point(lambda v:round(v*a)))
    im.alpha_composite(c); return im
def avec_module(f): return lambda u,t:module(*rendu(f,LOIN))
MOD=(73.9,15.4,99.9,35.3); RADIO=(38.6,1.6,74.4,24)
def antennes(u,t):
    im,pt=rendu(P,LOIN); module(im,pt); d=ImageDraw.Draw(im); q=doux(t/1.1)
    for z in ((.3,.6,37.9,49.4),ANT): d.rounded_rectangle((*pt(*z[:2]),*pt(*z[2:])),8,outline=JAUNE,width=5)
    (a,y),(b,_)=pt(38,39.5),pt(93.4,39.5); b=a+(b-a)*q
    d.line((a,y,b,y),fill=JAUNE,width=6)
    for x in (a,b): d.line((x,y-12,x,y+12),fill=JAUNE,width=6)
    if q>=1: etiquette(d,(a+b)/2,y,'55 mm',32)
    return im
ANT=(93.4,15.6,99.9,35.3); COIN=(65,25.5,72)   # le module, sans sortir de l'image (x < 101) ; coupe le haut et le bas de la carte : ne pas y montrer la decoupe
def coin(f,a=1.,cadres=()):
    im,pt=rendu(f,COIN); module(im,pt,a); d=ImageDraw.Draw(im)
    for z in cadres: d.rounded_rectangle((*pt(*z[:2]),*pt(*z[2:])),8,outline=JAUNE,width=5)
    return im,pt
def dessinee(u,t):
    im,pt=rendu(R,LOIN,((.3,.6,37.9,49.4),)); etiquette(ImageDraw.Draw(im),pt(19,0)[0],565,'dessinée sur notre carte',28); return im
def approche(u,t):
    """La camera s'approche et le module se pose."""
    im,pt=rendu(R,glisse(LOIN,COIN,t/1.2)); return module(im,pt,doux((t-.4)/.8))
def embarquee(*note):
    def vue(u,t):
        im,_=coin(R,1,(ANT,))
        if note and t>.3: etiquette(ImageDraw.Draw(im),640,565,note[0],30,*note[1:])
        return im
    return vue
def perte(u,t):
    im,_=coin(R,1,(ANT,)); etiquette(ImageDraw.Draw(im),640,575,'carte pleine : 10 dB perdus',32,BLANC,ROUGE); return im
def decoupe(u,t):
    """La camera recule d'abord : carte entiere, pour voir les deux pattes a leur vraie largeur."""
    cam=glisse(COIN,LOIN,t/.9); a,pt=rendu(R,cam); im=Image.blend(a,rendu(N_,cam)[0],doux((t-1)/.9)); module(im,pt); d=ImageDraw.Draw(im)
    if t>2:
        for y0,y1 in ((0,10),(41,50)):   # pattes, d'apres le contour de gen_pcb.py
            x,ya=pt(101.8,y0); yb=pt(0,y1)[1]; d.line((x,ya,x,yb),fill=ENCRE,width=4)
            for y in (ya,yb): d.line((x-8,y,x+8,y),fill=ENCRE,width=4)
            d.text((x+14,(ya+yb)/2),f'{y1-y0} mm',ENCRE,F(24,600),'lm')
        etiquette(d,520,565,'carte découpée : 0 dB perdu',32,BLANC,OK)
    return im
def profil(u,t):
    """Coupe de cote, a l'echelle : carte de 1,6 mm arretee a x = 93,6 mm, module de 0,86 mm, blindage jusqu'a 3,16 mm, antenne sur les 6 derniers mm."""
    im,d=toile(); k=24; X=lambda x:330+(x-72)*k; Y=lambda z:380-z*k; b=lambda x0,x1,z0,z1,c:d.rectangle((X(x0),Y(z1),X(x1),Y(z0)),fill=c)
    d.rectangle((120,Y(0),X(93.6),Y(-1.6)),fill=VERT); d.text((225,Y(-.8)),'notre carte',BLANC,F(24,600),'mm')
    b(MX,MX+25.5,0,.86,(24,27,31)); b(MX+1.05,MX+18.65,.86,3.16,(196,201,206)); d.text((X(MX+9.85),Y(2)),'module ESP32-C6',ENCRE,F(26,600),'mm'); b(MX+19.4,MX+25.1,.86,1.16,(240,178,96))
    x=X(MX+22.2); etiquette(d,x-30,210,'son antenne, toujours là',28); d.line((x,236,x,Y(1.3)),fill=ENCRE,width=4)
    if t>1.4: d.rounded_rectangle((X(93.9),Y(-.25),X(99.9),Y(-5)),8,outline=ROUGE,width=4); d.text((X(96.9),Y(-2.6)),'vide',ROUGE,F(30,600),'mm')
    return im
def regulateur(u,t): return rendu(P,glisse(LOIN,(62,30.5,44),t/1.4),((57,26.9,65.8,34.2),) if t>1 else ())[0]
def pistes(u,t):
    a,_=rendu(P); b,_=rendu(R); x=int(120+1040*doux(t/2.2)); a.paste(b.crop((0,0,x,H)),(0,0)); d=ImageDraw.Draw(a)
    if 120<x<1160: d.line((x,90,x,615),fill=JAUNE,width=5)
    return a
def dos(u,t):
    im,pt=rendu(R+'-b',glisse(LOIN,(71,14,40),t/1.5),((67.3,7.1,74.9,18.9),) if t>1.2 else ())
    if t>1.6: x,y=pt(71.1,19); etiquette(ImageDraw.Draw(im),x,y+34,'sous le quartz : aucune piste',28)
    return im

# ---- schema de la Rev D : camera (centre x, y et largeur), en pixels d'une page de 1819 de large
PAGE,S_USB,S_U1=(910,643,2548),(480,300,900),(412,800,620); _D=[]
def schema(a,b=None):
    def vue(u,t):
        if not _D: _D.append(Image.open(f'{REN}/rev-d.png').convert('RGB'))
        g=_D[0]; k=g.width/1819; cx,cy,l=glisse(a,b or a,t/1.1); X,Y,LA,HA=CADRE; h=l*HA/LA
        im=Image.new('RGBA',(W,H),(0,0,0,0)); z=Image.new('RGB',(LA,HA),g.getpixel((4,4))); e=LA/l
        x0,y0=max(0,cx-l/2),max(0,cy-h/2); x1,y1=min(g.width/k,cx+l/2),min(g.height/k,cy+h/2)
        z.paste(g.resize((round((x1-x0)*e),round((y1-y0)*e)),Image.LANCZOS,box=(x0*k,y0*k,x1*k,y1*k)),(round((x0-cx+l/2)*e),round((y0-cy+h/2)*e)))
        im.paste(z,(X,Y)); ImageDraw.Draw(im).rectangle((X,Y,X+LA-1,Y+HA-1),outline=VERT,width=3); return im
    return vue
def schema_note(a,b,*notes):
    v=schema(a,b)
    def vue(u,t):
        im=v(u,t); d=ImageDraw.Draw(im)
        for i,(x,c,f) in enumerate(notes):
            if t>1+.6*i: etiquette(d,640,560-62*(len(notes)-1-i),x,30,c,f)
        return im
    return vue

# ---- illustrations, a partir de chiffres sources
def toile(): im=vide(); return im,ImageDraw.Draw(im)
def frise(veille,ordre):
    """Six secondes de la vie de la carte. Appui a 2,3 s : ticket au reveil suivant, ordre au reveil d'apres."""
    def vue(u,t):
        im,d=toile(); X=lambda s:150+s*165; fin=X(6)*doux(t/1.6)+150*(1-doux(t/1.6)) if not ordre else X(6); y0,y1=300,390
        d.rounded_rectangle((X(0),y0,X(6),y1),10,fill=(222,229,223))
        d.rounded_rectangle((X(0),y0,max(X(0)+20,fin),y1),10,fill=GRIS if veille else OK)
        if veille:
            for s in range(7):
                if X(s)<=fin+4: d.rectangle((X(s)-7,y0-14,X(s)+7,y1+14),fill=OK)
            d.text((X(.5),345),'dort',ENCRE,F(26,500),'mm'); d.text((X(1.5),345),'dort',ENCRE,F(26,500),'mm')
        else: d.text((X(1.1),345),'écoute, sans pause',BLANC,F(28,600),'mm')
        for s in range(7): d.text((X(s),428),f'{s} s',DOUX,F(22),'mm')
        if veille: etiquette(d,X(0)-7,240,'réveil',24,BLANC,OK,'lm')
        if ordre or not veille:
            p=min(1,t/.4) if ordre else min(1,max(0,t-1)/.3); a=X(2.3)
            if p>0: d.line((a,150,a,y0-4),fill=ROUGE,width=5); d.polygon([(a-11,y0-22),(a+11,y0-22),(a,y0-2)],fill=ROUGE); etiquette(d,a,140,'appui dans Home Assistant',26,BLANC,ROUGE)
        if ordre and t>.4:
            b=X(2.3)+(X(4)-X(2.3))*doux((t-.4)/.7); d.line((X(2.3),480,b,480),fill=ROUGE,width=8)
            if t>1: etiquette(d,X(3.15),530,'l’ordre attend deux réveils',28,ENCRE,JAUNE)
        if not veille and t>1.4: etiquette(d,X(2.3),490,'ordre entendu aussitôt',28,ENCRE,JAUNE)
        return im
    return vue
def courants(u,t):
    im,d=toile(); X=lambda a:390+a*1.35
    for i,(n,a,c,x) in enumerate((('B.1, sur batterie',153,GRIS,'environ 150 mA'),('Rev D, sur USB',397,OK,'397 mA'))):
        y=190+i*130; q=doux((t-.5-i*.5)/1); d.text((365,y),n,ENCRE,F(26,500),'rm'); d.rounded_rectangle((X(0),y-36,X(0)+max(8,a*1.35*q),y+36),4,fill=c)
        if q>=1: d.text((X(a)+14,y),x,ENCRE,F(26,600),'lm')
    if t>2: d.line((X(500),130,X(500),400),fill=ROUGE,width=5); d.text((X(500)+10,440),'petit chargeur USB : 500 mA',ROUGE,F(26,600),'rm')
    d.text((X(0),510),'Courant au plus, d’après les fiches des composants',DOUX,F(22),'lm'); return im
def graphe(nom,xs,ys,lim,limtxt,unite,note,tout=False):
    """Courbe ngspice : xs=(fin, pas, facteur), ys=(bas, haut, pas). Un seul axe."""
    P_=COURBES[nom]; fx,px,kx=xs; y0,y1,py=ys; X=lambda v:230+v/fx*880; Y=lambda v:520-(v-y0)/(y1-y0)*400
    def vue(u,t):
        im,d=toile(); q=1 if tout else doux(t/max(1.5,.6*t/max(u,.01)))
        v=y0
        while v<=y1+1e-9: d.line((230,Y(v),1110,Y(v)),fill=(212,220,214),width=2); d.text((215,Y(v)),f'{v:.1f}'.replace('.',',').replace(',0','') if py>=1 else f'{v:.1f}'.replace('.',','),DOUX,F(22),'rm'); v+=py
        v=0
        while v<=fx+1e-9: d.text((X(v),548),f'{v:g} {unite}',DOUX,F(20),'mm'); v+=px
        d.text((230,96),'Tension, en volts',DOUX,F(22),'lm'); d.line((230,Y(lim),1110,Y(lim)),fill=ROUGE,width=4); d.text((1106,Y(lim)+(22 if lim==18 else -22)),limtxt,ROUGE,F(24,600),'rm')
        pts=[(X(a*kx),Y(b)) for a,b in P_ if a*kx<=fx*q]
        if len(pts)>1: d.line(pts,fill=VERT,width=5,joint='curve')
        if tout:
            a,b=min((p for p in P_ if p[0]*kx>5),key=lambda p:p[1]) if nom=='rail' else max(P_,key=lambda p:p[1]); x,y=X(a*kx),Y(b); d.ellipse((x-10,y-10,x+10,y+10),fill=VERT,outline=BLANC,width=3); etiquette(d,x+30,y+(44 if nom=='rail' else -30),note,32,ENCRE,JAUNE,'lm')
        return im
    return vue
RAIL=lambda tout:graphe('rail',(18,3,1e3),(2.9,3.4,.1),3.0,'minimum du module : 3,0 V','ms','3,24 V',tout)
CHAUD=lambda tout:graphe('chaud',(40,10,1e6),(0,20,5),18,'limite du régulateur : 18 V','µs','7,1 V',tout)
def chaleur(avec):
    def vue(u,t):
        im,d=toile(); X=lambda v:160+v*7.2; y=330; q=doux((t-.6)/1.6) if avec else 0; d.rounded_rectangle((X(0),y-40,X(130),y+40),8,fill=(222,229,223)); d.rounded_rectangle((X(0),y-40,X(50),y+40),8,fill=GRIS); d.text((X(25),y),'boîtier : 50 °C',ENCRE,F(26,500),'mm')
        d.line((X(125),y-70,X(125),y+48),fill=ROUGE,width=6); d.text((X(125),y-98),'limite : 125 °C',ROUGE,F(26,600),'mm')
        if q: d.rectangle((X(50),y-40,X(50+22*q),y+40),fill=CUIVRE)
        if q>=1: etiquette(d,X(72),y-88,'régulateur : 72 °C',30)
        for v in range(0,126,25): d.text((X(v),y+72),f'{v}',DOUX,F(22),'mm')
        return im
    return vue
def doutes(u,t):
    im,d=toile()
    for i,x in enumerate(('Le 3,3 V tient-il ?','Le branchement est-il sans danger ?','Le régulateur chauffe-t-il trop ?')):
        if t>.3+.5*i: y=200+i*110; d.ellipse((250,y-32,314,y+32),fill=VERT); d.text((282,y),str(i+1),BLANC,F(30,600),'mm'); d.text((350,y),x,ENCRE,F(34,500),'lm')
    return im
def liste(L,coul,fait,pas=.45):
    def vue(u,t):
        im,d=toile()
        for i,x in enumerate(L):
            if t<pas*i: break
            y=130+i*84; d.ellipse((190,y-22,234,y+22),outline=coul,width=5,fill=coul if fait else None)
            if fait: d.line((201,y+1,209,y+10,224,y-9),fill=BLANC,width=6,joint='curve')
            d.text((265,y),x,ENCRE,F(30,500),'lm')
        return im
    return vue
def banc(u,t):
    im,d=toile()
    for x,a,b in ((160,'Home Assistant','le vrai'),(760,'Programme de la carte','compilé pour ordinateur')): d.rounded_rectangle((x,220,x+360,400),14,fill=VERT); d.text((x+180,290),a,BLANC,F(27,600),'mm'); d.text((x+180,338),b,(214,228,219),F(24),'mm')
    d.line((520,310,760,310),fill=ENCRE,width=5); s=(t/1.6)%1; x=540+200*(s*2 if s<.5 else 2-s*2); d.ellipse((x-14,296,x+14,324),fill=CUIVRE); d.text((640,360),'ordres, réglages',DOUX,F(22),'mm'); return im
def coupures(u,t):
    im,d=toile(); n=int(147*min(1,u/.62))
    for i in range(n): x,y=180+i%21*44,130+i//21*44; d.rounded_rectangle((x,y,x+32,y+32),5,fill=CUIVRE if i<72 else OK)
    for x,c,k in ((180,CUIVRE,f'{min(n,72)} fois l’ancienne version'),(620,OK,f'{max(0,n-72)} fois la nouvelle')): d.rounded_rectangle((x,470,x+32,502),5,fill=c); d.text((x+46,486),k,ENCRE,F(26,500),'lm')
    if n==147: etiquette(d,640,560,'0 mélange',30)
    return im
def age(u,t):
    im,d=toile(); X=lambda s:160+s*120; y=330; d.rounded_rectangle((X(0),y-45,X(8),y+45),10,fill=(240,208,204)); d.rounded_rectangle((X(0),y-45,X(5),y+45),10,fill=OK); d.text((X(2.5),y),'accepté',BLANC,F(30,600),'mm'); d.text((X(6.5),y),'refusé',ROUGE,F(30,600),'mm')
    for s in range(0,9): d.text((X(s),y+75),f'{s} s',DOUX,F(22),'mm')
    s=7*doux((t-.3)/2.4); d.polygon([(X(s)-16,y-85),(X(s)+16,y-85),(X(s),y-52)],fill=ENCRE); d.text((X(s),y-110),'âge de l’ordre',ENCRE,F(26,600),'mm'); return im
def photo3d(f,note=None):
    def vue(u,t):
        im,d=toile(); a=Image.open(f'{T}/boitier/{f}.jpg'); h=round(a.width*CADRE[3]/CADRE[2]); y=(a.height-h)//2; im.paste(a.crop((0,y,a.width,y+h)).resize(CADRE[2:],Image.LANCZOS),CADRE[:2])
        if note and t>.5: etiquette(d,640,565,note,30,BLANC,ROUGE)
        return im
    return vue
def ferme(u,t):
    im=vide(); im.paste(Image.open(f'{T}/boitier/f{min(36,int(36*max(0,u-.04)/.8)):02}.jpg'),CADRE[:2]); return im
def epaisseurs(neuf):
    """Coupes simplifiees des deux boitiers, a la meme echelle. Cotes de hardware/archive-batterie/boitier/boitier.py et hardware/usb/boitier/boitier.py ; z = 0 sous la carte."""
    def boite(d,x0,bas,z0,z1,lx,marge,mur,coul,bat):
        k=3.9; X=lambda x:x0+(x+marge+mur)*k; Y=lambda z:bas-(z-z0)*k
        d.rounded_rectangle((X(-marge-mur),Y(z1),X(lx+marge+mur),Y(z0)),10,fill=coul); d.rectangle((X(-marge),Y(z1-2),X(lx+marge),Y(z0+2)),fill=FOND)
        if bat: d.rectangle((X(50),Y(-7.9),X(85),Y(-14.4)),fill=CUIVRE); d.text((X(67.5),Y(-11.2)),'batterie',ENCRE,F(20,600),'mm')
        d.rectangle((X(0),Y(1.6),X(lx),Y(0)),fill=VERT); d.rectangle((X(74),Y(4.8),X(99),Y(1.6)),fill=GRIS)
        return X(-marge-mur),X(lx+marge+mur),Y(z1),Y(z0)
    def vue(u,t):
        im,d=toile()
        for i,(x0,c) in enumerate(((150,(140,-16.4,11.6,100,5,2,DOUX,True)),(690,(0,-7,9.6,100,5.5,2,OK,False)))):
            if i and not neuf: break
            if i and t<.5: break
            a,b,h,bas=boite(d,x0,400,*c[1:]); s='28 mm' if not i else '16,6 mm'; d.line((a-24,h,a-24,bas),fill=ENCRE,width=5)
            for y in (h,bas): d.line((a-34,y,a-14,y),fill=ENCRE,width=5)
            etiquette(d,(a+b)/2,bas+56,s,36,BLANC if i else ENCRE,OK if i else GRIS); d.text(((a+b)/2,250),('Avec batterie','Sans batterie')[i],ENCRE,F(28,600),'mm')
        return im
    return vue
def distances(u,t):
    im,pt=rendu(N_,(50,25,102),(),(252,158,776,388)); d=ImageDraw.Draw(im); q=doux(t/.9); f=vide(); e=ImageDraw.Draw(f)
    for m,c,w in ((5.5,DOUX,4),(7.5,DOUX,4)): a,b=pt(-m,-m),pt(100+m,50+m); e.rounded_rectangle((*a,*b),22,outline=c,width=w)
    im.alpha_composite(f); z=[pt(*p) for p in ((.3,.6),(37.9,49.4),(93.4,15.6),(99.7,35.2))]
    if t>1:
        for a,b in ((z[0],z[1]),(z[2],z[3])): d.rounded_rectangle((*a,*b),6,outline=JAUNE,width=5)
    if t>1.8:
        for (a,b),x in (((pt(-5.5,25),pt(.3,25)),0),((pt(99.7,25),pt(105.5,25)),1)): d.line((*a,*b),fill=ROUGE,width=7)
        y=pt(0,25)[1]; etiquette(d,pt(3,0)[0],y,'paroi à 5 mm',26,BLANC,ROUGE,'lm'); etiquette(d,pt(97,0)[0],y,'et ici aussi',26,BLANC,ROUGE,'rm')
    return im
def marges(u,t):
    im,d=toile(); X=lambda v:470+v*78; L=(('Pattes, à la fermeture',2.4),('Une seule vis murale',2.5),('Appui fort sur le couvercle',3.0),('Branchement du câble',7.5))
    for i,(n,v) in enumerate(L):
        y=150+i*84; q=doux((t-.25*i)/.9); d.text((450,y),n,ENCRE,F(26,500),'rm'); d.rounded_rectangle((X(0),y-26,X(0)+max(8,v*78*q),y+26),4,fill=OK)
        if q>=1: d.text((X(v)+14,y),f'× {v:.1f}'.replace('.',','),ENCRE,F(26,600),'lm')
    d.line((X(2),104,X(2),446),fill=ROUGE,width=5); d.text((X(2),478),'demandé : × 2',ROUGE,F(26,600),'mm'); return im
def plein(t,s,carte_=False):
    def vue(u,dt):
        im=Image.new('RGBA',(W,H),VERT); d=ImageDraw.Draw(im); y=110 if carte_ else 260
        for l in t.split('\n'): d.text((90,y),l,BLANC,F(54,600),'lm'); y+=68
        for l in s.split('\n'): d.text((92,y+4),l,(214,228,219),F(27),'lm'); y+=40
        if carte_: d.rounded_rectangle((330,300,950,620),16,fill=FOND); im.alpha_composite(rendu(N_,LOIN,(),(350,318,580,290))[0])
        return im
    return vue

# ---- le recit : pour chaque scene de voix/script.md, son repere et une vue par phrase (etiquette, couleur, date, titre, sous-titre, vue)
REC=('RECONSTITUTION DE LA B.1',BRUN,''); GIT=lambda h:('VRAI ÉTAT DU PROJET',VERT,date(h)); POSE=lambda h:('VRAI ÉTAT, MODULE DESSINÉ DESSUS',VERT,date(h)); SCH=('VRAI SCHÉMA DE LA REV D',VERT,date('2f23d9a')); ILL=('ILLUSTRATION',DOUX,''); CAL=('CALCUL',BRUN,''); SIM=('SIMULATION NGSPICE',BRUN,''); SIM24=('SIMULATION À 2,4 GHz',BRUN,''); S3D=('IMAGE DE SYNTHÈSE',BRUN,''); ECH=('DESSIN À L’ÉCHELLE',DOUX,''); PC=('ESSAI SUR ORDINATEUR',VERT,'')
RECIT=[('titre','Titre',[(None,plein('Pourquoi la carte\na perdu sa batterie','',True))]),
('batterie','L’idée : une batterie',[
 (*REC,'Une carte sans aucun câble','Première idée : une batterie, et c’est tout.',lambda u,t:finie()),
 (*REC,'On rejoue sa construction','Étapes rejouées depuis la carte finale, dans un ordre choisi pour le film.',efface),
 (*REC,'Commander les portes','U5 fabrique le signal. Le long ruban de cuivre, à gauche, est l’antenne.',pose([],G1)),
 (*REC,'Entendre la maison','U1, un ESP32-H2, reçoit les ordres par le réseau Thread.',pose(G1,G2)),
 (*REC,'Vivre sur batterie','Prise, chargeur, mesure, régulateur : beaucoup de pièces pour l’énergie.',pose(G1+G2,G3)),
 (*REC,'Les pistes relient le tout','Le cuivre remplit ensuite les vides, sauf autour des antennes.',tracer)]),
('historique','De la A à la B.1',[
 (*GIT('c3dbd83'),'Révision A','Tout est placé et relié.',fixe('c3dbd83')),
 (*GIT('ebeda90'),'Révision B : le quartz à la bonne taille','Corrigé avant toute commande.',fixe('ebeda90',((62.5,2.35,83.2,23.6),))),
 (*GIT('ed5f1cc'),'Révision C : rejetée','Quatre couches de cuivre au lieu de deux.',fixe('ed5f1cc')),
 (*GIT('325b8db'),'Révision B.1 : des trous moins serrés','Au dos, sous le module U1. L’écart se mesure entre les bords.',trous),
 (*GIT('325b8db'),'Révision B.1 : prête, sur le papier','Dessinée et contrôlée. Jamais fabriquée.',fixe('325b8db'))]),
('bascule','Pourquoi quitter la batterie',[
 (*GIT('325b8db'),'Pourquoi l’abandonner ?','Le dessin est bon. Le problème est ailleurs.',fixe('325b8db')),
 (*GIT('325b8db'),'La batterie décide de tout','Elle prend des pièces, de la place, et impose son rythme.',reperes('325b8db',BAT,.3)),
 (*CAL,'Dormir pour durer','2 à 4 mois d’autonomie d’après le calcul, avec un réveil par seconde.',frise(True,False)),
 (*CAL,'Dormir, c’est répondre plus tard','L’émission part 1 à 2 secondes après l’appui, d’après le calcul.',frise(True,True)),
 (*GIT('325b8db'),'Recharger, et souder','Deux pièces restent à souder à la main : J2 et U1.',reperes('325b8db',MAIN,1.6)),
 (*SCH,'La décision : l’USB','Ni batterie, ni chargeur. Un fusible et une protection à l’entrée.',schema(PAGE,S_USB)),
 (*SCH,'Révision D','Une nouvelle lettre, car c’est une nouvelle conception.',schema(S_USB,PAGE)),
 (*SCH,'Le prix à payer','Coupure de courant : la carte s’arrête.',schema_note(PAGE,PAGE,('Sans courant : carte arrêtée',BLANC,ROUGE))),
 (*SCH,'Un prix accepté','Les télécommandes d’origine ne dépendent pas de la carte.',schema_note(PAGE,PAGE,('La télécommande reste en secours',BLANC,OK)))]),
('cerveau','Un module toujours éveillé',[
 (*ILL,'Plus besoin de dormir','Alimentée en permanence, la carte écoute en permanence.',frise(False,False)),
 (*SCH,'Nouveau module : ESP32-C6','Il écoute Thread sans pause, mais ne sert pas de relais aux autres appareils.',schema(PAGE,S_U1)),
 (*SCH,'Rien à souder à la main','Le fabricant pose les 39 pièces, module compris.',schema_note(S_U1,S_U1,('39 pièces posées en usine',ENCRE,JAUNE))),
 (*SCH,'Thread aujourd’hui, Wi-Fi possible','La même puce sait parler les deux.',schema_note(S_U1,S_U1,('Thread : utilisé',BLANC,OK),('Wi-Fi : possible',ENCRE,JAUNE))),
 (*SCH,'Le Wi-Fi n’est pas développé','Le jour venu, il suffirait de changer le programme, pas la carte.',schema_note(S_U1,S_U1,('Thread : utilisé',BLANC,OK),('Wi-Fi : pas développé',BLANC,DOUX))),
 (*CAL,'Une exigence nouvelle : plus de courant','Le pire cas est en Wi-Fi. Même un petit chargeur doit suffire.',courants)]),
('simulations','Trois doutes, trois simulations',[
 (*ILL,'Simuler avant de dessiner','Trois doutes à lever, sans rien fabriquer.',doutes),
 (*SIM,'1. Le 3,3 V tient-il ?','Chargeur à 4,75 V, câble médiocre, et le plus gros appel de courant.',RAIL(False)),
 (*SIM,'1. Oui : 3,24 V au plus bas','Courbe calculée par un modèle simplifié du régulateur.',RAIL(True)),
 (*SIM,'2. Et si on branche d’un coup ?','Le câble et les condensateurs font bondir la tension.',CHAUD(False)),
 (*SIM,'2. Un pic de 7,1 V','D3, la protection d’entrée, limite le bond.',CHAUD(True)),
 (*CAL,'3. Le régulateur chauffe-t-il trop ?','Il écoute jour et nuit, enfermé dans un boîtier.',chaleur(False)),
 (*CAL,'3. 72 °C en écoute permanente','Calculé pour un boîtier déjà à 50 °C.',chaleur(True)),
 (*CAL,'Des calculs, pas des mesures','Ils évitent de grosses erreurs. Ils ne remplacent pas un multimètre.',liste(('3,3 V : tient, en simulation','Branchement : sans danger, en simulation','Chaleur : acceptable, par calcul'),BRUN,False,.3))]),
('dessin','Le dessin de la Rev D',[
 (*GIT(P),'La Rev D prend forme','Même format que la B.1 : 100 × 50 mm, deux couches, une seule face de pièces.',fixe(P)),
 (*GIT(P),'La radio ne bouge pas','Mêmes pièces, mêmes positions. L’antenne devra tout de même être réglée.',fixe(P,(RADIO,))),
 (*POSE(P),'Deux antennes, deux bords','À gauche, celle des portes. À droite, celle du module.',antennes),
 (*GIT(P),'Le câble en haut, les doigts en bas','La LED est entre les deux boutons.',reperes(P,[((74.9,.3,85.5,9),'câble USB',0),((71.8,42.8,92,48.4),'boutons',1)],.2)),
 (*GIT(P),'Le régulateur étale sa chaleur','Sa languette sera soudée sur 1 cm² de cuivre, loin du quartz.',regulateur),
 (*GIT(R),'Les pistes apparaissent','Les deux vrais états : pièces placées, puis carte tracée.',pistes),
 (*GIT(R),'Rien sous le quartz','Un signal qui passerait là perturberait la fréquence.',dos)]),
('antenne','La surprise de l’antenne',[
 (*GIT(R),'Première antenne : celle des portes','433 MHz. C’est à nous de la dessiner, puis de la régler.',dessinee),
 (*POSE(R),'Deuxième antenne : Thread et Wi-Fi','2,4 GHz. Celle-là, nous n’avons pas à la dessiner.',approche),
 (*POSE(R),'Elle est embarquée sur le module','Espressif l’a imprimée sur son ESP32-C6. Elle arrive avec lui.',embarquee('déjà sur le module ESP32-C6',ENCRE,JAUNE)),
 (*POSE(R),'Une surprise, en simulation','L’antenne est bonne. C’est l’endroit où on la pose qui compte.',embarquee()),
 (*POSE(R),'Notre carte gêne l’antenne du module','Même sans cuivre, la plaque placée dessous la dérègle.',embarquee('sous l’antenne : notre carte',BLANC,ROUGE)),
 (*SIM24,'10 dB perdus avec une carte pleine','Simulation 3D avec le tracé officiel de l’antenne.',perte),
 (*POSE(N_),'On découpe la carte, pas l’antenne','En simulation : 0,4 dB de perte dans le boîtier, 1,4 dB avec câble, vis et mur en plâtre.',decoupe),
 (*ECH,'Vue de côté : l’antenne dépasse','Le Wi-Fi utiliserait la même antenne. Le programme ne s’en sert pas.',profil),
 (*GIT(N_),'Des règles vérifiées à chaque modification','Le contrôle refuse la carte si une seule n’est pas tenue.',liste(('Aucune piste au dos du quartz','Masse continue sous la ligne radio','Carte découpée autour de l’antenne Thread','Alimentations en pistes larges','Règles électriques de KiCad : 0 erreur'),OK,True,.4))]),
('boitier','Un boîtier plus fin',[
 (*S3D,'Il reste à protéger la carte','Le boîtier de la Rev D, câble USB branché.',photo3d('ferme')),
 (*ECH,'L’ancien : 28 mm d’épaisseur','La batterie se logeait sous la carte.',epaisseurs(False)),
 (*ECH,'Le nouveau : 16,6 mm','Les deux boîtiers sont dessinés à la même échelle.',epaisseurs(True)),
 (*S3D,'Deux pièces, quatre clics','Une languette pour BOOT, un petit trou pour RESET, une prise pour le câble.',ferme),
 (*ECH,'Du vide autour des antennes','Une exception : deux petits appuis au bord gauche, à 0,5 mm du cuivre.',distances),
 (*CAL,'Des marges vérifiées','Calculé pour du PETG. Une vraie impression varie, surtout entre les couches.',marges),
 (*S3D,'Dessiné, jamais imprimé','À essayer le jour où la carte existera.',photo3d('ferme','pas encore imprimé'))]),
('essais','Le programme, déjà à l’essai',[
 (*PC,'Le programme, sans la carte','Thread et la radio y sont imités : rien ne part vers une porte.',banc),
 (*PC,'147 coupures pendant l’enregistrement','Chaque carré : une coupure simulée, un octet plus loin que la précédente.',coupures),
 (*PC,'Jamais d’ouverture en retard','Cette limite de 5 secondes ne se règle pas plus haut.',age)]),
('fin','Ce qu’il reste à prouver',[
 (*POSE(N_),'Reste la réalité','La Rev D telle qu’elle est dessinée aujourd’hui.',avec_module(N_)),
 (*POSE(N_),'Jamais fabriquée, jamais mesurée','Antenne, portée, chaleur, délais : tout reste à vérifier.',avec_module(N_)),
 ('À FAIRE',ROUGE,'','Cinq essais sur un kit ESP32-C6','Aucun n’est encore fait.',liste(('Câbler le montage d’essai','Recevoir un ordre par Thread','Lire le message au Flipper Zero','Mesurer les durées à la bladeRF','Ouvrir les deux portes, sous surveillance'),ROUGE,False)),
 (None,plein('D’abord les essais,\nensuite la commande.','Rien à acheter pour la Rev D aujourd’hui.'))])]

# ---- montage
VX=os.environ.get('VOIX') or ICI+'/../voix'; TV=json.load(open(VX+'/timings.json')) if os.path.exists(VX+'/voiceover.wav') else []; AVEC=bool(TV)
if not TV: TV=[{'scene':s,'duree':len(x)/voix.DEBIT,'phrases':voix.phrases(x,len(x)/voix.DEBIT)} for s,x,_ in voix.scenes(open(VX+'/script.md').read())]
assert [s['scene'] for s in TV]==[s for s,_,_ in RECIT],'scenes de la voix et du film differentes'
for s,(nom,_,V) in zip(TV,RECIT): assert len(s['phrases'])==len(V),f"{nom} : {len(V)} vues pour {len(s['phrases'])} phrases"
PLANCHE=os.environ.get('PLANCHE')   # PLANCHE=dossier : une image par phrase, a 85 %, sans film
DEB=[0]
for s in TV: DEB.append(DEB[-1]+s['duree'])
def monter(k):
    """Une scene : ses images, ou son morceau de film muet. Les images sont comptees depuis le debut du film, pour ne pas deriver."""
    s,(nom,_,V),t0=TV[k],RECIT[k],DEB[k]; DB=[a for a,_ in s['phrases']]; n=round(t0*FPS); f=f'{OUT}.{k:02}.mp4'; TEMOINS=[]
    ff=None if PLANCHE else sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','2','-preset','slow','-crf','24','-pix_fmt','yuv420p','-map_metadata','-1',f],stdin=sp.PIPE)
    for j,(v,a,b) in enumerate(zip(V,DB,DB[1:]+[s['duree']])):
        du=b-a; N=max(1,round(du*12)); fond=cadre(*v[:5]) if v[0] else Image.new('RGB',(W,H),FOND)
        for i in [.85*N] if PLANCHE else range(N):   # 12 images par seconde
            im=fond.copy(); r=v[-1](i/N,du*i/N); im.paste(r,(0,0),r)
            if PLANCHE: im.save(f'{PLANCHE}/{nom}-{j+1}.png'); continue
            brut=im.tobytes(); cible=round((t0+a+du*(i+1)/N)*FPS)
            while n<cible: ff.stdin.write(brut); n+=1
        if ff: TEMOINS.append((n-1,im.resize((160,90),Image.BOX).tobytes()))   # derniere image de la phrase
    if ff: ff.stdin.close(); assert ff.wait()==0
    return k,f,TEMOINS
with Pool(min(4,os.cpu_count())) as p: F_=p.map(monter,sorted(range(len(TV)),key=lambda k:-TV[k]['duree']),chunksize=1)   # les plus longues d'abord
if PLANCHE: sys.exit()
F_.sort(); TEMOINS=dict(t for _,_,l in F_ for t in l); F_=[f for _,f,_ in F_]
REPERES=[(round(a,1),r) for a,(_,r,_) in zip(DEB,RECIT)]; PH=[(round(t0+a,2),p) for t0,s in zip(DEB,TV) for a,p in s['phrases']]; n=round(DEB[-1]*FPS)
MUET=OUT+'.muet.mp4' if AVEC else OUT; L=OUT+'.txt'; open(L,'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in F_))
sp.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',L,'-c','copy','-movflags','+faststart','-map_metadata','-1',MUET],check=True)
for f in (*F_,L): os.remove(f)
if AVEC: sp.run(['ffmpeg','-y','-loglevel','error','-i',MUET,'-i',VX+'/voiceover.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-c:a','aac','-b:a','96k','-movflags','+faststart','-map_metadata','-1',OUT],check=True); os.remove(MUET)
# le film monte montre-t-il, a la fin de chaque phrase, l'image prevue ? Sinon les scenes sont melangees ou decalees de la voix
vu=sp.run(['ffmpeg','-loglevel','error','-i',OUT,'-vf',"select='"+'+'.join(f'eq(n,{n_})' for n_ in sorted(TEMOINS))+"',scale=160:90:flags=area",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,check=True).stdout
assert len(vu)==len(TEMOINS)*43200,'images manquantes'
ecart=lambda i,n_: sum(abs(a-b) for a,b in zip(vu[i*43200:(i+1)*43200:11],TEMOINS[n_][::11]))/3928
for i,n_ in enumerate(sorted(TEMOINS)): assert ecart(i,n_)<=min(ecart(i,m) for m in TEMOINS)+.5,f'image inattendue a {n_/FPS:.1f} s'   # la plus proche doit etre la bonne
print(len(TEMOINS),'phrases : image et voix calees'); json.dump({'duree':round(n/FPS,1),'reperes':REPERES,'phrases':PH},open(os.path.splitext(OUT)[0]+'.json','w'),ensure_ascii=False); print(n/FPS,REPERES)
