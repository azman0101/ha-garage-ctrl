#!/usr/bin/env python3
"""Geometrie IFA meandre + balayage. Repere : u = distance au bord de masse, y = largeur carte."""
import sys, numpy as np
from fdtd_ifa import simulate
from geometry import geom,GX,BOARD,FINAL
def run(tns=70,tand=0.02,er=4.4,**k):
    r,fd,L=geom(**k)
    f,Z,i=simulate(r,(fd[0],fd[1],fd[2]),BOARD,(GX,0.6,93.4,49.4),tns=tns,fine=GX+3,tand=tand,er=er)
    return f,Z,i,L
def report(k,f,Z,i,L):
    G=abs((Z-50)/(Z+50)); m=(f>350e6)&(f<600e6)
    s=Z.imag; c=[round(f[j]/1e6) for j in np.where(np.diff(np.sign(s))!=0)[0] if m[j]]
    z=Z[abs(f-433.92e6).argmin()]; b=np.where(m)[0][G[m].argmin()]
    print(k,'L=%d mm'%L,'Z(433.92)=%.1f%+.1fj'%(z.real,z.imag),'X=0 @',c[:4],'min|S11| %.2f @ %.0f'%(G[b],f[b]/1e6),'resid %.1e'%i['resid'],flush=True)
if __name__=='__main__':
    for k in [eval('dict(%s)'%a) for a in sys.argv[1:]] or [FINAL]: report(k,*run(**k))
