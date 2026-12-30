#!/usr/bin/env python3
"""Compare les fichiers de fabrication regeneres (dossier de travail) a ceux du dernier commit, sans tenir compte des dates ni du nom de version de KiCad.
Controle aussi les avertissements connus de l'ERC et du DRC. Lancer apres export_fab.sh."""
import io,json,os,re,subprocess as sp,sys,tempfile,zipfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E=[]; N='garage-gateway'
avant=lambda f: sp.run(['git','show',f'HEAD:./{f}'],capture_output=True,check=True).stdout
dates=re.compile(rb'^(?=.*(CreationDate|GenerationSoftware|Created by|DRILL file)).*$',re.M)   # date et nom de version de KiCad
for f in [f'fab/{d}/{N}-{t}-{n}.csv' for d,n in (('jlcpcb','JLCPCB'),('seeed','Seeed')) for t in ('BOM','CPL')]+['fab/BOM.csv']:
    if open(f,'rb').read()!=avant(f): E.append(f'{f} differe du depot')
for f in (f'fab/jlcpcb/{N}-gerbers.zip',f'fab/jlcpcb/{N}-gerbers-assemblage.zip'):
    a,b=zipfile.ZipFile(io.BytesIO(avant(f))),zipfile.ZipFile(f)
    if set(a.namelist())!=set(b.namelist()): E.append(f'{f} : liste de fichiers differente'); continue
    E+=[f'{f} : {n} differe du depot' for n in a.namelist() if dates.sub(b'',a.read(n))!=dates.sub(b'',b.read(n))]
os.environ.setdefault('KICAD9_SYMBOL_DIR','/usr/share/kicad/symbols'); os.environ.setdefault('KICAD9_FOOTPRINT_DIR','/usr/share/kicad/footprints')
with tempfile.TemporaryDirectory() as t:
    def types(*a):
        sp.run(['kicad-cli',*a,'--severity-all','--format','json','-o',t+'/r.json'],check=True,stdout=sp.DEVNULL); r=json.load(open(t+'/r.json'))
        v=[x for s in r.get('sheets',[]) for x in s['violations']]+sum((r.get(k,[]) for k in ('violations','unconnected_items','schematic_parity')),[])
        return sorted(x['type'] for x in v)
    for nom,vu,connu in (('ERC',types('sch','erc',N+'.kicad_sch'),['lib_symbol_mismatch']),
                         ('DRC',types('pcb','drc',N+'.kicad_pcb','--schematic-parity'),['silk_edge_clearance']*2)):
        print(nom,vu)
        if vu!=connu: E.append(f'{nom} : {vu} au lieu de {connu}')
print('\n'.join(E) or 'fabrication : identique au depot'); sys.exit(bool(E))
