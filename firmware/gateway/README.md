# Firmware de la passerelle (ESPHome)

Home Assistant → Thread → ESP32-H2 → trame CAME 433,92 MHz.

**État :** compile pour les deux configurations (37 % de l'espace programme). La trame et l'ordre d'alimentation de l'émetteur sont vérifiés sur PC. **Jamais essayé sur une carte.**

| Fichier | Usage |
|---|---|
| `devkit-h2.yaml` | Montage d'essai, avant de commander la carte |
| `garage-gateway.yaml` | Carte définitive : ajoute batterie et détection USB |
| `common.yaml`, `came_tx.h`, [`came.h`](../came-test/came.h) | Partie commune |

## Montage d'essai

ESP32-H2-DevKitM-1 et module FS1000A **433,92 MHz** :

| FS1000A | ESP32-H2 |
|---|---|
| VCC | 5V |
| GND | GND |
| DATA (ou ATAD) | GPIO10 |
| ANT | fil droit de 17,3 cm |

## Installer

Il faut un routeur de bordure Thread dans Home Assistant.

```bash
pip install esphome==2026.12.3
cd firmware/gateway
cp secrets.example.yaml secrets.yaml   # puis remplir les trois valeurs
esphome run devkit-h2.yaml             # câble sur le port USB natif du H2
```

Home Assistant découvre ensuite l'appareil « Garage ». Sinon, l'ajouter dans l'intégration ESPHome avec la même `api_key`.

## Apprendre aux moteurs

Suivre [l'essai sur la ZL56](../came-test/README.md#essai-sur-la-zl56) et ses consignes de sécurité. BOOT : **1 appui = porte 1, 2 appuis = porte 2**, émission 1 s après le dernier relâchement. Cela marche sans réseau.

Actions dans Home Assistant (Outils de développement) :

| Action | Effet |
|---|---|
| `esphome.garage_gateway_show_codes` | affiche les codes dans le journal de l'appareil. **Notez-les, ne les publiez pas** |
| `esphome.garage_gateway_set_code` | impose un code : `door: 1`, `code: "A1B2C4"` |

## Utiliser

- Latence attendue : ~1 s (réveil Thread chaque seconde).
- **Un ordre donné pendant une coupure réseau peut arriver en retard**, au retour de la liaison. Regarder la porte avant de renvoyer un ordre.
- Mise à jour sans fil : activer « Mode mise à jour » (15 min), puis `esphome run`.
- Carte définitive : émission refusée sous 3,4 V sur batterie, puis veille profonde avec un nouvel essai chaque heure.

## Vérifier sur PC

`python3 test/check.py` (demande `g++`).
