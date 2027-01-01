#!/usr/bin/env python3
"""Lance les quatre modeles ngspice et compare les mesures aux valeurs de la doc D. Une mesure absente est un echec."""
import os,re,subprocess as sp,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); bad=False
# modele : {mesure: (minimum, maximum)}
M={'rf_match':{'h2':(26.5,27.5),'h3':(75.5,77),'fpk':(530e6,538e6)},
   'ldo_transient':{'vmin_tx':(3.0,3.4),'vmin_rf':(3.0,3.4),'vook':(3.0,3.4)},
   'rf_match_load':{r'v\(pa\)\[0\]':(30,32.5)},   # partie reelle, ohms
   'vbat_sense':{'vadc_60ms':(2.08,2.105),'ioff':(-1e-9,1e-9)}}
for f,L in M.items():
    s=sp.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True).stdout   # code de sortie non fiable en mode batch
    for n,(a,b) in L.items():
        m=re.search(rf'^{n}\s*=\s*([-0-9.eE+]+)',s,re.M); v=float(m[1]) if m else None; ok=v is not None and a<=v<=b; bad|=not ok
        print('ok   ' if ok else 'ECHEC',f,n,v)
# Les modeles recopient les valeurs du circuit : elles doivent rester celles de circuit.py
sys.path.insert(0,'../scripts'); import circuit,pi_antenne
V={c['ref']:c['val'] for c in circuit.P}; num=lambda x: float(x[:-1])*{'p':1e-12,'n':1e-9}[x[-1]]
def compare(ou,r,v):
    global bad
    ok=abs(v/num(V[r][:-1])-1)<1e-6; bad|=not ok
    if not ok: print('ECHEC',ou,r,v,'au lieu de',V[r])
for f in ('rf_match','rf_match_load'):
    L=re.findall(r'^([CL]\d+) \S+ \S+ ([\d.]+[pn])$',open(f+'.cir').read(),re.M); bad|=not L
    for r,v in L: compare(f,r,num(v))
for r in ('C15','L3','C16'): compare('pi_antenne',r,getattr(pi_antenne,r))
sys.exit(bad)
