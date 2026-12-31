# Règles du dépôt

## Noms de branche

- Le nom d'une branche doit être univoque : il décrit le contenu, sans qu'il faille ouvrir la PR pour comprendre.
- Exemple : `feat/passerelle-thread-came-433`.
- Pas de nom généré automatiquement (exemple à éviter : `claude/inspiring-bell-64w3km`). Si la session en impose un, le signaler et proposer un nom descriptif avant le premier push.
- Toujours ouvrir la PR dès qu'une branche est poussée. La fusion reste sur demande.

## Décisions prises

- **Commande par radio uniquement** : pas de relais ni de contact filaire.
- **Home Assistant uniquement** : firmware ESPHome sur Thread, pas Matter.
- La documentation donne la solution retenue et sa raison, pas l'historique des débats.
- Documentation en français.

## Fichiers de fabrication

- **Sérigraphie de la carte toujours en anglais.**
- Toujours fournir la BOM et le CPL aux **deux formats, Seeed Fusion et JLCPCB**. Les Gerbers sont communs.
- Ne pas mélanger les CPL : celui de JLCPCB a des rotations corrigées pour sa bibliothèque, celui de Seeed garde celles de KiCad.
- Seeed : référence fabricant (MPN) dans la BOM. JLCPCB : référence LCSC.
- U1 et J2 sont soudés à la main, donc absents des BOM et CPL.
- Deux ZIP de Gerbers, qui ne diffèrent que par la pâte : `-gerbers.zip` (carte nue) et `-gerbers-assemblage.zip` (assemblage partiel, sans pâte sur U1 ni R18).
- Archive complète : `/archive-fabrication` ou `hardware/scripts/archive_fab.sh`.

## Modifier la carte

- `hardware/scripts/gen_pcb.py` réécrit toute la carte. Pour une retouche limitée (texte), modifier `garage-gateway.kicad_pcb` **et** le script de la même façon.
- `B2-table-connexions.md`, `fab/BOM.csv`, les BOM/CPL et les empreintes de `lib/` sont générés : modifier le script, pas le fichier.
- Exporter avec `hardware/scripts/export_fab.sh`, et vérifier son code de retour : si l'ERC ou le DRC échoue, il s'arrête et laisse **l'ancien ZIP** en place.
- Résultat attendu : 0 erreur, et 3 avertissements connus (ERC : symbole BSS138 ; DRC : sérigraphie de J1 au bord, deux fois).
- Après une modification, comparer les anciens et nouveaux Gerbers calque par calque et dire si le fichier déjà envoyé au fabricant doit être remplacé.
- Ne pas présenter comme testé ce qui n'est que simulé ou compilé.

## Vidéos

- Source unique : `docs/training/videos.yaml`. Les sections entre balises `videos:` et `GUIDE_VIDEO.md` sont générés par `scripts/verify_videos.py`.
- Ne pas indiquer un niveau de preuve non obtenu. Inconnu = `null`.
