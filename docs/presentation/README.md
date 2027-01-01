# Présentation du projet

[`index.html`](index.html) : l'histoire de la passerelle en sept niveaux, pour débuter en électronique. À ouvrir dans un navigateur, sans connexion.

**Sur un téléphone**, tout tenir dans un seul fichier : `outils/construire.sh page --autonome presentation.html`, puis envoyer `presentation.html`.

| Élément | Où le modifier |
|---|---|
| Textes, quiz, schémas | `outils/page.html` |
| Glossaire, liste des photos | `outils/glossaire.json`, `outils/photos.json` |
| Images de synthèse, film | `outils/rendus_blender.py`, `outils/timelapse.py` |
| Voix off et direction d'acteur | [`voix/script.md`](voix/script.md) |
| Tes photos | [`photos/`](photos/README.md) |

`index.html` est généré : ne pas le modifier.

```bash
outils/construire.sh          # la page seule : quelques secondes (demande Pillow)
outils/construire.sh tout     # images, film et page : environ 45 min
node outils/verifier.js       # contrôle dans Chromium, à 390 et 1440 px (demande Playwright)
```

La construction échoue si un chiffre cité ne figure plus dans sa source, si un lien interne est mort ou si un mot du glossaire est employé avant son explication.

## Voix off

`outils/voix.py` la produit avec Gemini TTS, une requête par scène. Les prises sont gardées en FLAC dans `voix/` : sans changement du texte, rien n'est redemandé. La prononciation se valide à l'oreille.

```bash
export GEMINI_API_KEY=…                          # clé AI Studio, jamais dans le dépôt
outils/voix.py --essai /tmp/essai.wav            # phrase d'essai, à écouter d'abord
T=<dossier de travail> outils/construire.sh film # voix, film et page
outils/voix.py historique --no-cache             # refait une seule scène
python3 outils/test_voix.py                      # tests, sans réseau
```

Le film s'adapte à la durée de chaque scène. La page ajoute alors les sous-titres et une transcription cliquable. Dans une session Claude, enregistrer la clé en secret réseau (hôte `generativelanguage.googleapis.com`, type **Bearer**, en-tête `x-goog-api-key`, préfixe vide) et donner une valeur quelconque à `GEMINI_API_KEY`.

Un mot mal prononcé se corrige dans `voix/pronunciation.json`, après écoute seulement.

## Atelier de soudure dans le film

Après la présentation de U1 et J2, le bouton **Voir directement l’atelier** permet de revoir douze séquences illustrées. Elles reprennent les neuf étapes du niveau 6. Le chapitre **Révision B → B.1** montre les trois trous sous U1 à la même échelle (commit `325b8db`). Les rendus Blender historiques restent illustratifs. Le montage suit la B.1. Souder J2, contrôler sans U1, tester à 50 mA, couper et attendre moins de 0,1 V sur C4. Après soudure de U1, refaire les contrôles avec une limite de 200 mA. Les cartons sans narration figurent dans la transcription sous « À l’écran ». La voix dit le geste, l’écran garde le détail et les contrôles. Les instructions sont aussi disponibles en texte sous le lecteur. Cocher la pause entre les gestes pour avancer à son rythme.

Les vues de synthèse proviennent de Blender. La coupe animée de la soudure est un schéma pédagogique. Sa durée ne donne aucune consigne de chauffe. Les méthodes proposées restent à vérifier sur la carte réelle.

Le mode `film` de `outils/construire.sh` produit d’abord le film court avec `timelapse.py`. Puis `revision.py` insère le comparatif B.1 après les cinq rendus historiques et recale la suite. Enfin `atelier.py` insère l’atelier avant la conclusion, décale les repères et laisse les prises FLAC intactes. Chaque séquence dure au moins le temps de sa voix, et le schéma de l’étape 7 suit les quatre phrases de sa scène. Le script est dans [`voix/atelier/script.md`](voix/atelier/script.md). Les titres, durées et consignes se règlent dans `PLANS` et `GESTES`. Pour remonter uniquement l’atelier, repartir du MP4 court et de son JSON associé, avant insertion du comparatif, puis lancer depuis ce dossier :

```bash
python3 outils/voix.py --dossier voix/atelier   # ne redemande que les scènes modifiées
python3 outils/revision.py
python3 outils/atelier.py                        # ou --muet, sans la voix de l'atelier
python3 outils/construire_page.py
```

Le script refuse une seconde insertion sur un film déjà étendu.
