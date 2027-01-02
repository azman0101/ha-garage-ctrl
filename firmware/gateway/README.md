# Firmware de la passerelle (ESPHome)

Home Assistant → Thread → ESP32-C6 → trame CAME 433,92 MHz.

**État :** compile pour le kit ESP32-C6 (18 % de l'espace programme) et pour la carte sur batterie (38 % de l'espace programme). La trame, l'alimentation de l'émetteur, l'appairage Thread et la LED sont vérifiés sur PC. **Jamais essayé sur une carte.**

| Fichier | Usage |
|---|---|
| `devkit-c6.yaml` | Montage d'essai ESP32-C6, avant de commander la carte USB |
| `garage-gateway.yaml` | Carte sur batterie B.1 (ESP32-H2), en pause |
| `common.yaml`, `came_tx.h`, `came.h` | Partie commune |
| `reseau.py`, `components/thread_usb/` | Réseau Thread envoyé par USB |
| `led.yaml`, `led.h` | LED de statut et bouton BOOT |
| `reactivite.yaml` | Réglage « Réactivité » : écoute Thread continue, ou réveil toutes les 1 ou 2 s |
| `orders.yaml`, `order.h` | Ordres de Home Assistant : ticket, refus après 5 s |
| `board.h` | Veille et port USB de la carte |

**Ce guide est pour l'installateur et le développeur.** Usage quotidien, ordre des étapes d'installation et mise à jour : [utiliser la passerelle](../../docs/utilisation/README.md).

## Montage d'essai

ESP32-C6-DevKitC-1-N8 et module FS1000A **433,92 MHz** :

| FS1000A | Kit ESP32-C6 |
|---|---|
| VCC | 5V (J1, broche 14) |
| GND | GND (J1, broche 15) |
| DATA (ou ATAD) | GPIO10 (J1, broche 10) |
| ANT | fil droit de 17,3 cm |

Broches du [guide d'Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html), version 1.2 du kit. GPIO10, GPIO11 et GPIO18 sont aussi celles de la [carte USB](../../hardware/usb/README.md#broches). **Ne rien relier à GPIO12 et GPIO13** : c'est le port USB.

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
cp secrets.example.yaml secrets.yaml        # puis remplir les deux valeurs
esphome run devkit-c6.yaml --no-logs        # libère le port USB ensuite. Câble sur la prise USB native, pas « UART »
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

- **Délai attendu, non mesuré** : avec « Normale (1 s) », l'émission part 1 à 2 s après l'appui, et dure environ 1 s. Elle est donc terminée en 2 à 3 s. Avec « Immédiate », elle part presque tout de suite.
- **Réactivité** (page de l'appareil « Garage », Configuration) : « Immédiate », « Normale (1 s) » ou « Économe (2 s) ». Alimenté en USB, le kit écoute en continu : « Immédiate » par défaut. Sur batterie, « Immédiate » n'est pas proposée. Avec 2 s, l'émission part en 2 à 4 s, pour [1,1 à 1,25 fois plus d'autonomie](../../hardware/docs/H-lipo-ou-aaa.md#réveil-thread--1-2-ou-3-s). Le choix est gardé après un redémarrage.
- **Un appui de plus de 5 s est refusé**, et Home Assistant affiche « ordre trop ancien ». Ne pas augmenter ce délai (`order_max_age_ms` dans [`orders.yaml`](orders.yaml)) pour cacher un réseau lent : il empêche une porte de bouger en retard. Regarder les deux portes, et réessayer seulement si aucune n'a bougé.
- Dans une automatisation, appuyer sur les boutons « Porte 1 » et « Porte 2 ». Ne pas appeler `door_press` directement avec un `elapsed_ms` inventé : la carte ne pourrait plus voir le retard.
- Mise à jour sans fil : activer « Mode mise à jour » (15 min), puis `esphome run` ([étapes](../../docs/utilisation/README.md#mettre-à-jour)).
- Carte sur batterie : émission refusée sous 3,4 V sur batterie, puis veille profonde avec un nouvel essai chaque heure.

## Vérifier sur PC

```bash
python3 test/check_came.py    # trames relues par rtl_433, un outil indépendant (demande gcc et rtl_433)
python3 test/check.py         # émission radio (demande g++)
python3 test/test_order.py    # âge et usage unique des ordres (demande g++)
esphome compile test/host.yaml && python3 test/test_led.py   # motifs, BOOT et coût de la LED (Python d'ESPHome)
esphome compile test/host.yaml && python3.14 test/e2e.py   # vrai Home Assistant et coupures simulées (demande le paquet homeassistant)
```

Appairage complet, avec le code d'OpenThread et un routeur simulé (demande CMake, Ninja et pyserial) :

```bash
git init -q /tmp/ot && git -C /tmp/ot fetch -q --depth 1 https://github.com/espressif/openthread 43cc05a9bcf780bd758bad53d897e2d88cf8cb75 && git -C /tmp/ot checkout -q FETCH_HEAD
git -C /tmp/ot submodule update -q --init --recursive --depth 1 third_party/mbedtls/repo
cmake -GNinja -S test/thread -B /tmp/ot-build -DOPENTHREAD=/tmp/ot && ninja -C /tmp/ot-build carte routeur
python3 test/thread/test_appairage.py /tmp/ot-build
```

## Pourquoi un ticket

Le bouton d'ESPHome n'envoie [qu'un identifiant](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api.proto), [sans date](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/client.py), et Home Assistant [n'attend pas de réponse](https://github.com/home-assistant/core/blob/2026.12.4/homeassistant/components/esphome/button.py). Pendant une coupure, TCP garde l'ordre et le renvoie ; la carte l'[exécute à l'arrivée](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api_connection.cpp). Home Assistant ne ferme la connexion qu'[après 90 s sans réponse à un contrôle fait toutes les 20 s](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/connection.py), soit un retard possible de près de 2 min.

Chaque appui demande donc un ticket à la carte, puis le renvoie avec le temps écoulé depuis l'appui. La carte ajoute l'âge du ticket et refuse au-delà de 5 s. Le ticket sert une seule fois et disparaît au redémarrage. Aucune heure n'est à synchroniser.
