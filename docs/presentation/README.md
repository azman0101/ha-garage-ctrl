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
