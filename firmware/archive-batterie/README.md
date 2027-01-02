# Firmware de la passerelle (ESPHome)

> **En pause, avec la carte sur batterie B.1.** Copie figée, encore compilée en CI. Le firmware suivi est celui de la [carte USB](../gateway/README.md).

Home Assistant → Thread → ESP32-H2 → trame CAME 433,92 MHz.

**État :** compile pour les deux configurations (38 % de l'espace programme). La trame, l'alimentation de l'émetteur, l'appairage Thread et la LED sont vérifiés sur PC. **Jamais essayé sur une carte.**

| Fichier | Usage |
|---|---|
| `devkit-h2.yaml` | Montage d'essai, avant de commander la carte |
| `garage-gateway.yaml` | Carte définitive : ajoute batterie et détection USB |
| `common.yaml`, `came_tx.h`, `came.h` | Partie commune |
| `reseau.py`, `components/thread_usb/` | Réseau Thread envoyé par USB |
| `led.yaml`, `led.h` | LED de statut et bouton BOOT |
| `reactivite.yaml` | Réglage « Réactivité » : réveil Thread de 1 ou 2 s |
| `orders.yaml`, `order.h` | Ordres de Home Assistant : ticket, refus après 5 s |
| `board.h` | Veille et port USB de la carte |

**Ce guide est pour l'installateur et le développeur.** Usage quotidien, ordre des étapes d'installation et mise à jour : [utiliser la passerelle](../../docs/utilisation/README.md).

## Montage d'essai

ESP32-H2-DevKitM-1 et module FS1000A **433,92 MHz** :

| FS1000A | ESP32-H2 |
|---|---|
| VCC | 5V (J1, broche 14) |
| GND | GND (J1, broche 13) |
| DATA (ou ATAD) | GPIO10 (J3, broche 4) |
| ANT | fil droit de 17,3 cm |

## Installer

Il faut un routeur de bordure Thread dans Home Assistant.

Ignorer les parties Matter. **Ne pas changer le mode ni le firmware de la radio qui gère déjà Zigbee.**

Sur un SMLIGHT de la série U (dont le SLZB-MR4U), avec SLZB-OS 3.5.0 ou plus : choisir le mode « Thread Border Router » sur la radio libre, attendre « Running », puis ajouter l'intégration OpenThread Border Router avec l'adresse affichée ([notice SMLIGHT](https://smlight.tech/support/manuals/books/slzb-os/page/thread-border-router)). Ce mode coupe le pont Wi-Fi et le Zigbee Hub intégré ; l'autre radio continue de fonctionner. L'interface REST n'a pas de mot de passe : limiter les ordinateurs autorisés.

```bash
pip install esphome==2026.12.3
cd firmware/archive-batterie
cp secrets.example.yaml secrets.yaml        # puis remplir les deux valeurs
esphome run garage-gateway.yaml --no-logs   # libère le port USB ensuite. Montage d'essai : devkit-h2.yaml, câble sur la prise USB native
python3 reseau.py                           # colle le code du réseau Thread, sans l'afficher
```

Le code se trouve dans Home Assistant : Paramètres > Appareils et services > Thread > réseau préféré > informations. Il reste dans la carte, même après une mise à jour du firmware. Pour changer de réseau, relancer `reseau.py` : rien à recompiler.

Home Assistant découvre ensuite l'appareil « Garage ». Sinon, l'ajouter dans l'intégration ESPHome avec la même `api_key`.

**Ajouter les boutons.** Copier [`garage.yaml`](../../home-assistant/garage.yaml) dans le dossier `config/packages/` de Home Assistant, ajouter ces lignes à `configuration.yaml`, puis redémarrer Home Assistant :

```yaml
homeassistant:
  packages: !include_dir_named packages
```

« Porte 1 » et « Porte 2 » apparaissent. S'ils restent indisponibles, vérifier que l'interrupteur « Mode mise à jour » s'appelle bien `switch.garage_mode_mise_a_jour`.

## Apprendre aux moteurs

Suivre l'[essai 5](../../docs/essais/5-portes.md) et ses consignes de sécurité. BOOT : **1 appui = porte 1, 2 appuis = porte 2**, émission 1 s après le dernier relâchement. [En cas de doute](../../docs/utilisation/README.md#le-bouton-boot), ne pas appuyer de nouveau tout de suite. Tenir 2 s affiche seulement l'état. Cela marche sans réseau.

Actions dans Home Assistant (Outils de développement) :

| Action | Effet |
|---|---|
| `esphome.garage_gateway_show_codes` | affiche les codes dans le journal de l'appareil. **Notez-les, ne les publiez pas** |
| `esphome.garage_gateway_set_code` | impose un code : `door: 1`, `code: "A1B2C4"` |

## Utiliser

- **Délai attendu, non mesuré** : l'émission part 1 à 2 s après l'appui, et dure environ 1 s. Elle est donc terminée en 2 à 3 s.
- **Réactivité** (page de l'appareil « Garage », Configuration) : « Normale (1 s) » ou « Économe (2 s) ». Avec 2 s, l'émission part en 2 à 4 s, pour [1,1 à 1,25 fois plus d'autonomie](../../hardware/docs/H-lipo-ou-aaa.md#réveil-thread--1-2-ou-3-s). Le choix est gardé après un redémarrage.
- **Un appui de plus de 5 s est refusé**, et Home Assistant affiche « ordre trop ancien ». Ne pas augmenter ce délai (`order_max_age_ms` dans [`orders.yaml`](orders.yaml)) pour cacher un réseau lent : il empêche une porte de bouger en retard. Regarder les deux portes, et réessayer seulement si aucune n'a bougé.
- Dans une automatisation, appuyer sur les boutons « Porte 1 » et « Porte 2 ». Ne pas appeler `door_press` directement avec un `elapsed_ms` inventé : la carte ne pourrait plus voir le retard.
- Mise à jour sans fil : activer « Mode mise à jour » (15 min), puis `esphome run` ([étapes](../../docs/utilisation/README.md#mettre-à-jour)).
- Carte définitive : émission refusée sous 3,4 V sur batterie, puis veille profonde avec un nouvel essai chaque heure.

## Vérifier sur PC

Essais faits avant l'archivage : trames relues par rtl_433, émission, ordres en retard, LED, BOOT et appairage. Les essais actuels portent sur le [firmware USB](../gateway/README.md#vérifier-sur-pc).

## Pourquoi un ticket

Le bouton d'ESPHome n'envoie [qu'un identifiant](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api.proto), [sans date](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/client.py), et Home Assistant [n'attend pas de réponse](https://github.com/home-assistant/core/blob/2026.12.4/homeassistant/components/esphome/button.py). Pendant une coupure, TCP garde l'ordre et le renvoie ; la carte l'[exécute à l'arrivée](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api_connection.cpp). Home Assistant ne ferme la connexion qu'[après 90 s sans réponse à un contrôle fait toutes les 20 s](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/connection.py), soit un retard possible de près de 2 min.

Chaque appui demande donc un ticket à la carte, puis le renvoie avec le temps écoulé depuis l'appui. La carte ajoute l'âge du ticket et refuse au-delà de 5 s. Le ticket sert une seule fois et disparaît au redémarrage. Aucune heure n'est à synchroniser.
