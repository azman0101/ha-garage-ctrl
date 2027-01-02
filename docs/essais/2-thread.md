# Essai 2 : Thread, sans émetteur

**But :** Home Assistant joint la carte là où elle sera posée. **L'émetteur reste débranché.**

## Matériel

- Kit de l'essai 1, alimenté en USB à son emplacement prévu
- Home Assistant et un routeur de bordure Thread, par exemple le SLZB-MR4U
- Chronomètre

## Étapes

1. Activer le mode Thread sur la radio **libre** du SLZB-MR4U. Ne pas toucher à celle qui gère Zigbee.
2. Dans Home Assistant, vérifier que « Garage » est disponible et que « Porte 1 » et « Porte 2 » existent ([installation](../../firmware/gateway/README.md#installer)).
3. Sur la page de « Garage », vérifier que « Réactivité » est sur « Immédiate ». À l'emplacement prévu, appuyer 10 fois. Le journal de la carte montre chaque ordre. Chronométrer.
4. Refaire 3 appuis avec « Normale (1 s) », puis 3 avec « Économe (2 s) ». Redémarrer la carte : elle doit revenir seule, toujours sur 2 s. Remettre « Immédiate ».
5. Couper le routeur de bordure, appuyer une fois, le rallumer après 10 s. Attendre 3 min en regardant le journal.

## Résultat attendu

16 ordres sur 16, retour automatique, et **aucune émission** pour l'appui fait pendant la coupure.

| Date | Ordres reçus / 16 | Délai le plus long | Retour après redémarrage | Émission tardive ? | Réussi ? |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |

## En cas d'échec

| Problème | Essayer |
|---|---|
| « Garage » n'apparaît pas | `python3 reseau.py --etat`. Renvoyer le code si besoin. Vérifier qu'IPv6 est actif |
| Marche près du routeur seulement | Rapprocher un appareil Thread branché sur secteur, qui relaie |
| Délai proche de 5 s ou plus | Ne pas continuer : noter le délai, chercher la cause du réseau |
| **Émission tardive** | **Ne pas brancher l'émetteur.** Vérifier que le firmware est à jour |
