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
| VCC | 5V (J1, broche 14) |
| GND | GND (J1, broche 13) |
| DATA (ou ATAD) | GPIO10 (J3, broche 4) |
| ANT | fil droit de 17,3 cm |

<!-- videos:montage:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Using Inexpensive 433 MHz RF Modules with Arduino](https://www.youtube.com/watch?v=b5C9SPVlU4U&t=237s) (DroneBot Workshop, EN, 29:50) : câblage du FS1000A et antenne
- À lire : [DroneBot Workshop : modules 433 MHz (article)](https://dronebotworkshop.com/433mhz-rf-modules-arduino/)

*Vidéos non visionnées. Transcription lue : 1 sur 1. Les autres passages viennent des chapitres YouTube.*

<!-- videos:montage:fin -->

La vidéo utilise un Arduino : garder les broches ci-dessus.

## Installer

Il faut un routeur de bordure Thread dans Home Assistant.

<!-- videos:thread:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Two Protocols, One Device, Zero Add-ons](https://www.youtube.com/watch?v=2XSAcWZh4DQ&t=78s) (Using the Wrong Words On Porpoise, EN, 8:06) : mode routeur de bordure intégré
- [SLZB-MR4U Por fin un coordinador para Home Assistant que lo hace todo](https://www.youtube.com/watch?v=voR4B7To82s&t=362s) (HectorziN \| Domótica y Home Assistant, ES, 16:08) : SLZB-MR4U, en espagnol
- [Présentation du firmware SMLight SLZB-OS](https://www.youtube.com/watch?v=_cw5LgqeF0E&t=92s) (Haade, FR, 9:12) : menus du SLZB-MR4U
- À lire : [SMLIGHT : Thread Border Router](https://smlight.tech/support/manuals/books/slzb-os/page/thread-border-router), [Home Assistant : Thread](https://www.home-assistant.io/integrations/thread/)
- [Usar Thread en ESPHome con ESP32-C6 o H2](https://www.youtube.com/watch?v=6O7aJwVFwW0&t=156s) (La Choza Digital, ES, 9:47) : configurer OpenThread, en espagnol
- [How to Add a Thread Relay to Home Assistant (100% Local Control)](https://www.youtube.com/watch?v=JO584nduPug&t=22s) (Gevako, EN, 2:19) : récupérer le code TLV et ajouter l'appareil
- À lire : [ESPHome : OpenThread](https://esphome.io/components/openthread/), [Appareil Thread avec ESPHome et ESP32-H2 (article)](https://botmonster.com/smart-home/esphome-thread-esp32-h2-device/)

*Vidéos non visionnées. Transcription lue : 5 sur 5. Les autres passages viennent des chapitres YouTube.*

<!-- videos:thread:fin -->

Ignorer les parties Matter. **Ne pas changer le mode ni le firmware de la radio qui gère déjà Zigbee.**

Sur un SMLIGHT de la série U (dont le SLZB-MR4U), avec SLZB-OS 3.5.0 ou plus : choisir le mode « Thread Border Router » sur la radio libre, attendre « Running », puis ajouter l'intégration OpenThread Border Router avec l'adresse affichée ([notice SMLIGHT](https://smlight.tech/support/manuals/books/slzb-os/page/thread-border-router)). Ce mode coupe le pont Wi-Fi et le Zigbee Hub intégré ; l'autre radio continue de fonctionner. L'interface REST n'a pas de mot de passe : limiter les ordinateurs autorisés.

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
