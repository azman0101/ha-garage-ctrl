#!/usr/bin/env python3
"""Adaptation vue cote antenne de R17 : filtre en Pi (C15, L3, C16) charge par l'antenne imprimee.
Impedances d'antenne : simulation FDTD du document C, pas des mesures. Q et valeurs de reglage : ordre de grandeur."""
import math,cmath
F=433.92e6; W=2*math.pi*F; Z0=50
ANT={48:9.5+7j,44:20+1j,40:36.5+0.5j}   # dernier brin (mm) : Z antenne seule, a ANT_FEED
C15,L3,C16=5.6e-12,15e-9,5.6e-12; Q=50
par=lambda a,b: a*b/(a+b) if b!=0 else 0
cap=lambda c: 1/(1j*W*c) if c else 1e18
def zin(z,c15=C15,l=L3,c16=C16): return par(par(z,cap(c16))+1j*W*l+W*l/Q,cap(c15))
def gamma(z): return abs((z-Z0)/(z+Z0))
def bilan(z): g=gamma(z); return 20*math.log10(max(g,1e-6)), -10*math.log10(1-g*g)
if __name__=='__main__':
    print('brin   antenne seule (ANT_FEED)          avec Pi (cote antenne de R17)     Pi le mieux adapte (C16, L3, C15)')
    E=[0,1e-12,1.8e-12,2.7e-12,3.9e-12,5.6e-12,6.8e-12,8.2e-12,10e-12,12e-12,15e-12]; LL=[0,6.8e-9,10e-9,15e-9,18e-9,22e-9,27e-9]
    for mm,z in ANT.items():
        zi=zin(z); a,b=bilan(z),bilan(zi)
        m=min((gamma(zin(z,c1,l,c2)),l,c2,c1) for c1 in E for c2 in E for l in LL); r=20*math.log10(max(m[0],1e-6))
        print(f'{mm} mm  {z.real:5.1f}{z.imag:+5.1f}j S11 {a[0]:6.1f} dB perte {a[1]:.1f}   {zi.real:5.1f}{zi.imag:+6.1f}j S11 {b[0]:6.1f} dB perte {b[1]:.1f}   {m[2]*1e12:.1f} pF, {m[1]*1e9:.1f} nH, {m[3]*1e12:.1f} pF : {r:.0f} dB')
    zi=zin(50); print('charge 50 ohms :',f'{zi.real:.1f}{zi.imag:+.1f}j S11 {bilan(zi)[0]:.1f} dB')
