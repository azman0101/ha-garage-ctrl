"""Petit autorouteur 2 couches (Dijkstra sur grille 0,05 mm) pour les nets non RF."""
import numpy as np, heapq
from numba import njit
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image, ImageDraw
S=0.05
class Grid:
    def __init__(s,w,h): s.nx,s.ny=int(w/S)+1,int(h/S)+1; s.items=[]   # (layer 0/1/-1, net, poly mm, hard)
    def raster(s,polys):
        im=Image.new('1',(s.nx*2,s.ny*2)); d=ImageDraw.Draw(im)
        for p in polys: d.polygon([(x/S*2,y/S*2) for x,y in p],fill=1,outline=1)
        a=np.array(im); return (a[::2,::2]|a[1::2,::2]|a[::2,1::2]|a[1::2,1::2])
    def dist(s,layer,net):
        """distance (mm) au cuivre des autres nets sur la couche"""
        m=s.raster([p for l,n,p,h in s.items if (l in(layer,-1)) and (n!=net or h)])
        return edt(~m)*S if m.any() else np.full((s.ny,s.nx),99.)
@njit(cache=True)
def dijkstra(ok0,ok1,okv,src,dst,cv,cb):
    ny,nx=ok0.shape; INF=1e18
    D=np.full((2,ny,nx),INF); P=np.full((2,ny,nx),-1,np.int64)
    h=[(0.0,0)]; h.pop()
    for l in range(2):
        for j in range(ny):
            for i in range(nx):
                if src[l,j,i]: D[l,j,i]=0; heapq.heappush(h,(0.0,(l*ny+j)*nx+i))
    while h:
        d,k=heapq.heappop(h); i=k%nx; r=k//nx; l=r//ny; j=r%ny
        if d>D[l,j,i]: continue
        if dst[l,j,i]:
            out=[k]
            while P[l,j,i]>=0:
                k=P[l,j,i]; out.append(k); i=k%nx; r=k//nx; l=r//ny; j=r%ny
            return out
        ok=ok0 if l==0 else ok1; w=1.0 if l==0 else cb
        for dj in range(-1,2):
            for di in range(-1,2):
                if di==0 and dj==0: continue
                a,b=j+dj,i+di
                if a<0 or b<0 or a>=ny or b>=nx or not ok[a,b]: continue
                n=d+(1.0 if di==0 or dj==0 else 1.4142)*w
                if n<D[l,a,b]: D[l,a,b]=n; P[l,a,b]=k; heapq.heappush(h,(n,(l*ny+a)*nx+b))
        if okv[j,i]:
            m=1-l; n=d+cv
            if n<D[m,j,i]: D[m,j,i]=n; P[m,j,i]=k; heapq.heappush(h,(n,(m*ny+j)*nx+i))
    return [np.int64(-1)]
def simplify(pts):
    o=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        if (b[0]-a[0],b[1]-a[1],b[2]-a[2])!=(c[0]-b[0],c[1]-b[1],c[2]-b[2]): o.append(b)
    return o+[pts[-1]]
def route(g,net,src,dst,w,clr,via_d=0.6,cv=25,cb=1.6,keep=None,edge=0.5,fine_y=None,nov=None,fin=None):
    """src,dst : masques (2,ny,nx). retourne la liste de (l,x,y)"""
    d0,d1=g.dist(0,net),g.dist(1,net); r=np.full(d0.shape,w/2+clr+0.075)
    if fine_y: r[int(fine_y/S):]-=0.045   # pas fin du connecteur USB : marge de grille reduite
    if fin: r[int(fin[0]/S):int(fin[1]/S)]-=0.045   # idem, entre deux ordonnees
    ok0,ok1=d0>=r,d1>=r; rv=via_d/2+clr+0.075; okv=(d0>=rv)&(d1>=rv)
    H,W=ok0.shape; e=int((edge+w/2)/S)
    for m in(ok0,ok1,okv): m[:e]=0;m[-e:]=0;m[:,:e]=0;m[:,-e:]=0
    if keep is not None: k0,k1=keep if keep.ndim==3 else (keep,keep); ok0&=~k0; ok1&=~k1; okv&=~(k0|k1)   # un masque par face, ou un seul pour les deux
    if nov is not None: okv&=~nov
    # sortie de pastille : autorise dans la pastille elle-meme si le centre respecte clr
    src=src.copy(); dst=dst.copy()
    src[0]&=ok0;src[1]&=ok1;dst[0]&=ok0;dst[1]&=ok1
    if not src.any() or not dst.any(): return None
    out=dijkstra(ok0,ok1,okv,src,dst,cv,cb)
    if out[0]<0: return None
    ny,nx=H,W
    return simplify([(int(k//nx//ny),int(k%nx),int(k//nx%ny)) for k in out])
