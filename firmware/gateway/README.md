# Firmware de la passerelle (ESPHome)

Home Assistant → Thread → ESP32-C6 → trame CAME 433,92 MHz. Pour la [carte Rev D](../../hardware/usb/README.md), sans batterie.

**État : compilé, essayé sur PC.** La radio, l'émetteur et le port USB y sont simulés. **Jamais essayé sur une carte ni sur un kit.**

| Fichier | Usage |
|---|---|
| `garage-gateway.yaml` | Le firmware, **le même pour le kit ESP32-C6-DevKitC-1-N8 et pour la carte** |
| `settings.yaml`, `config.h`, `config_store.h` | Réglages : affichage, bornes, mémoire |
| `orders.yaml`, `order.h` | Ordres de Home Assistant : ticket, refus des retards |
| `led.yaml`, `led.h` | LED de statut et bouton BOOT |
| `came.h`, `came_tx.h` | Trame et émission |
| `reseau.py`, `portes.py`, `components/thread_usb/` | Par USB : réseau Thread et codes des portes |

L'ancien firmware, pour batterie et ESP32-H2, est [archivé](../archive-batterie/README.md).

**Ce guide est pour l'installateur et le développeur.** Usage quotidien et ordre des étapes : [utiliser la passerelle](../../docs/utilisation/README.md).

## Montage d'essai

ESP32-C6-DevKitC-1-N8 et module FS1000A **433,92 MHz** :

| FS1000A | ESP32-C6 |
|---|---|
| VCC | 5V (J1, broche 14) |
| GND | G (J1, broche 15) |
| DATA (ou ATAD) | GPIO10 (J1, broche 10) |
| ANT | fil droit de 17,3 cm |

