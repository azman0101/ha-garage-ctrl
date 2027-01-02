#!/usr/bin/env python3
"""Fichiers de fabrication : fab/jlcpcb/ (Gerbers, BOM, CPL), fab/seeed/ (BOM, CPL), plan d'assemblage, puis l'archive fab/garage-gateway-usb-fabrication.zip.
S'arrete si la carte ou l'ERC a un defaut. --verifier : compare en plus au dernier commit, sans les dates."""
import csv,hashlib,os,re,subprocess as sp,sys,tempfile,zipfile,io
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N='garage-gateway-usb'; A=f'fab/{N}-fabrication.zip'; G=f'fab/jlcpcb/{N}-gerbers.zip'
if os.path.exists(A): os.remove(A)   # en cas d'echec, pas d'ancienne archive qui passerait pour la nouvelle
def run(*a): print('+',' '.join(a[:4]),flush=True); sp.run(a,check=True,stdout=sp.DEVNULL if a[0]=='kicad-cli' else None)
def ok(c,t):
    if not c: sys.exit('ECHEC : '+t)
run(sys.executable,'scripts/check_carte.py'); CSV=[f'fab/{d}/{N}-{t}-{n}.csv' for d,n in (('jlcpcb','JLCPCB'),('seeed','Seeed')) for t in ('BOM','CPL')]
with tempfile.TemporaryDirectory() as T:
    run('kicad-cli','sch','erc',N+'.kicad_sch','--severity-all','--exit-code-violations','-o',T+'/erc.rpt')
    run('kicad-cli','pcb','export','gerbers',N+'.kicad_pcb','-o',T+'/','--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts','--subtract-soldermask','--no-x2')
    run('kicad-cli','pcb','export','drill',N+'.kicad_pcb','-o',T+'/','--format','excellon','--excellon-units','mm','--excellon-zeros-format','decimal','--excellon-separate-th')
    os.makedirs('fab/jlcpcb',exist_ok=True); L=sorted(f for f in os.listdir(T) if re.search(r'\.(g\w\w|drl)$',f))
    ok({f[len(N)+1:] for f in L}=={'F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','F_Paste.gtp','F_Silkscreen.gto','B_Silkscreen.gbo','Edge_Cuts.gm1','PTH.drl','NPTH.drl'},f'calques inattendus {L}')
    with zipfile.ZipFile(G,'w',zipfile.ZIP_DEFLATED) as z: [z.write(f'{T}/{f}',f) for f in L]
run(sys.executable,'../archive-batterie/scripts/gen_assemblage.py','scripts')
run('kicad-cli','pcb','export','pdf',N+'.kicad_pcb','-o','docs/implantation.pdf','--layers','F.Fab,F.Mask,F.Silkscreen,Edge.Cuts','--mode-single','--black-and-white')
lit=lambda f:list(csv.DictReader(open(f))); R=[sorted(r for l in lit(f) for r in l['Designator'].split(',')) for f in CSV]
ok(all(r==R[0] and len(set(r))==len(r) for r in R),'les BOM et CPL ne listent pas les memes pieces')
if '--verifier' in sys.argv:
    avant=lambda f: sp.run(['git','show',f'HEAD:./{f}'],capture_output=True,check=True).stdout
    nu=lambda x: re.sub(rb'(?m)^.*(CreationDate|GenerationSoftware|Created by|DRILL file).*$',b'',x)
    e=[f for f in CSV if avant(f)!=open(f,'rb').read()]; a,z=zipfile.ZipFile(io.BytesIO(avant(G))),zipfile.ZipFile(G)
    e+=[n for n in sorted({*a.namelist(),*z.namelist()}) if n not in a.namelist() or n not in z.namelist() or nu(a.read(n))!=nu(z.read(n))]
    ok(not e,'fichiers de fabrication differents du depot : '+', '.join(e)); print('identique au depot')
git=lambda *a: sp.run(['git',*a],capture_output=True,text=True).stdout.strip()
D={os.path.basename(G):G,**{f.split('/',1)[1]:f for f in CSV},f'{N}-assembly-drawing.pdf':'docs/implantation.pdf'}; D={k:open(f,'rb').read() for k,f in D.items()}
m=f'''Archive de fabrication {N}, Rev D
NE PAS COMMANDER avant qu'un kit ESP32-C6 ait reussi Thread et l'ouverture des deux portes.
Version git : {git('rev-parse','--short','HEAD') or 'inconnue'}{' + modifications non enregistrees' if git('status','--porcelain','--','.','../archive-batterie/scripts') else ''}

{len(R[0])} pieces, toutes posees par le fabricant. J3, J4 et R18 restent vides.
Decompresser cette archive, puis envoyer les Gerbers, et la BOM et le CPL du dossier jlcpcb/ ou seeed/, sans melanger les deux.

SHA-256
'''+''.join(f'{hashlib.sha256(x).hexdigest()}  {k}\n' for k,x in D.items())
with zipfile.ZipFile(A,'w',zipfile.ZIP_DEFLATED) as o: o.writestr('LISEZMOI.txt',m); [o.writestr(k,x) for k,x in D.items()]
print(m+f'Archive : hardware/usb/{A}')
