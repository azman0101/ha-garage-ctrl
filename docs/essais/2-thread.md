# Essai 2 : Thread, sans émetteur

**But :** Home Assistant joint la carte là où elle sera posée. **L'émetteur reste débranché.**

## Matériel

- Kit de l'essai 1, alimenté en USB à son emplacement prévu
- Home Assistant et un routeur de bordure Thread, par exemple le SLZB-MR4U
- Chronomètre

## Étapes

1. Activer le mode Thread sur la radio **libre** du SLZB-MR4U. Ne pas toucher à celle qui gère Zigbee.
2. Dans Home Assistant, vérifier que « Garage » est disponible et que « Porte 1 » et « Porte 2 » existent ([installation](../../firmware/gateway/README.md#installer)).
3. Niveau du journal sur « Débogage ». À l'emplacement prévu, appuyer 10 fois. Chronométrer.
4. Recommencer avec chaque « Réactivité » : Immédiate, 1 s, 2 s. Pour chacune, débrancher et rebrancher la carte, puis appuyer encore une fois.
5. Activer puis arrêter « Mode mise à jour » : la réactivité choisie revient, un appui marche.
6. « Immédiate » : couper le routeur de bordure, appuyer une fois, le rallumer après 10 s. Attendre 3 min en regardant le journal.

## Résultat attendu

10 ordres sur 10, réglages gardés, retour automatique, et **aucune émission** après une coupure de courant ou de réseau.

| Date | Réactivité | Ordres / 10 | Délai le plus long | Après coupure de courant | Après mise à jour | Émission tardive ? | Réussi ? |
|---|---|---|---|---|---|---|---|
| | Immédiate | | | | | | |
| | 1 s | | | | | | |
| | 2 s | | | | | | |

## En cas d'échec

| Problème | Essayer |
|---|---|
| « Garage » n'apparaît pas | `python3 reseau.py --etat`. Renvoyer le code si besoin. Vérifier qu'IPv6 est actif |
| Marche près du routeur seulement | Rapprocher un appareil Thread branché sur secteur, qui relaie |
| Délai proche de 5 s ou plus | Ne pas continuer : noter le délai, chercher la cause du réseau |
| **Émission tardive** | **Ne pas brancher l'émetteur.** Vérifier que le firmware est à jour |
