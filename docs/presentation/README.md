# Présentation du projet

[`index.html`](index.html) : l'histoire de la passerelle en cinq niveaux, pour débuter en électronique. Elle présente la [Rev D](../../hardware/usb/README.md). À ouvrir dans un navigateur, sans connexion.

**Sur un téléphone**, tout tenir dans un seul fichier : `outils/construire.sh page --autonome presentation.html`, puis envoyer `presentation.html`.

| Élément | Où le modifier |
|---|---|
| Textes, quiz, schémas | `outils/page.html` |
| Glossaire, liste des photos | `outils/glossaire.json`, `outils/photos.json` |
| Film | `outils/timelapse.py` |
| Voix off et direction d'acteur | [`voix/script.md`](voix/script.md) |
| Tes photos | [`photos/`](photos/README.md) |

`index.html` est généré : ne pas le modifier.

```bash
outils/construire.sh          # la page seule : quelques secondes (demande Pillow)
outils/construire.sh tout     # rendus, voix, film et page : environ 12 min
node outils/verifier.js       # contrôle dans Chromium, à 390 et 1440 px (demande Playwright)
```

La construction échoue si un chiffre cité ne figure plus dans sa source, si un lien interne est mort ou si un mot du glossaire est employé avant son explication.

## Voix off

`outils/voix.py` la produit avec Gemini TTS, une requête par scène. Les prises sont gardées en FLAC dans `voix/` : sans changement du texte, rien n'est redemandé. La prononciation se valide à l'oreille.

```bash
export GEMINI_API_KEY=…                          # clé AI Studio, jamais dans le dépôt
outils/voix.py --essai /tmp/essai.wav            # phrase d'essai, à écouter d'abord
T=<dossier de travail> outils/construire.sh film # voix, film et page
outils/voix.py bascule --no-cache                # refait une seule scène
python3 outils/test_voix.py                      # tests, sans réseau
```

Le film s'adapte à la durée de chaque scène. La page ajoute alors les sous-titres et une transcription cliquable. Dans une session Claude, enregistrer la clé en secret réseau (hôte `generativelanguage.googleapis.com`, type **Bearer**, en-tête `x-goog-api-key`, préfixe vide) et donner une valeur quelconque à `GEMINI_API_KEY`.

`voix.py` cale chaque phrase sur les vraies pauses de la prise et ramène toutes les prises au même niveau (`NIVEAU`).

**Le récit** : une vue par phrase, dans `RECIT` de `outils/timelapse.py`. Une étiquette dit toujours ce qu'on regarde : reconstitution, vrai état du projet, calcul, simulation, essai sur ordinateur, dessin à l'échelle ou image de synthèse. Les courbes sont recalculées par `outils/courbes.py` à partir des simulations de la carte. Une nouvelle révision s'ajoute à sa date dans l'histoire, pas dans un chapitre à part. Pour voir une image par phrase sans monter le film : `PLANCHE=<dossier> outils/timelapse.py <dossier de travail> /dev/null`.

Un mot mal prononcé se corrige dans `voix/pronunciation.json`, après écoute seulement.

L'ancienne page, son film et la vidéo du boîtier sont [archivés](../archive-batterie/README.md).
