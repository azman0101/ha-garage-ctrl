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

def outline(rects):
    """Contour unique de l'union de rectangles (x0,y0,x1,y1) sans trou.
    Un seul polygone : avec des rectangles separes, le DRC de KiCad signale au hasard des UUID
    un court-circuit entre l'antenne et sa mise a la masse, qui est voulue."""
    xs=sorted({v for r in rects for v in (r[0],r[2])}); ys=sorted({v for r in rects for v in (r[1],r[3])})
    def inside(i,j):
        return 0<=i<len(xs)-1 and 0<=j<len(ys)-1 and any(r[0]<=xs[i] and xs[i+1]<=r[2] and r[1]<=ys[j] and ys[j+1]<=r[3] for r in rects)
    edges={}   # aretes de bord, interieur toujours du meme cote
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            if not inside(i,j): continue
            for di,dj,a,b in ((0,-1,(i,j),(i+1,j)),(1,0,(i+1,j),(i+1,j+1)),(0,1,(i+1,j+1),(i,j+1)),(-1,0,(i,j+1),(i,j))):
                if not inside(i+di,j+dj):
                    assert a not in edges,'rectangles joints par un coin'
                    edges[a]=b
    p=[next(iter(edges))]
    while (q:=edges.pop(p[-1]))!=p[0]: p.append(q)
    assert not edges,'trou ou morceaux separes'
    n=len(p); corner=lambda k: (p[k][0]==p[k-1][0])!=(p[k][0]==p[(k+1)%n][0])
    return [(xs[p[k][0]],ys[p[k][1]]) for k in range(n) if corner(k)]
