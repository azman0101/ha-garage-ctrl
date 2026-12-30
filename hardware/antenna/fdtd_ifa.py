#!/usr/bin/env python3
"""FDTD 3D (Yee, maillage non uniforme, CPML simplifie -> couches a pertes adaptees)
de l'antenne meandre 433,92 MHz imprimee sur FR4 1,6 mm.

usage: fdtd_ifa.py --rows N --last L [--tns 60]
Sort l'impedance d'entree Z(f) au point d'alimentation et l'efficacite de rayonnement
(P port / P dissipee dans FR4 estimee par difference n'est PAS calculee ici).
Le conducteur est un PEC d'epaisseur nulle : pertes cuivre non modelisees.
"""
import argparse, json, sys
import numpy as np
from numba import njit, prange
C0=299792458.; E0=8.8541878128e-12; M0=4e-7*np.pi

def graded(core, dmax, pad, npml, ratio=1.35):
    """prolonge une liste de noeuds (mm) par une progression geometrique + PML"""
    lo=[core[0]]; d=core[1]-core[0]
    while core[0]-lo[-1] < pad: d=min(d*ratio,dmax); lo.append(lo[-1]-d)
    for _ in range(npml): lo.append(lo[-1]-dmax)
    hi=[core[-1]]; d=core[-1]-core[-2]
    while hi[-1]-core[-1] < pad: d=min(d*ratio,dmax); hi.append(hi[-1]+d)
    for _ in range(npml): hi.append(hi[-1]+dmax)
    return np.array(lo[:0:-1]+list(core)+hi[1:])

@njit(parallel=True, fastmath=True, cache=True)
def step_h(Ex,Ey,Ez,Hx,Hy,Hz,dax,dbx,ix,iy,iz):
    nx,ny,nz=Ex.shape[0]-1,Ex.shape[1]-1,Ex.shape[2]-1
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a=dax[i,j,k]; b=dbx[i,j,k]
                Hx[i,j,k]=a*Hx[i,j,k]-b*((Ez[i,j+1,k]-Ez[i,j,k])*iy[j]-(Ey[i,j,k+1]-Ey[i,j,k])*iz[k])
                Hy[i,j,k]=a*Hy[i,j,k]-b*((Ex[i,j,k+1]-Ex[i,j,k])*iz[k]-(Ez[i+1,j,k]-Ez[i,j,k])*ix[i])
                Hz[i,j,k]=a*Hz[i,j,k]-b*((Ey[i+1,j,k]-Ey[i,j,k])*ix[i]-(Ex[i,j+1,k]-Ex[i,j,k])*iy[j])
@njit(parallel=True, fastmath=True, cache=True)
def step_e(Ex,Ey,Ez,Hx,Hy,Hz,cax,cbx,cay,cby,caz,cbz,jx,jy,jz):
    nx,ny,nz=Ex.shape[0]-1,Ex.shape[1]-1,Ex.shape[2]-1
    for i in prange(1,nx):
        for j in range(1,ny):
            for k in range(1,nz):
                Ex[i,j,k]=cax[i,j,k]*Ex[i,j,k]+cbx[i,j,k]*((Hz[i,j,k]-Hz[i,j-1,k])*jy[j]-(Hy[i,j,k]-Hy[i,j,k-1])*jz[k])
                Ey[i,j,k]=cay[i,j,k]*Ey[i,j,k]+cby[i,j,k]*((Hx[i,j,k]-Hx[i,j,k-1])*jz[k]-(Hz[i,j,k]-Hz[i-1,j,k])*jx[i])
                Ez[i,j,k]=caz[i,j,k]*Ez[i,j,k]+cbz[i,j,k]*((Hy[i,j,k]-Hy[i-1,j,k])*jx[i]-(Hx[i,j,k]-Hx[i,j-1,k])*jy[j])

