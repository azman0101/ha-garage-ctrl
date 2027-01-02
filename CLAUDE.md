# Règles du dépôt

## Confidentialité du dépôt public

- **Avant de pousser**, vérifier les fichiers inclus, les messages et les identités Git de tous les nouveaux commits. Utiliser un pseudonyme et l’adresse `noreply` fournie par GitHub pour l’auteur et le committer. Si un outil impose une adresse personnelle, garder les changements en local et le signaler.
- Décrire la compatibilité des équipements sans identifier le domicile ni détailler l’installation du propriétaire. Omettre les coordonnées, numéros de série, adresses réseau personnelles et liens de sessions privées, y compris dans les PR et commentaires.
- **Garder les secrets en local.** Ne publier ni `secrets.yaml`, ni paramètres Thread réels (`thread_tlv`), ni clés API ESPHome, mots de passe OTA, jetons ou cookies. Utiliser des exemples fictifs ou des valeurs temporaires générées en CI.
- **Les codes fixes CAME peuvent être rejoués.** Garder privés les codes appris, les sorties de `portes.py --afficher` (ancien firmware : `show_codes`) et les captures radio brutes (IQ ou RAW). Pour les essais publiés, utiliser des trames synthétiques et des mesures agrégées.
- Avant de joindre un fichier ou de publier un artefact CI, contrôler aussi les journaux, captures d’écran, chemins locaux, métadonnées des images et PDF, et le contenu des ZIP.
- **En cas d’exposition**, prévenir le propriétaire en privé sans recopier la valeur. Indiquer l’emplacement concerné et recommander la révocation ou le remplacement du secret. Supprimer un fichier laisse les anciennes versions accessibles. Demander un accord explicite avant toute réécriture de l’historique.

## Noms de branche

- Le nom d'une branche doit être univoque : il décrit le contenu, sans qu'il faille ouvrir la PR pour comprendre.
- Exemple : `feat/passerelle-thread-came-433`.
- Pas de nom généré automatiquement (exemple à éviter : `claude/inspiring-bell-64w3km`). Si la session en impose un, le signaler et proposer un nom descriptif avant le premier push.
- Toujours ouvrir la PR dès qu'une branche est poussée, même pour une étude. Si l'étude est abandonnée, fermer la PR avec la raison : elle en garde la trace, et la branche peut être supprimée (exemple : révision C, PR 26). La fusion reste sur demande.

## Décisions prises

- **Commande par radio uniquement** : pas de relais ni de contact filaire.
- **Carte de référence : alimentée par USB, sans batterie** (`hardware/usb/`). La carte sur batterie B.1 est en pause : ne pas la commander ni la faire évoluer.
- **ESP32-C6, posé en usine.** Écoute Thread permanente, sans relais pour les autres appareils. Le Wi-Fi reste possible, non développé.
- **Pas de valeur figée sans raison** : tout réglage utile se change dans Home Assistant et reste dans la carte, qui vérifie les bornes. Un ordre de plus de 5 s est toujours refusé.
- **Codes des portes** : jamais dans un état, l'historique ou un journal de Home Assistant.
- Aucune carte commandée avant qu'un kit ESP32-C6 ait réussi Thread et l'ouverture des deux portes.
- **Home Assistant uniquement** : firmware ESPHome sur Thread, pas Matter.
- La documentation donne la solution retenue et sa raison, pas l'historique des débats.
- Documentation en français.

## Fichiers de fabrication

- **Sérigraphie de la carte toujours en anglais.**
- Toujours fournir la BOM et le CPL aux **deux formats, Seeed Fusion et JLCPCB**. Les Gerbers sont communs.
- Ne pas mélanger les CPL : celui de JLCPCB a des rotations corrigées pour sa bibliothèque, celui de Seeed garde celles de KiCad.
- Seeed : référence fabricant (MPN) dans la BOM. JLCPCB : référence LCSC.
- Carte USB : le fabricant pose tout. B.1 : U1 et J2 sont soudés à la main, donc absents des BOM et CPL.
- B.1 : deux ZIP de Gerbers, qui ne diffèrent que par la pâte : `-gerbers.zip` (carte nue) et `-gerbers-assemblage.zip` (assemblage partiel, sans pâte sur U1 ni R18).
- Archive complète : `/archive-fabrication` ou `hardware/scripts/archive_fab.sh`.

## Modifier la carte

- Cette section décrit la B.1. Carte USB : [`hardware/usb/README.md`](hardware/usb/README.md), ERC attendu sans erreur ni avertissement.
- `hardware/scripts/gen_pcb.py` réécrit toute la carte. Pour une retouche limitée (texte), modifier `garage-gateway.kicad_pcb` **et** le script de la même façon.
- `B2-table-connexions.md`, `fab/BOM.csv`, les BOM/CPL et les empreintes de `lib/` sont générés : modifier le script, pas le fichier.
- Exporter avec `hardware/scripts/export_fab.sh`, et vérifier son code de retour : si l'ERC ou le DRC échoue, il s'arrête et laisse **l'ancien ZIP** en place.
- Résultat attendu : 0 erreur, et 3 avertissements connus (ERC : symbole BSS138 ; DRC : sérigraphie de J1 au bord, deux fois).
- Après une modification, comparer les anciens et nouveaux Gerbers calque par calque et dire si le fichier déjà envoyé au fabricant doit être remplacé.
- Ne pas présenter comme testé ce qui n'est que simulé ou compilé.

## Vidéos

- Source unique : `docs/training/videos.yaml`. Les sections entre balises `videos:` et `GUIDE_VIDEO.md` sont générés par `scripts/verify_videos.py`.
- Ne pas indiquer un niveau de preuve non obtenu. Inconnu = `null`.

## Site de présentation et film

- **Toute évolution du site impose une revue du film** dans la même PR : scénario, transcription, narration et séquences vidéo concernées.
- Le film reste sélectif : une nouveauté du site n'y entre pas forcément. Mais **tout sujet déjà abordé dans le film doit rester à jour**. Une note à côté du lecteur ne remplace pas la correction.
- Une révision de la carte s'ajoute dans la scène historique, à sa date, avec les vrais états git et leurs rendus KiCad. Pas de chapitre à part.
- Toute séquence ajoutée ou modifiée est narrée, avec la voix, le modèle et le style de `outils/voix.py`. Pas de carton muet ni de seconde voix. Sans accès à la génération, signaler le blocage et ne pas livrer le film.
- Chaque rendu montre la carte dans l'état réel de l'étape : une pièce pas encore soudée n'y figure pas.
- Si le film n'a pas besoin de changer, dire dans la PR ce qui a été vérifié.
- Avant la fusion, le propriétaire visionne le film en entier, avec le son. Les tests ne suffisent pas.
