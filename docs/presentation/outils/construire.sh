#!/usr/bin/env bash
# Reconstruit la presentation. Sans argument : la page seule (quelques secondes). Avec « tout » : images, voix, film et page (~45 min sans carte graphique).
# Interrompu ? Relancer avec T=<dossier de travail affiche> : les images deja rendues sont gardees.
# Demande : KiCad 9 et ses modeles 3D (kicad-packages3d), ffmpeg, puis Python 3.13 avec : pip install bpy==5.3.1 pillow
set -euo pipefail
cd "$(dirname "$0")"; PY=${PY:-python3}; KIPY=${KIPY:-/usr/bin/python3}; R=$(git rev-parse --show-toplevel)
if [ "${1:-}" = tout ]; then
  T=${T:-$(mktemp -d)}; mkdir -p "$T/h"; echo "Dossier de travail : $T"
  export KICAD9_3DMODEL_DIR=${KICAD9_3DMODEL_DIR:-/usr/share/kicad/3dmodels}
  cp "$R/hardware/garage-gateway.kicad_pcb" "$T/"
  kicad-cli pcb export glb "$T/garage-gateway.kicad_pcb" -f -o "$T/carte.glb" --subst-models --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask
  for c in c3dbd83 ebeda90 aa0a1aa c30471a 325b8db; do   # les etats de la carte montres dans le film, carte nue ; en grand, car la camera s'approche
    git show "$c:hardware/garage-gateway.kicad_pcb" > "$T/h/$c.kicad_pcb"
    KICAD9_3DMODEL_DIR=/aucun kicad-cli pcb render "$T/h/$c.kicad_pcb" -o "$T/h/$c.png" --side top -w 6400 --height 3468 --zoom 1.6 --quality basic
    KICAD9_3DMODEL_DIR=/aucun kicad-cli pcb render "$T/h/$c.kicad_pcb" -o "$T/h/$c-b.png" --side bottom -w 6400 --height 3468 --zoom 1.6 --quality basic
  done
  "$KIPY" geometrie.py "$T/geo.json"
  "$PY" rendus_blender.py "$T/carte.glb" "$T/images"
  "$PY" rendus_blender.py "$T/carte.glb" "$T/anim" --anim
  "$PY" images.py "$T/images"
fi
if [ "${1:-}" = tout ] || [ "${1:-}" = film ]; then   # film : remonte seulement, avec T=<dossier de travail>
  if [ -n "${GEMINI_API_KEY:-}" ] || ls ../voix/*.flac >/dev/null 2>&1; then "$PY" voix.py; fi   # sinon, film muet
  MUET=(--muet)   # sans cle ni prises
  if [ -n "${GEMINI_API_KEY:-}" ] || ls ../voix/atelier/*.{flac,wav} 2>/dev/null | grep -q .; then "$PY" voix.py --dossier ../voix/atelier; MUET=(); fi
  "$PY" timelapse.py "$T/geo.json" "$T/h" "$T/anim" ../media/timelapse.mp4
  "$PY" atelier.py "${MUET[@]}"
  ffmpeg -y -loglevel error -ss "$("$PY" -c "import json; print(json.load(open('../media/timelapse.json'))['reperes'][3][0]-.7)")" -i ../media/timelapse.mp4 -frames:v 1 -quality 82 -map_metadata -1 ../media/timelapse.webp
fi
if [ "${1:-}" = boitier ]; then   # video du boitier, avec T=<dossier de rendus_boitier.py>
  "$PY" voix.py --dossier ../voix/boitier; "$PY" boitier.py "$T"
fi
"$PY" construire_page.py "${@:2}"