Broches lues dans le [guide d'Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html), version 1.2 du kit. **Le kit n'a pas de LED de statut** : le firmware utilise GPIO18, et la LED du kit est sur GPIO8.

**Ne rien relier à GPIO12 et GPIO13** : c'est le port USB.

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
esphome run garage-gateway.yaml --no-logs   # libère le port USB ensuite. Kit : câble sur la prise marquée « USB », pas « UART »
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

## Régler

Tout est sur la page de l'appareil « Garage », dans « Configuration ». **La carte garde les réglages et vérifie les bornes** : une valeur refusée ne change rien, et l'ancienne reste affichée. Liste, bornes et raisons : [configuration](../../home-assistant/configuration.md).

- **Réactivité** : « Immédiate » par défaut. « Normale (1 s) » et « Économe (2 s) » espacent les écoutes ; utile seulement si l'écoute permanente gêne le réseau.
- **Âge maximal d'un ordre** : 2 à 5 s, **jamais plus**. Ne pas chercher à cacher un réseau lent : cette limite empêche une porte de bouger en retard.
- **Répétitions** : 20 par défaut, soit environ 1 s. Avec 40, l'émission dure 1,91 s.
- **Porte active** : arrêtée, la porte refuse Home Assistant et BOOT.
- **Réglages par défaut** : ne touche ni aux codes, ni aux portes actives, ni à BOOT, ni au réseau Thread.

**« Portes à reconfigurer »** : la mémoire des portes est illisible. La carte n'émet plus, même après un redémarrage. Brancher l'USB et lancer `python3 portes.py --reconfigurer`, puis réapprendre les deux moteurs. Sans ce blocage, une porte désactivée pourrait se réactiver seule.

**Limite** : si toute la mémoire est illisible, ESPHome l'efface au démarrage. La carte repart alors comme neuve : plus de réseau Thread, et deux nouveaux codes que les moteurs ne connaissent pas. Aucune porte ne peut bouger avant un nouvel apprentissage.

## Codes des portes

**Par câble USB seulement**, depuis `firmware/gateway`. Home Assistant garderait un code dans son historique, et tout compte pourrait le changer.

| Commande | Effet |
|---|---|
| `python3 portes.py` | Longueur des codes, sans les montrer |
| `python3 portes.py --nouveau 1` | Nouveau code au hasard, porte 1. Ajouter `--bits 12` pour un ancien moteur TOP |
| `python3 portes.py --imposer 1` | Code choisi, saisi sans être affiché |
| `python3 portes.py --afficher` | Montre les deux codes. **Ne jamais les publier** |

Au premier démarrage, la carte tire elle-même un code de 24 bits par porte. Changer un code demande de réapprendre le moteur.

## Apprendre aux moteurs

Suivre l'[essai 5](../../docs/essais/5-portes.md) et ses consignes de sécurité. BOOT : **1 appui = porte 1, 2 appuis = porte 2** par défaut, émission 1 s après le dernier relâchement. [En cas de doute](../../docs/utilisation/README.md#le-bouton-boot), ne pas appuyer de nouveau tout de suite. Tenir 2 s affiche seulement l'état. Cela marche sans réseau.

## Utiliser

- **Délai attendu, non mesuré** : émission presque aussitôt avec « Immédiate », 1 à 2 s après l'appui avec « Normale », 2 à 4 s avec « Économe ».
- **Un appui trop vieux est refusé**, et Home Assistant affiche « ordre trop ancien ». Regarder les deux portes, et réessayer seulement si aucune n'a bougé.
- Dans une automatisation, appuyer sur les boutons « Porte 1 » et « Porte 2 ». Ne pas appeler `door_press` directement avec un `elapsed_ms` inventé : la carte ne pourrait plus voir le retard.
- **Coupure de courant** : aucune porte ne bouge au retour, et les réglages sont gardés.
- Mise à jour sans fil : activer « Mode mise à jour », puis `esphome run` ([étapes](../../docs/utilisation/README.md#mettre-à-jour)).

## Vérifier sur PC

```bash
python3 test/check_came.py    # trames relues par rtl_433, un outil indépendant (demande gcc et rtl_433)
python3 test/check.py         # émission radio (demande g++)
python3 test/test_order.py    # âge et usage unique des ordres (demande g++)
python3 test/test_config.py   # bornes, mémoire abîmée, coupure à chaque octet écrit (demande g++)
esphome compile test/host.yaml && python3 test/test_led.py   # LED, BOOT et mémoire abîmée (Python d'ESPHome)
esphome compile test/host.yaml && python3.14 test/e2e.py     # vrai Home Assistant : réglages, coupures, redémarrages (demande le paquet homeassistant)
```

Recherche d'un code dans la base et les journaux de Home Assistant, avec un compte standard : mode `secrets` de la [skill verifier-firmware](../../.claude/skills/verifier-firmware/SKILL.md).

Appairage complet, avec le code d'OpenThread et un routeur simulé (demande CMake, Ninja et pyserial) :

```bash
git init -q /tmp/ot && git -C /tmp/ot fetch -q --depth 1 https://github.com/espressif/openthread 43cc05a9bcf780bd758bad53d897e2d88cf8cb75 && git -C /tmp/ot checkout -q FETCH_HEAD
git -C /tmp/ot submodule update -q --init --recursive --depth 1 third_party/mbedtls/repo
cmake -GNinja -S test/thread -B /tmp/ot-build -DOPENTHREAD=/tmp/ot && ninja -C /tmp/ot-build carte routeur
python3 test/thread/test_appairage.py /tmp/ot-build
```

## Pourquoi un ticket

Le bouton d'ESPHome n'envoie [qu'un identifiant](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api.proto), [sans date](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/client.py), et Home Assistant [n'attend pas de réponse](https://github.com/home-assistant/core/blob/2026.12.4/homeassistant/components/esphome/button.py). Pendant une coupure, TCP garde l'ordre et le renvoie ; la carte l'[exécute à l'arrivée](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/api/api_connection.cpp). Home Assistant ne ferme la connexion qu'[après 90 s sans réponse à un contrôle fait toutes les 20 s](https://github.com/esphome/aioesphomeapi/blob/v46.30.0/aioesphomeapi/connection.py), soit un retard possible de près de 2 min.

Chaque appui demande donc un ticket à la carte, puis le renvoie avec le temps écoulé depuis l'appui. La carte ajoute l'âge du ticket et refuse au-delà de la limite choisie, 5 s au plus. Le ticket sert une seule fois et disparaît au redémarrage. Aucune heure n'est à synchroniser.
