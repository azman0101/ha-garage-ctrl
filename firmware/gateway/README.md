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

Vidéo : [Using Inexpensive 433 MHz RF Modules with Arduino](https://www.youtube.com/watch?v=b5C9SPVlU4U&t=235s) (DroneBot Workshop, EN, 30 min) : câblage du FS1000A et antenne. Elle utilise un Arduino : garder les broches ci-dessus.

## Installer

Il faut un routeur de bordure Thread dans Home Assistant.

**Vidéos**

- [Guide Ultime Matter & Thread sur Home Assistant ! Installer le SMLIGHT MR5U](https://www.youtube.com/watch?v=v0v6ea7o3A0) (Glooob Domo, FR, 8 min) : modèle proche du SLZB-MR4U
- [SMLIGHT SLZB-MRW10 with Matter over Thread in Home Assistant](https://www.youtube.com/watch?v=6NqeShjuBuU&t=102s) (Tinker Tut, EN, 9 min) : routeur de bordure OpenThread

Ignorer les parties Matter. **Ne pas changer le firmware de la radio qui gère déjà Zigbee.** Côté ESPHome : [documentation OpenThread](https://esphome.io/components/openthread/).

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
