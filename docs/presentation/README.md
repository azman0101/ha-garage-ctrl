# Présentation du projet

[`index.html`](index.html) : l'histoire de la passerelle en sept niveaux, pour débuter en électronique. À ouvrir dans un navigateur, sans connexion.

**Sur un téléphone**, tout tenir dans un seul fichier : `outils/construire.sh page --autonome presentation.html`, puis envoyer `presentation.html`.

| Élément | Où le modifier |
|---|---|
| Textes, quiz, schémas | `outils/page.html` |
| Glossaire, liste des photos | `outils/glossaire.json`, `outils/photos.json` |
| Images de synthèse, film | `outils/rendus_blender.py`, `outils/timelapse.py` |
| Tes photos | [`photos/`](photos/README.md) |

`index.html` est généré : ne pas le modifier.

```bash
outils/construire.sh          # la page seule : quelques secondes (demande Pillow)
outils/construire.sh tout     # images, film et page : environ 45 min
node outils/verifier.js       # contrôle dans Chromium, à 390 et 1440 px (demande Playwright)
```

La construction échoue si un chiffre cité ne figure plus dans sa source, si un lien interne est mort ou si un mot du glossaire est employé avant son explication.