def simulate(rects, feed, board, gnd, tns=60, h=1.0, er=4.4, tand=0.02, f0=433.92e6, hs=1.6, pad=90, dmax=14, fine=36, band=(250e6,1000e6)):
    """rects: conducteurs F.Cu [(x0,y0,x1,y1)] ; gnd: rect plan de masse (2 couches)
    feed: (x, y0, y1) port selon y entre masse (y0) et antenne (y1), 1 maille ; mm"""
    npml=8
    ax1=board[0]+fine                     # zone antenne maillee fin en x
    core=list(np.arange(board[0]-2,ax1+h/2,h)); d=h
    while core[-1]<board[2]-3: d=min(d*1.3,5); core.append(core[-1]+d)
    core[-1]=board[2]
    x=graded(np.array(core),dmax,pad,npml)
    y=graded(np.arange(board[1]-2,board[3]+2+h/2,h),dmax,pad,npml)
    z=graded(np.array([-hs,-hs/2,0.0]),dmax,pad,npml,1.6)
    x*=1e-3;y*=1e-3;z*=1e-3
    nx,ny,nz=len(x),len(y),len(z)
    dx,dy,dz=np.diff(x),np.diff(y),np.diff(z)
    dt=0.98/(C0*np.sqrt(1/dx.min()**2+1/dy.min()**2+1/dz.min()**2))
    ext=lambda d: np.append(d,d[-1])
    ddx,ddy,ddz=ext(dx),ext(dy),ext(dz)
    dual=lambda d: np.concatenate([[d[0]],(d[1:]+d[:-1])/2])
    ix,iy,iz=[(1/d).astype(np.float32) for d in(ddx,ddy,ddz)]
    jx,jy,jz=[(1/dual(d)).astype(np.float32) for d in(ddx,ddy,ddz)]
    # absorbeur : sigma/eps = sigma*/mu (couche adaptee en incidence normale)
    def prof(c):
        n=len(c); s=np.zeros(n); D=npml
        smax=3*3*C0*np.log(1e4)/(2*(abs(c[D]-c[0])))/3
        for i in range(D):
            r=((D-i)/D)**3*smax; s[i]=r; s[n-1-i]=r
        return s
    S=(prof(x)[:,None,None]+prof(y)[None,:,None]+prof(z)[None,None,:])
    shape=(nx,ny,nz)
    zc=(z[:-1]+z[1:])/2; w=2*np.pi*f0
    # eps par arete, moyenne sur mailles voisines (FR4 dans le contour carte)
    ec=np.ones(shape)
    xc,yc=(x+np.append(x[1:],x[-1]))/2,(y+np.append(y[1:],y[-1]))/2
    m=((xc>board[0]*1e-3)&(xc<board[2]*1e-3))[:,None,None]&((yc>board[1]*1e-3)&(yc<board[3]*1e-3))[None,:,None]&(np.append(zc,1)<0)[None,None,:]&(np.append(zc,1)>-hs*1e-3)[None,None,:]
    ec[m]=er
    def avg(a,axs):
        for ax in axs:
            b=np.roll(a,1,ax); a=(a+b)/2
        return a
    out=[]
    for axs in((1,2),(0,2),(0,1)):
        e=avg(ec,axs); sig=(e-1)/(er-1)*w*E0*er*tand
        k=(sig/(E0*e)+S)*dt/2
        ca=((1-k)/(1+k)); cb=dt/(E0*e)/(1+k)
        out+= [ca,cb]
    cax,cbx,cay,cby,caz,cbz=out
    k=S*dt/2; dax=((1-k)/(1+k)).astype(np.float32); dbx=(dt/M0/(1+k)).astype(np.float32)
    eps=1e-7
    idx=lambda c,a,b: np.where((c>=a*1e-3-eps)&(c<=b*1e-3+eps))[0]
    k0=int(np.argmin(abs(z))); kb=int(np.argmin(abs(z+hs*1e-3)))
    def pec(r,kk):
        i=idx(x,r[0],r[2]); j=idx(y,r[1],r[3])
        if len(i)>1: cax[np.ix_(i[:-1],j,[kk])]=0; cbx[np.ix_(i[:-1],j,[kk])]=0
        if len(j)>1: cay[np.ix_(i,j[:-1],[kk])]=0; cby[np.ix_(i,j[:-1],[kk])]=0
    for r in rects: pec(r,k0)
    pec(gnd,k0); pec(gnd,kb)
    # couture de vias le long du bord de masse
    i=idx(x,gnd[0],gnd[0]); j=idx(y,gnd[1],gnd[3])[::4]
    for a in (list(i)):
        caz[np.ix_([a],j,range(kb,k0))]=0; cbz[np.ix_([a],j,range(kb,k0))]=0
    # port : 50 ohm en serie avec source, selon x (de la masse vers l'antenne)
    fx0,fx1,fy=feed
    ip=int(np.argmin(abs(x-min(fx0,fx1)*1e-3))); jp=int(np.argmin(abs(y-fy*1e-3)))
    ncell=int(round(abs(fx1-fx0)/h)); assert ncell==1
    A=dual(ddy)[jp]*dual(ddz)[k0]; Lp=dx[ip]; R=50.
    e=avg(ec,(1,2))[ip,jp,k0]*E0
    kk=dt*Lp/(2*R*e*A)
    cax[ip,jp,k0]=(1-kk)/(1+kk); cbx[ip,jp,k0]=dt/e/(1+kk); src=dt/(R*A*e)/(1+kk)
    arr=[a.astype(np.float32) for a in(cax,cbx,cay,cby,caz,cbz)]
    F=[np.zeros(shape,np.float32) for _ in range(6)]
    nt=int(tns*1e-9/dt); T=1/(2*np.pi*250e6); t0=4.5*T
    V=np.zeros(nt); I=np.zeros(nt)
    for n in range(nt):
        step_h(*F,dax,dbx,ix,iy,iz)
        step_e(*F,*arr,jx,jy,jz)
        t=(n+.5)*dt
        vs=np.exp(-((t-t0)/T)**2/2)*np.sin(2*np.pi*f0*(t-t0))
        F[0][ip,jp,k0]+=src*vs
        V[n]=F[0][ip,jp,k0]*Lp; I[n]=vs
    f=np.linspace(band[0],band[1],1501)
    tt=(np.arange(nt)+1)*dt
    ft=lambda s,t: np.array([np.sum(s*np.exp(-2j*np.pi*q*t)) for q in f])
    Vf=ft(V,tt); Sf=ft(I,tt-dt/2)
    # V = tension aux bornes du port (champ total) ; source serie 50 ohm
    Vp=-Vf; Zs=R
    # conventions : I_ant = (Vs - V)/R avec signe du terme source
    Ia=(Sf-Vf)/R; Z=Vf/Ia
    resid=float(np.max(abs(V[-nt//20:]))/np.max(abs(V)))
    return f,Z,dict(cells=nx*ny*nz,nt=nt,dt=dt,resid=resid)
