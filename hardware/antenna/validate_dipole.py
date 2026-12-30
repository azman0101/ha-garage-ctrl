#!/usr/bin/env python3
"""Validation du solveur : dipole demi-onde en air libre (L=71 mm, ruban 1 mm)."""
import numpy as np
from fdtd_ifa import simulate
f,Z,i=simulate([(0,24,35,25),(36,24,71,25)],(35,36,25),(-1,0,73,50),(72.9,24,73,24.2),
               tns=12,er=1.0001,tand=0,fine=72,f0=1.9e9,band=(1.4e9,2.4e9))
k=np.where(np.diff(np.sign(Z.imag))>0)[0][0]
print(i); print("resonance %.0f MHz (theorie ~0.47-0.48 c/L = %.0f-%.0f), R=%.1f ohm (theorie ~70)"%(f[k]/1e6,.47*3e5/71,.48*3e5/71,Z[k].real))
