#!/usr/bin/env bash
# Reconstruit la presentation. Sans argument : la page seule (quelques secondes). Avec « tout » : rendus, voix, film et page (~5 min).
# Interrompu ? Relancer avec T=<dossier de travail affiche> : « film » remonte sans refaire les rendus.
# Demande : KiCad 9, ffmpeg, poppler-utils, puis : pip install pillow
set -euo pipefail
cd "$(dirname "$0")"; PY=${PY:-python3}; KIPY=${KIPY:-/usr/bin/python3}; R=$(git rev-parse --show-toplevel)
if [ "${1:-}" = tout ]; then
  T=${T:-$(mktemp -d)}; mkdir -p "$T/h"; echo "Dossier de travail : $T"
  git cat-file -e ed5f1cc 2>/dev/null || git fetch -q origin refs/pull/26/head   # Rev C : sa branche est supprimee, GitHub garde la PR
  for c in c3dbd83 ebeda90 aa0a1aa c30471a 325b8db ed5f1cc; do   # les etats de la carte montres dans le film, carte nue ; en grand, car la camera s'approche
    git show "$c:hardware/garage-gateway.kicad_pcb" > "$T/h/$c.kicad_pcb"
    KICAD9_3DMODEL_DIR=/aucun kicad-cli pcb render "$T/h/$c.kicad_pcb" -o "$T/h/$c.png" --side top -w 6400 --height 3468 --zoom 1.6 --quality basic
    KICAD9_3DMODEL_DIR=/aucun kicad-cli pcb render "$T/h/$c.kicad_pcb" -o "$T/h/$c-b.png" --side bottom -w 6400 --height 3468 --zoom 1.6 --quality basic
  done
  pdftoppm -r 440 -singlefile -png "$R/hardware/usb/docs/schema.pdf" "$T/h/rev-d"   # schema de la Rev D
  "$KIPY" geometrie.py "$T/geo.json"
fi
if [ "${1:-}" = tout ] || [ "${1:-}" = film ]; then   # film : remonte seulement, avec T=<dossier de travail>
  if [ -n "${GEMINI_API_KEY:-}" ] || ls ../voix/*.flac >/dev/null 2>&1; then "$PY" voix.py; fi   # sinon, film muet
  "$PY" timelapse.py "$T/geo.json" "$T/h" ../media/timelapse.mp4
  U1=$("$PY" -c "import json; p=[s for s in json.load(open('../voix/timings.json')) if s['scene']=='historique'][0]['phrases']; print(json.load(open('../media/timelapse.json'))['reperes'][3][0]+next(d for d,x in p if 'ESP32-C6' in x)+2.5)")   # affiche : le module ESP32-C6 de la Rev D
  ffmpeg -y -loglevel error -ss "$U1" -i ../media/timelapse.mp4 -frames:v 1 -quality 82 -map_metadata -1 ../media/timelapse.webp
fi
"$PY" construire_page.py "${@:2}"
