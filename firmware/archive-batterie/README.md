# Firmware de la passerelle (ESPHome)

> **Archive : firmware de la carte B.1, sur batterie, à ne pas commander.** Encore compilé en CI. Le firmware suivi est celui de la [Rev D](../gateway/README.md).

Home Assistant → Thread → ESP32-H2 → trame CAME 433,92 MHz.

**État :** compile pour la carte sur batterie (38 % de l'espace programme). La trame, l'alimentation de l'émetteur, l'appairage Thread et la LED sont vérifiés sur PC. **Jamais essayé sur une carte.**

| Fichier | Usage |
|---|---|
| `garage-gateway.yaml` | Carte B.1 : ajoute batterie et détection USB |
| `common.yaml`, `came_tx.h`, `came.h` | Partie commune |
| `reseau.py`, `components/thread_usb/` | Réseau Thread envoyé par USB |
| `led.yaml`, `led.h` | LED de statut et bouton BOOT |
| `reactivite.yaml` | Réglage « Réactivité » : réveil Thread de 1 ou 2 s |
| `orders.yaml`, `order.h` | Ordres de Home Assistant : ticket, refus après 5 s |
| `board.h` | Veille et port USB de la carte |

## Installer

Mêmes étapes que le [firmware suivi](../gateway/README.md#installer), depuis `firmware/archive-batterie`. Raison du ticket : [même guide](../gateway/README.md#pourquoi-un-ticket).

## Apprendre aux moteurs

Suivre l'[essai 5](../../docs/essais/5-portes.md) et ses consignes de sécurité. BOOT : **1 appui = porte 1, 2 appuis = porte 2**, émission 1 s après le dernier relâchement. [En cas de doute](../../docs/utilisation/README.md#le-bouton-boot), ne pas appuyer de nouveau tout de suite. Tenir 2 s affiche seulement l'état. Cela marche sans réseau.

Actions dans Home Assistant (Outils de développement) :

| Action | Effet |
|---|---|
| `esphome.garage_gateway_show_codes` | affiche les codes dans le journal de l'appareil. **Notez-les, ne les publiez pas** |
| `esphome.garage_gateway_set_code` | impose un code : `door: 1`, `code: "A1B2C4"` |

## Utiliser

- **Délai attendu, non mesuré** : l'émission part 1 à 2 s après l'appui, et dure environ 1 s. Elle est donc terminée en 2 à 3 s.
- **Réactivité** (page de l'appareil « Garage », Configuration) : « Normale (1 s) » ou « Économe (2 s) ». Avec 2 s, l'émission part en 2 à 4 s, pour [1,1 à 1,25 fois plus d'autonomie](../../hardware/archive-batterie/docs/H-lipo-ou-aaa.md#réveil-thread--1-2-ou-3-s). Le choix est gardé après un redémarrage.
- **Un appui de plus de 5 s est refusé**, et Home Assistant affiche « ordre trop ancien ». Ne pas augmenter ce délai (`order_max_age_ms` dans [`orders.yaml`](orders.yaml)) pour cacher un réseau lent : il empêche une porte de bouger en retard. Regarder les deux portes, et réessayer seulement si aucune n'a bougé.
- Dans une automatisation, appuyer sur les boutons « Porte 1 » et « Porte 2 ». Ne pas appeler `door_press` directement avec un `elapsed_ms` inventé : la carte ne pourrait plus voir le retard.
- Mise à jour sans fil : activer « Mode mise à jour » (15 min), puis `esphome run` ([étapes](../../docs/utilisation/README.md#mettre-à-jour)).
- Émission refusée sous 3,4 V sur batterie, puis veille profonde avec un nouvel essai chaque heure.

## Vérifier sur PC

Essais faits avant l'archivage : trames relues par rtl_433, émission, ordres en retard, LED, BOOT et appairage. Les essais actuels portent sur le [firmware USB](../gateway/README.md#vérifier-sur-pc).
