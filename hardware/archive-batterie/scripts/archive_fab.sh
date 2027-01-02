#!/usr/bin/env bash
# Archive de fabrication complete : export_fab.sh, controles, puis fab/garage-gateway-fabrication.zip
set -euo pipefail
cd "$(dirname "$0")/.."
A=fab/garage-gateway-fabrication.zip
rm -f "$A"   # en cas d'echec, pas d'ancienne archive qui passerait pour la nouvelle
LOG=$(mktemp); trap 'rm -f "$LOG"' EXIT
./scripts/export_fab.sh >"$LOG" 2>&1 || { cat "$LOG"; echo "ECHEC de l'export : aucune archive creee (voir fab/erc.rpt et fab/drc.rpt)" >&2; exit 1; }
python3 - "$A" <<'PY'
import csv,hashlib,io,re,subprocess,sys,zipfile
N='garage-gateway'; G=f'fab/jlcpcb/{N}-gerbers.zip'
GA=f'fab/jlcpcb/{N}-gerbers-assemblage.zip'
F={f'{N}-gerbers.zip':G,f'{N}-gerbers-assemblage.zip':GA,f'seeed/{N}-assembly-drawing.pdf':'docs/implantation.pdf'}
for d,n in (('seeed','Seeed'),('jlcpcb','JLCPCB')):
    for t in ('BOM','CPL'): F[f'{d}/{N}-{t}-{n}.csv']=f'fab/{d}/{N}-{t}-{n}.csv'
def ok(c,m):
    if not c: sys.exit('ECHEC : '+m)
calques={f'{N}-{x}' for x in ('F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','F_Paste.gtp','F_Silkscreen.gto','B_Silkscreen.gbo','Edge_Cuts.gm1','PTH.drl','NPTH.drl')}
z=zipfile.ZipFile(G); ok(z.testzip() is None and set(z.namelist())==calques,'contenu du ZIP des Gerbers inattendu')
za=zipfile.ZipFile(GA); ok(za.testzip() is None and set(za.namelist())==calques and [n for n in calques if z.read(n)!=za.read(n)]==[f'{N}-F_Paste.gtp'],'les deux ZIP de Gerbers doivent differer par le seul calque de pate')
refs=[]
for d,n in (('seeed','Seeed'),('jlcpcb','JLCPCB')):
    L=lambda t: list(csv.DictReader(open(f'fab/{d}/{N}-{t}-{n}.csv')))
    b=sorted(r for l in L('BOM') for r in l['Designator'].split(',')); c=sorted(l['Designator'] for l in L('CPL'))
    ok(b==c and len(set(b))==len(b),f'BOM et CPL {n} ne listent pas les memes pieces'); refs.append(b)
ok(refs[0]==refs[1],'BOM Seeed et JLCPCB differentes')
git=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout.strip()
src=['garage-gateway.kicad_pcb','garage-gateway.kicad_sch','garage-gateway.kicad_pro','garage-gateway.kicad_dru','scripts','lib']
v=(git('rev-parse','--short','HEAD') or 'inconnue')+(' + modifications non enregistrees' if git('status','--porcelain','--',*src) else '')
D={k:open(p,'rb').read() for k,p in F.items()}
rev=re.search(r'gateway - (rev [\w.]+)"',open('garage-gateway.kicad_pcb').read())[1]   # texte du dos de la carte
m=f'''Archive de fabrication garage-gateway, {rev}
Version git : {v}
{len(refs[0])} pieces a assembler. A souder a la main : U1 et J2.

Decompresser cette archive, puis envoyer un seul ZIP de Gerbers, tel quel :
- carte nue et pochoir, montage a la main : {N}-gerbers.zip
- assemblage partiel par le fabricant : {N}-gerbers-assemblage.zip (sans pate sur U1 ni R18)
BOM et CPL : dossier seeed/ ou jlcpcb/, sans melanger les deux.

SHA-256
'''+''.join(f'{hashlib.sha256(x).hexdigest()}  {k}\n' for k,x in D.items())
with zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED) as o:
    o.writestr('LISEZMOI.txt',m)
    for k,x in D.items(): o.writestr(k,x)
ok(zipfile.ZipFile(sys.argv[1]).testzip() is None,'archive illisible')
print(m); print('Archive : hardware/archive-batterie/'+sys.argv[1])
PY
