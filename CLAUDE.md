# Règles du dépôt

## Confidentialité du dépôt public

- **Avant de pousser**, vérifier les fichiers inclus, les messages et les identités Git de tous les nouveaux commits. Utiliser un pseudonyme et l’adresse `noreply` fournie par GitHub pour l’auteur et le committer. Si un outil impose une adresse personnelle, garder les changements en local et le signaler.
- Décrire la compatibilité des équipements sans identifier le domicile ni détailler l’installation du propriétaire. Omettre les coordonnées, numéros de série, adresses réseau personnelles et liens de sessions privées, y compris dans les PR et commentaires.
- **Garder les secrets en local.** Ne publier ni `secrets.yaml`, ni paramètres Thread réels (`thread_tlv`), ni clés API ESPHome, mots de passe OTA, jetons ou cookies. Utiliser des exemples fictifs ou des valeurs temporaires générées en CI.
- **Les codes fixes CAME peuvent être rejoués.** Garder privés les codes appris, les sorties de `show_codes` et les captures radio brutes (IQ ou RAW). Pour les essais publiés, utiliser des trames synthétiques et des mesures agrégées.
- Avant de joindre un fichier ou de publier un artefact CI, contrôler aussi les journaux, captures d’écran, chemins locaux, métadonnées des images et PDF, et le contenu des ZIP.
- **En cas d’exposition**, prévenir le propriétaire en privé sans recopier la valeur. Indiquer l’emplacement concerné et recommander la révocation ou le remplacement du secret. Supprimer un fichier laisse les anciennes versions accessibles. Demander un accord explicite avant toute réécriture de l’historique.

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

## Site de présentation, film et transcription

- À chaque révision du site de présentation, revoir dans la même PR le film associé et sa transcription. Comparer les sujets déjà traités avec les sources à jour, notamment l’historique, les révisions de carte et l’ordre des gestes.
- Si un sujet du film évolue, corriger les scènes concernées, la narration, les textes à l’écran, les sous-titres, la transcription et les repères. Régénérer le MP4, son JSON et la page. Une note à côté du lecteur ne suffit pas.
- Garder le film sélectif. Une rubrique propre au site n’a pas à entrer dans le film. Si rien ne change dans son périmètre, expliquer dans la PR ce qui a été vérifié et pourquoi le film reste valable.
- Avant publication, relire la transcription, visionner les passages modifiés avec le son et tester les liens de chapitre. Signaler les contrôles non réalisés. Vérifier que le site sert le même montage que celui de la PR.
