#!/usr/bin/env python3
"""Convertit les rendus Blender en WebP, avec la mention « Image de synthese » incrustee. Usage : images.py dossier_rendus"""
import glob,os,sys
from PIL import Image,ImageDraw,ImageFont
M=os.path.dirname(os.path.abspath(__file__))+'/../media'; F=ImageFont.truetype(M+'/lexend.woff2',24); F.set_variation_by_axes([600])
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    a=Image.open(f).convert('RGB'); d=ImageDraw.Draw(a); t='Image de synthèse'; w=d.textlength(t,F); y=a.height-(50 if a.height!=800 else 40)
    x=16   # finale.webp : mention posee par la page, l'image y est recadree
    if not f.endswith('finale.png'): d.rounded_rectangle((x,y,x+w+24,y+36),6,fill=(14,36,27)); d.text((x+12,y+18),t,(255,255,255),F,'lm')
    a.save(f'{M}/{os.path.basename(f)[:-4]}.webp',quality=80,method=6)
