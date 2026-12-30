---
name: archive-fabrication
description: Génère et livre l'archive de fabrication complète de la carte (Gerbers, BOM et CPL Seeed et JLCPCB, plan d'assemblage). À utiliser quand on demande l'archive, le ZIP ou les fichiers à envoyer au fabricant.
---

1. Si `kicad-cli` manque, installer KiCad 9 (voir `hardware/README.md`).
2. Lancer `./hardware/scripts/archive_fab.sh` depuis la racine du dépôt. Ne pas lancer `gen_pcb.py` : il réécrit la carte.
3. En cas d'échec, expliquer l'erreur et s'arrêter. Ne pas la contourner ni livrer une ancienne archive.
4. Regarder `hardware/docs/img/top.png` et `bottom.png` : textes en anglais, lisibles.
5. Comparer les Gerbers à ceux du dernier commit (`git show HEAD:hardware/fab/jlcpcb/garage-gateway-gerbers.zip`), sans tenir compte des dates. Dire si un fichier déjà envoyé au fabricant doit être remplacé.
6. Livrer `hardware/fab/garage-gateway-fabrication.zip`. L'archive est ignorée par git.
7. Si seules les dates ont changé dans les fichiers régénérés, les restaurer avec `git restore`. Sinon, proposer un commit.
