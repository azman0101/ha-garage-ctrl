#!/usr/bin/env python3
"""Courbes du film : relance les circuits ngspice de hardware/usb/sim/alimentation.py, dont les textes sont lus dans le fichier. Usage : courbes.py sortie.json"""
import ast,json,os,re,subprocess as sp,sys,tempfile
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../hardware/usb/sim/alimentation.py')
V={n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(open(SRC).read()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in('RAIL','CHAUD','REPOS')}
def courbe(txt,noeud,fin,n=900):
    with tempfile.TemporaryDirectory() as d:
        txt,k=re.subn(r'\nmeas .*(?=\nquit)',f'\nwrdata s.data v({noeud})',txt,flags=re.S); assert k==1,'mesures introuvables'
        open(d+'/c.cir','w').write(txt); r=sp.run(['ngspice','-b',d+'/c.cir'],capture_output=True,text=True,cwd=d); assert os.path.exists(d+'/s.data'),r.stdout[-900:]+r.stderr[-600:]; P=[tuple(map(float,l.split()[:2])) for l in open(d+'/s.data')]
    P=[p for p in P if p[0]<=fin]; pas=max(1,len(P)//n); return [(t,min(v for _,v in P[i:i+pas]) if noeud=='vm' else max(v for _,v in P[i:i+pas])) for i,(t,_) in enumerate(P) if i%pas==0]
C={'rail':courbe(V['RAIL'].format(rs=1.0,repos=V['REPOS'],pas=382+15-V['REPOS']),'vm',19e-3),   # pire cas : 397 mA
   'chaud':courbe(V['CHAUD'].format(tvs='D3 0 v5 tvs'),'v5',40e-6)}
# memes resultats que le README de la carte
bas,haut=min(v for t,v in C['rail'] if t>5e-3),max(v for _,v in C['chaud']); assert abs(bas-3.24)<.01 and abs(haut-7.1)<.1,(bas,haut)
json.dump(C,open(sys.argv[1],'w')); print(f'rail au plus bas : {bas:.3f} V ; branchement : {haut:.2f} V')
