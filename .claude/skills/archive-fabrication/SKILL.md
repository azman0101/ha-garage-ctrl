---
name: archive-fabrication
description: Génère et livre l'archive de fabrication complète de la carte (Gerbers, BOM et CPL Seeed et JLCPCB, plan d'assemblage). À utiliser quand on demande l'archive, le ZIP ou les fichiers à envoyer au fabricant.
---

**La rev B.1, sur batterie, est en pause : le dire d'abord et ne pas livrer l'archive pour une commande.** Carte USB : `python3 hardware/usb/scripts/fabrication.py`, archive dans `hardware/usb/fab/`. **Ne pas la commander** avant la réussite des essais sur kit ESP32-C6. La suite décrit la B.1.

1. Si `kicad-cli` manque, installer KiCad 9 (voir `hardware/README.md`).
2. Lancer `./hardware/scripts/archive_fab.sh` depuis la racine du dépôt. Ne pas lancer `gen_pcb.py` : il réécrit la carte.
3. En cas d'échec, expliquer l'erreur et s'arrêter. Ne pas la contourner ni livrer une ancienne archive.
4. Regarder `hardware/docs/img/top.png` et `bottom.png` : textes en anglais, lisibles.
5. Lancer `/usr/bin/python3 hardware/scripts/check_fab.py` : il compare Gerbers, BOM et CPL au dernier commit, sans les dates. En cas d'écart, dire si un fichier déjà envoyé au fabricant doit être remplacé.
6. Livrer `hardware/fab/garage-gateway-fabrication.zip`. L'archive est ignorée par git.
7. Si seules les dates ont changé dans les fichiers régénérés, les restaurer avec `git restore`. Sinon, proposer un commit.
