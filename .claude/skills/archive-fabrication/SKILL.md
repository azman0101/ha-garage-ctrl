---
name: archive-fabrication
description: Archive de fabrication complète de la carte (Gerbers, BOM et CPL Seeed et JLCPCB, plan d'assemblage). À utiliser quand on demande l'archive, le ZIP ou les fichiers à envoyer au fabricant.
---

**Carte suivie : la Rev D. Ne pas la commander** avant la réussite des cinq essais sur kit ESP32-C6 : le dire d'abord.

1. Lancer `python3 hardware/usb/scripts/fabrication.py`. Demande KiCad 9. Ne pas lancer `gen_pcb.py` : il refait le tracé.
2. En cas d'échec, expliquer l'erreur et s'arrêter. Ne pas la contourner ni livrer une ancienne archive.
3. Regarder `hardware/usb/docs/carte.png` : textes en anglais, lisibles.
4. Livrer l'archive créée dans `hardware/usb/fab/`. Elle est ignorée par git.

## Ancienne carte, pour mémoire

Seulement si on la demande par son nom. Elle n'est pas à commander.

1. Si `kicad-cli` manque, installer KiCad 9 (voir `hardware/archive-batterie/README.md`).
2. Lancer `./hardware/archive-batterie/scripts/archive_fab.sh` depuis la racine du dépôt. Ne pas lancer `gen_pcb.py` : il réécrit la carte.
3. En cas d'échec, expliquer l'erreur et s'arrêter. Ne pas la contourner ni livrer une ancienne archive.
4. Regarder `hardware/archive-batterie/docs/img/top.png` et `bottom.png` : textes en anglais, lisibles.
5. Lancer `/usr/bin/python3 hardware/archive-batterie/scripts/check_fab.py` : il compare Gerbers, BOM et CPL au dernier commit, sans les dates. En cas d'écart, dire si un fichier déjà envoyé au fabricant doit être remplacé.
6. Livrer, en rappelant que cette carte n'est pas à commander : `hardware/archive-batterie/fab/garage-gateway-fabrication.zip`. L'archive est ignorée par git.
7. Si seules les dates ont changé dans les fichiers régénérés, les restaurer avec `git restore`. Sinon, proposer un commit.
