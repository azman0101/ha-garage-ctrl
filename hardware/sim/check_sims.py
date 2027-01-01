#!/usr/bin/env python3
"""Lance les quatre modeles ngspice et compare les mesures aux valeurs de la doc D. Une mesure absente est un echec."""
import os,re,subprocess as sp,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); bad=False
# modele : {mesure: (minimum, maximum)}
M={'rf_match':{'h2':(26.5,27.5),'h3':(75.5,77),'fpk':(530e6,538e6)},
   'ldo_transient':{'vmin_tx':(3.0,3.4),'vmin_rf':(3.0,3.4),'vrf':(2.9,3.4),'vook':(3.0,3.4)},
   'rf_match_load':{r'v\(pa\)\[0\]':(30,32.5)},   # partie reelle, ohms
   'vbat_sense':{'vadc_60ms':(2.08,2.105),'ioff':(-1e-9,1e-9)}}
for f,L in M.items():
    s=sp.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True).stdout   # code de sortie non fiable en mode batch
    for n,(a,b) in L.items():
        m=re.search(rf'^{n}\s*=\s*([-0-9.eE+]+)',s,re.M); v=float(m[1]) if m else None; ok=v is not None and a<=v<=b; bad|=not ok
        print('ok   ' if ok else 'ECHEC',f,n,v)
sys.exit(bad)
