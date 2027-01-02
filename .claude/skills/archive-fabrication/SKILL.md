---
name: archive-fabrication
description: Archive de fabrication complète de la carte (Gerbers, BOM et CPL Seeed et JLCPCB, plan d'assemblage). À utiliser quand on demande l'archive, le ZIP ou les fichiers à envoyer au fabricant.
---

**La Rev D n'est pas encore tracée : il n'y a rien à envoyer au fabricant.** Le dire, et s'arrêter là. Ne pas livrer à la place l'archive de l'ancienne carte, qui n'est pas à commander.

La suite ne sert que si l'on demande, pour mémoire, les fichiers de la carte archivée.

1. Si `kicad-cli` manque, installer KiCad 9 (voir `hardware/archive-batterie/README.md`).
2. Lancer `./hardware/archive-batterie/scripts/archive_fab.sh` depuis la racine du dépôt. Ne pas lancer `gen_pcb.py` : il réécrit la carte.
3. En cas d'échec, expliquer l'erreur et s'arrêter. Ne pas la contourner ni livrer une ancienne archive.
4. Regarder `hardware/archive-batterie/docs/img/top.png` et `bottom.png` : textes en anglais, lisibles.
5. Lancer `/usr/bin/python3 hardware/archive-batterie/scripts/check_fab.py` : il compare Gerbers, BOM et CPL au dernier commit, sans les dates. En cas d'écart, dire si un fichier déjà envoyé au fabricant doit être remplacé.
6. Livrer, en rappelant que cette carte n'est pas à commander : `hardware/archive-batterie/fab/garage-gateway-fabrication.zip`. L'archive est ignorée par git.
7. Si seules les dates ont changé dans les fichiers régénérés, les restaurer avec `git restore`. Sinon, proposer un commit.
