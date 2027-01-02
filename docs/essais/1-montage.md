# Essai 1 : montage d'essai

**But :** une carte alimentée, avec le programme chargé. **L'émetteur reste débranché.**

## Matériel

- Kit **ESP32-C6-DevKitC-1-N8** ([liste d'achats](../achats/README.md#panier-1--maintenant))
- Émetteur FS1000A marqué 433,92 MHz, antenne soudée : fil droit de 17,3 cm
- 3 fils femelle-femelle, câble USB-C **avec données**, multimètre
- Ordinateur avec ESPHome, et le code du réseau Thread de Home Assistant

## Étapes

1. Tout débrancher. Repérer les broches, sans encore relier l'émetteur :

| FS1000A | Kit C6 | Couleur du fil |
|---|---|---|
| VCC | J1, broche 14 (5V) | |
| GND | J1, broche 15 (G) | |
| DATA | J1, broche 10 (marquée 10) | |

2. Suivre [« Installer »](../../firmware/gateway/README.md#installer) avec `devkit-c6.yaml`. Câble sur la prise USB **native**, pas « UART ».
3. Au multimètre, mesurer la tension entre J1-14 et J1-15, avec le câble utilisé ensuite ([guide](../../outils/mesures/README.md#1--5-v-du-kit)).
4. Ouvrir le journal : `esphome logs devkit-c6.yaml`.

## Résultat attendu

Le journal défile sans redémarrage. La tension est proche de 5 V. `reseau.py` affiche « Terminé ».

| Date | Version d'ESPHome | Tension J1-14 / J1-15 | Redémarrages en 5 min | Réussi ? |
|---|---|---|---|---|
| | | | | |
| | | | | |

## En cas d'échec

| Problème | Essayer |
|---|---|
| L'ordinateur ne voit rien | Un autre câble : certains ne font que charger. Puis l'autre prise USB-C |
| Le chargement ne démarre pas | Maintenir BOOT, appuyer sur RESET, relâcher BOOT, recommencer |
| Pas de 5 V sur J1-14 | Alimenter par la prise « UART », mesurer de nouveau. Ne pas relier l'émetteur avant |
| La carte redémarre en boucle | Noter la dernière ligne du journal, vérifier `secrets.yaml` |
