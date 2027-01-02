#!/usr/bin/env python3
"""docs/placement.png : vue de dessus annotee. KiCad n'a pas de modele 3D pour la prise, le quartz et le module : ils sont dessines ici."""
import os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
import pcbnew as p
HW=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PCB=HW+'/garage-gateway-usb.kicad_pcb'
t=tempfile.mktemp('.png'); subprocess.run(['kicad-cli','pcb','render',PCB,'-o',t,'--side','top','-w','2400','--height','1300','--zoom','1.6','--quality','basic'],check=True,stdout=subprocess.DEVNULL)
r_=Image.open(t).convert('RGBA'); src=Image.new('RGB',r_.size,'white'); src.paste(r_,mask=r_.getchannel('A')); b=p.LoadBoard(PCB)
# echelle lue dans le rendu : hors de la carte, le fond est transparent
nb=r_.getchannel('A').point(lambda v:255*(v>250)).getbbox(); k=(nb[2]-nb[0])/100; M=230
assert abs((nb[3]-nb[1])/k-50)<.3,'echelle du rendu'
im=Image.new('RGB',(src.width,nb[3]-nb[1]+2*M),'white'); im.paste(src.crop((0,nb[1],src.width,nb[3])),(0,M))
d=ImageDraw.Draw(im,'RGBA'); X=lambda x:nb[0]+x*k; Y=lambda y:M+y*k
F=lambda n,g=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if g else '')+'.ttf',n)
def corps(r,w,h,txt,dx=0,dy=0,c=(188,194,200,235)):
    q=b.FindFootprintByReference(r).GetPosition(); x,y=p.ToMM(q.x)+dx,p.ToMM(q.y)+dy
    d.rounded_rectangle((X(x-w/2),Y(y-h/2),X(x+w/2),Y(y+h/2)),8,fill=c,outline=(40,40,40,255),width=3); d.text((X(x),Y(y)),txt,fill='black',font=F(24),anchor='mm',align='center')
corps('U1',19.5,18,'U1\nESP32-C6',-3); corps('U1',6,18,'antenne\nThread',9.75,c=(225,205,150,235)); corps('J1',8.9,7.35,'prise USB-C'); corps('Y1',4.1,7,'Y1')
def note(txt,x,haut,cible,c):
    """Etiquette hors de la carte, reliee a sa piece."""
    y=95 if haut else im.height-95; f=F(27); w=d.textbbox((0,0),txt,font=f,anchor='mm',align='center')
    cx=X(x); d.line((cx,y,X(cible[0]),Y(cible[1])),fill=c,width=5); d.ellipse((X(cible[0])-9,Y(cible[1])-9,X(cible[0])+9,Y(cible[1])+9),fill=c)
    d.rounded_rectangle((cx+w[0]-14,y+w[1]-10,cx+w[2]+14,y+w[3]+10),12,fill=c); d.text((cx,y),txt,fill='white',font=f,anchor='mm',align='center')
V,R,O=(11,86,58,255),(150,30,30,255),(125,75,10,255)
note('Antenne 433 MHz imprimée\n(ordre aux portes)',17,True,(17.5,6),V); note('Émetteur 433 MHz\nmême dessin que la B.1',52,True,(64,9),V); note('Câble USB\npar ce bord',80,True,(80.2,1),R)
note('Secours : port série',54,False,(55,45),O); note('BOOT\ncommande une porte',73,False,(75.6,47.5),R); note('RESET',91,False,(88.2,47.5),O); note('Régulateur 3,3 V',33,False,(60,33),O)
d.text((im.width-12,M-14),'100 × 50 mm',fill=(60,60,60,255),font=F(24,False),anchor='rs')
im.save(HW+'/docs/placement.png',optimize=True)
