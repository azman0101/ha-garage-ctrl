#!/usr/bin/env bash
# Reconstruit la presentation. Sans argument : la page seule (quelques secondes). Avec « tout » : rendus, voix, film et page (~12 min).
# Interrompu ? Relancer avec T=<dossier de travail affiche> : « film » remonte sans refaire les rendus.
# Demande : KiCad 9, ngspice, ffmpeg, poppler-utils, puis : pip install pillow ; pour le boitier, Python 3.13 (BPY=...) avec cadquery==2.8.0 et bpy==5.3.1
set -euo pipefail
cd "$(dirname "$0")"; PY=${PY:-python3}; KIPY=${KIPY:-/usr/bin/python3}; BPY=${BPY:-python3.13}; R=$(git rev-parse --show-toplevel)
if [ "${1:-}" = tout ]; then
  T=${T:-$(mktemp -d)}; mkdir -p "$T/h"; echo "Dossier de travail : $T"
  for x in ed5f1cc:26 e709b11:51; do git cat-file -e "${x%:*}" 2>/dev/null || git fetch -q origin "refs/pull/${x#*:}/head"; done   # commits gardes par GitHub, meme sans leur branche
  rendre() {   # commit, fichier : les deux faces, carte nue ; en grand, car la camera s'approche
    git -C "$R" show "$1:$2" > "$T/h/$1.kicad_pcb"
    for f in top: bottom:-b; do KICAD9_3DMODEL_DIR=/aucun kicad-cli pcb render "$T/h/$1.kicad_pcb" -o "$T/h/$1${f#*:}.png" --side "${f%:*}" -w 6400 --height 3468 --zoom 1.6 --quality basic; done
  }
  for c in c3dbd83 ebeda90 c30471a 325b8db ed5f1cc; do rendre $c hardware/garage-gateway.kicad_pcb; done          # A a C
  for c in 4492132 754f174 e709b11; do rendre $c hardware/usb/garage-gateway-usb.kicad_pcb; done                            # Rev D : pieces placees, pistes, decoupe
  pdftoppm -r 440 -singlefile -png "$R/hardware/usb/docs/schema.pdf" "$T/h/rev-d"   # schema de la Rev D
  "$BPY" "$R/hardware/usb/boitier/verifier.py" "$T/volumes" && "$BPY" fermeture.py "$T/volumes" "$T/boitier"   # boitier, environ 7 min
  "$KIPY" geometrie.py "$T/geo.json"; "$PY" courbes.py "$T/courbes.json"   # reconstitution de la B.1, courbes ngspice
fi
if [ "${1:-}" = tout ] || [ "${1:-}" = film ]; then   # film : remonte seulement, avec T=<dossier de travail>
  if [ -n "${GEMINI_API_KEY:-}" ] || ls ../voix/*.flac >/dev/null 2>&1; then "$PY" voix.py; fi   # sinon, film muet
  "$PY" timelapse.py "$T" ../media/timelapse.mp4
  A=$("$PY" -c "import json; print(next(d for d,x in json.load(open('../media/timelapse.json'))['phrases'] if 'cinq centimètres' in x)+2.5)")   # affiche : la Rev D et ses deux antennes
  ffmpeg -y -loglevel error -ss "$A" -i ../media/timelapse.mp4 -frames:v 1 -quality 82 -map_metadata -1 ../media/timelapse.webp
fi
"$PY" construire_page.py "${@:2}"
