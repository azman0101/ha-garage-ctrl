"""Geometrie de l'antenne IFA meandre (mm). x = GX - u ; u = distance au bord du plan de masse."""
GX=38; BOARD=(0,0,100,50)
FINAL=dict(rows=7,pitch=5,u1=5,ys=1,yf=10,y0=1,y1=49,last=48)   # brin final volontairement long : on ajuste en coupant
def geom(rows=6,pitch=4,u1=8,last=46,ys=2,yf=8,y0=2,y1=48,short=True):
    X=lambda u:GX-u
    r=[]
    if short: r.append((X(u1+1),ys,X(0),ys+1))      # patte de court-circuit
    r.append((X(u1+1),yf,X(1),yf+1))                # patte d'alimentation
    L=0
    for n in range(rows):
        u=u1+n*pitch; lo,hi=y0,y1
        if n==0 : lo=ys if short else yf
        if n==rows-1:
            if n%2==0: hi=lo+last
            else: lo=hi-last
        r.append((X(u+1),lo,X(u),hi)); L+=hi-lo
        if n<rows-1:
            yy=y1-1 if n%2==0 else y0
            r.append((X(u+pitch+1),yy,X(u),yy+1)); L+=pitch
    return r,(GX,GX-1,yf+.0),L
