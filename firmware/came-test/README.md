# Test radio CAME

Vérifie que le moteur accepte notre code **avant** de commander la carte. Un ESP32 et un émetteur 433,92 MHz OOK suffisent.

**État :** compile pour ESP32, S3, C3 et H2. Les trames sont relues correctement par `rtl_433` sur PC. Pas encore essayé avec un vrai moteur.

## Matériel

| FS1000A | ESP32 |
|---|---|
| VCC | 5V |
| GND | GND |
| DATA (ou ATAD) | GPIO4 |
| ANT | fil droit de 17,3 cm |

Prendre un module marqué **433,92 MHz** (souvent « 433 »), pas 315 ni 868.

## Charger le programme

- **Arduino IDE :** ouvrir `came-test.ino`, choisir la carte, téléverser, moniteur série à 115200 bauds, fin de ligne « Nouvelle ligne ».
- **PlatformIO :** `pio run -e esp32 -t upload && pio device monitor` (ou `esp32s3`, `esp32c3`, `esp32h2`).

| Commande | Effet |
|---|---|
| `1` / `2` | émet pour la porte 1 / 2 pendant ~1 s (ou bouton BOOT : 1 ou 2 appuis) |
| `v` | affiche les codes |
| `c1 A1B2C4` | impose un code à la porte 1 (6 chiffres hexa = 24 bits, 3 = 12 bits) |
| `n1` | nouveau code aléatoire pour la porte 1 |

Les codes restent en mémoire. **Notez-les** : la carte définitive pourra les reprendre, sans nouvel apprentissage.

## Essai sur la ZL56

La porte peut bouger : personne ni véhicule dessous. Le 230 V est présent sous le capot : ne toucher que le bouton ENC/RADIO, ou se faire aider.

1. Vérifier que les télécommandes actuelles fonctionnent. Dip 1 et 2 sur **OFF**. **Ne jamais les mettre sur ON avec ENC/RADIO : cela efface toutes les télécommandes** ; le dip 1 seul modifie les butées de la porte.
2. Maintenir **ENC/RADIO** : la LED clignote.
3. Sans relâcher, appuyer une fois sur BOOT (ou envoyer `1`). LED fixe = mémorisé. Relâcher.
4. Appuyer de nouveau sur BOOT : la porte doit démarrer.
5. Vérifier que l'ancienne télécommande marche toujours.
6. Autre moteur : suivre d'abord **sa** notice, l'étape 1 ne vaut que pour la ZL56. Puis 2 appuis (ou `2`).
7. Se placer à l'endroit prévu pour la passerelle et réessayer.

| Problème | À vérifier |
|---|---|
| La LED ne devient pas fixe | se tenir à 1–3 m, contrôler DATA et l'antenne ; essayer un code 12 bits (`c1 A53`) |
| Mémorisé, mais portée faible | antenne droite de 17,3 cm, alimentation 5 V |

L'émetteur FS1000A n'a pas la même puissance ni la même antenne que la carte finale : ce test valide le **code**, et ne donne qu'une idée de la portée.

## Vérifier le code sur PC

`python3 test/check.py` (demande `gcc` et `rtl_433`).
