#!/usr/bin/env bash
# ERC + DRC bloquants, puis dossier de fabrication dans fab/jlcpcb/ (Gerbers, BOM, CPL) et fab/seeed/ (BOM, CPL)
set -euo pipefail
cd "$(dirname "$0")/.."
export KICAD9_SYMBOL_DIR=${KICAD9_SYMBOL_DIR:-/usr/share/kicad/symbols} KICAD9_FOOTPRINT_DIR=${KICAD9_FOOTPRINT_DIR:-/usr/share/kicad/footprints}
N=garage-gateway; O=fab/jlcpcb; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$O" docs/img
kicad-cli sch erc $N.kicad_sch --severity-error --exit-code-violations -o fab/erc.rpt
kicad-cli pcb drc $N.kicad_pcb --severity-error --schematic-parity --exit-code-violations -o fab/drc.rpt
${KIPY:-/usr/bin/python3} scripts/check_dfa.py
kicad-cli pcb export gerbers $N.kicad_pcb -o "$T/" --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask --no-x2
kicad-cli pcb export drill $N.kicad_pcb -o "$T/" --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format gerberx2
rm -f "$O/$N-gerbers.zip"; (cd "$T" && python3 -m zipfile -c out.zip $(ls *.g* *.drl | grep -v drl_map | grep -v gbrjob)) ; cp "$T/out.zip" "$O/$N-gerbers.zip"
# Meme dossier, mais sans pate sur les pieces que le fabricant ne pose pas (U1, R18)
mkdir "$T/a"; PYTHONPATH=scripts ${KIPY:-/usr/bin/python3} scripts/gen_pate.py "$T/a/$N.kicad_pcb"
kicad-cli pcb export gerbers "$T/a/$N.kicad_pcb" -o "$T/a/" --layers F.Paste --subtract-soldermask --no-x2
PYTHONPATH=scripts ${KIPY:-/usr/bin/python3} scripts/gen_pate.py --verifier "$T/$N-F_Paste.gtp" "$T/a/$N-F_Paste.gtp"
python3 - "$T/out.zip" "$T/a/$N-F_Paste.gtp" "$O/$N-gerbers-assemblage.zip" <<'PY'
import sys,zipfile
src,pate,dst=sys.argv[1:]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst,'w') as b:
    for i in a.infolist(): b.writestr(i,open(pate,'rb').read() if i.filename.endswith('F_Paste.gtp') else a.read(i))
PY
PYTHONPATH=scripts ${KIPY:-/usr/bin/python3} scripts/gen_assemblage.py
kicad-cli sch export pdf $N.kicad_sch -o docs/schema.pdf
kicad-cli sch export netlist $N.kicad_sch -o fab/$N.net
# Les chemins de travail ne doivent pas apparaître dans la netliste publique.
python3 - "$N" <<'PYNET'
from pathlib import Path
import os,sys
net = Path('fab',sys.argv[1]+'.net')
text = net.read_text().replace(str(Path.cwd())+'/', '').replace(os.environ['KICAD9_SYMBOL_DIR']+'/', '${KICAD9_SYMBOL_DIR}/')
net.write_text(text)
PYNET
kicad-cli pcb export pdf $N.kicad_pcb -o docs/implantation.pdf --layers F.Fab,F.Mask,F.Silkscreen,Edge.Cuts --mode-single --black-and-white
for s in top bottom; do kicad-cli pcb render $N.kicad_pcb -o docs/img/$s.png --side $s -w 2400 --height 1300 --zoom 1.6 --quality basic; done
python3 -m zipfile -l "$O/$N-gerbers.zip"
