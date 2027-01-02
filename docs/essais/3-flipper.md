# Essai 3 : message lu au Flipper Zero

**But :** la bonne trame part pour chaque porte. **Rester hors de portée des portes, ou couper l'alimentation de leurs moteurs.**

## Matériel

- Carte des essais 1 et 2, émetteur FS1000A
- Flipper Zero
- Deux codes inconnus des moteurs : ceux que la carte crée au premier démarrage conviennent

## Étapes

1. Hors tension, relier VCC, GND et DATA comme à l'essai 1. Vérifier deux fois, puis alimenter.
2. Flipper : Sub-GHz, *Read*, 433,92 MHz, AM650. Le placer à 1 ou 2 m.
3. Appuyer une fois sur « Porte 1 », lire. Effacer, refaire avec « Porte 2 ».
4. Carte reliée à l'ordinateur : `python3 portes.py --afficher`, et comparer à l'écran du Flipper.

## Résultat attendu

CAME, 24 bits, et le même code que dans `portes.py` pour la porte demandée. Deux codes différents.

**Noter seulement « oui » ou « non », jamais le code. Ne pas photographier l'écran.**

| Date | Porte | Protocole CAME ? | 24 bits ? | Code identique ? | Réussi ? |
|---|---|---|---|---|---|
| | 1 | | | | |
| | 2 | | | | |

## En cas d'échec

| Problème | Essayer |
|---|---|
| Le Flipper ne reçoit rien | Vérifier DATA sur J1-10, le 5 V, et que le module est bien un 433,92 MHz |
| Signal vu mais non décodé | Éloigner le Flipper à 3 m, redresser le fil d'antenne |
| Un seul des deux boutons marche | Lire le journal : « emis » doit apparaître pour chaque porte |
| Code différent de celui de `portes.py` | Arrêter. Ne pas faire l'essai 5 |
